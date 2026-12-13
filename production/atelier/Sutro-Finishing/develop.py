"""Develop one OpenEXR or a sequence from the Sutro Baths camera. See README.md."""

import os

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
import argparse
import functools
import hashlib
import json
import re
import shutil
import struct
import sys
import tempfile
import time
import zlib
from pathlib import Path

import cv2
import numpy as np
import OpenEXR
from color import light, matching

BASE = Path(__file__).resolve().parent
cv2.setNumThreads(2)


def find_config(location):
    """Use Blender's own AgX transform and all of its file lookups in place."""
    if location:
        roots = [Path(location).expanduser().resolve()]
    else:
        roots = [
            BASE,
            Path.cwd(),
            Path("/Applications/Blender.app"),
            Path("/usr/share/blender"),
            Path("/opt/blender"),
            Path(os.environ.get("ProgramFiles", r"C:\Program Files"))
            / "Blender Foundation"
            / "Blender 4.5",
        ]
        binary = shutil.which("blender")
        if binary:
            roots.insert(0, Path(binary).resolve())
    for root in roots:
        if root.is_file() and root.suffix == ".ocio":
            return root
        if root.is_file():
            root = root.parent
        for suffix in (
            "",
            "4.5",
            "Contents/Resources/4.5",
            "../Resources/4.5",
            "../share/blender/4.5",
        ):
            path = root / suffix / "datafiles" / "colormanagement" / "config.ocio"
            if path.is_file():
                return path.resolve()
        path = root / "config.ocio"
        if path.is_file():
            return path.resolve()
    raise ValueError(
        "Cannot find Blender's color configuration. Pass --blender /path/to/blender or --blender /path/to/config.ocio."
    )


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for fragment in iter(lambda: fh.read(1048576), b""):
            h.update(fragment)
    return h.hexdigest()


def protected(data, file, replace=False):
    """Publish complete files only, without replacing any unrelated assets."""
    if file.exists() and not replace:
        raise FileExistsError(file)
    file.parent.mkdir(exist_ok=True, parents=True)
    with tempfile.NamedTemporaryFile(dir=file.parent, delete=False) as fh:
        target = Path(fh.name)
        fh.write(data)
    if file.exists() and not replace:
        target.unlink()
        raise FileExistsError(file)
    target.replace(file)


def png_block(name, data):
    payload = name + data
    return (
        struct.pack(">I", len(data)) + payload + struct.pack(">I", zlib.crc32(payload))
    )


def write_png(path, photo, hdr=False):
    """Interleaved 16-bit RGB, tagged for its display."""
    ok, raw = cv2.imencode(".png", photo[..., ::-1], [cv2.IMWRITE_PNG_COMPRESSION, 2])
    if not ok:
        raise OSError(f"Failed to encode {path}")
    b = raw.tobytes()
    assert b[12:16] == b"IHDR"
    # CICP fields are primaries, transfer, matrix and full range flag.
    extra = png_block(b"cICP", bytes([9, 16, 0, 1] if hdr else [1, 13, 0, 1]))
    if not hdr:
        extra += png_block(b"sRGB", b"\x00")
    blob = b[:33] + extra + b[33:]
    protected(blob, path, replace=True)
    return hashlib.sha256(blob).hexdigest()


def to_codes(rgb):
    if not np.isfinite(rgb).all():
        raise ValueError(
            "Nonfinite output. Check the input highlights and RGB channels."
        )
    return np.uint16(np.clip(rgb, 0.0, 1.0) * 65535.0 + 0.5)


def as_float(rgb):
    return np.float32(rgb) * (1.0 / 65535.0)


def identify(path):
    m = re.search(r"(\d+)$", path.stem)
    if m:
        return int(m[1])
    with OpenEXR.File(str(path), header_only=True) as io:
        frame = io.header().get("Frame")
        if frame is None:
            raise ValueError(
                f"Please supply a file name ending with the frame number for {path}."
            )
        return int(frame)


def frames(source, lim):
    names = sorted(source.glob("*.exr")) if source.is_dir() else [source]
    out = {}
    for p in names:
        if not p.is_file() or p.name.startswith(".") or p.suffix.lower() != ".exr":
            continue
        index = identify(p)
        if index in out:
            raise ValueError(
                f"Two EXRs for frame {index}. Put cameras in separate directories."
            )
        if not 1 <= index <= 1440:
            raise ValueError(
                f"Frame {index} outside the shot. Expected 0001 through 1440."
            )
        out[index] = p
    if not out:
        raise ValueError("No OpenEXRs found in " + str(source))
    start, end = lim or (min(out), max(out))
    if not 1 <= start <= end <= 1440:
        raise ValueError("Choose one or more frames between 1 and 1440.")
    requested = range(start, end + 1)
    missing = [f for f in requested if f not in out]
    if missing:
        raise FileNotFoundError(
            f"Missing EXR for frame {missing[0]}. Use --range FIRST LAST to limit the sequence."
        )
    return out, requested


def load(source, f, wet):
    with OpenEXR.File(str(source)) as io:
        channels = io.channels()
        if len(io.parts) != 1 or ("RGB" not in channels and "RGBA" not in channels):
            raise ValueError(f"{source} needs one RGB or RGBA layer.")
        frame = int(io.header().get("Frame", f))
        if f != frame:
            raise ValueError(f"EXR header {frame} differs from file number {f}.")
        c = channels["RGB"] if "RGB" in channels else channels["RGBA"]
        data = np.ascontiguousarray(c.pixels[:, :, :3], dtype=np.float32)
    height, width = data.shape[:2]
    if width < 640 or width * 9 != height * 16:
        raise ValueError(f"{source} must be 16 by 9, 640 pixels wide or larger.")
    if not np.isfinite(data).all() or data.min() < -0.005:
        raise ValueError(f"Expected finite linear render values in {source}")
    if wet and 522 <= f <= 551:
        from color.window import glass

        data = glass(data, f)
    return data


def develop(args):
    lookup, seq = frames(args.source, args.limits)
    outside = getattr(args, "shore", False)
    if outside:
        if seq[-1] > 288:
            raise ValueError("Expected frames 1–288 for The western shore.")
        if args.hdr:
            raise ValueError("The exterior has a daylight SDR print. Use --hdr for the hall.")
    config = find_config(args.blender)
    print(f"Color configuration   {config}", flush=True)
    light.standard(config)
    if args.hdr:
        light.projector()
    folder = args.output.resolve()
    components = (
        [Path(__file__)]
        + sorted((BASE / "color").glob("*.py"))
        + [BASE / "color/window.npz", config]
    )
    fingerprint = hashlib.sha256("".join(map(digest, components)).encode()).hexdigest()

    @functools.lru_cache(None)
    def checksum(f):
        return digest(lookup[f])

    @functools.lru_cache(4)
    def prepare(f):
        source = load(lookup[f], f, not args.dry)
        if outside:
            from color.daylight import print_exterior

            return as_float(to_codes(print_exterior(source, config, f))), None
        lens = light.lens(source, f)
        base = as_float(to_codes(light.positive(lens, config, f)))
        return base, lens if args.hdr else None

    print(f"{len(seq)} frame(s)   {folder}", flush=True)
    for f in seq:
        start = time.perf_counter()
        nn = (
            [f - 1, f, f + 1]
            if not outside and matching.ratio(f) > 0
            and not args.still
            and (f - 1 in lookup and f + 1 in lookup)
            else [f]
        )
        files = {"SDR": folder / "SDR" / f"{f:04d}.png"}
        if args.hdr:
            files["PQ"] = folder / "PQ" / f"{f:04d}.png"
        header = folder / "records" / f"{f:04d}.json"
        recipe = {
            "camera": "shore" if outside else "hall",
            "frame": f,
            "software": fingerprint,
            "inputs": {str(n): checksum(n) for n in nn},
            "formats": list(files),
            "window": bool(not args.dry and 522 <= f <= 551),
        }
        if header.exists():
            stored = json.loads(header.read_text(encoding="utf-8"))
            if stored["recipe"] != recipe:
                raise ValueError(
                    f"The inputs or settings changed for {f}. Choose another output folder."
                )
            if all(
                p.is_file() and digest(p) == stored["sha256"][k]
                for k, p in files.items()
            ):
                print(f"Frame {f:04} already verified", flush=True)
                continue
            # Recover an interrupted or lost file, never overwrite content modified by the user.
            if any(
                p.exists() and digest(p) != stored["sha256"][k]
                for k, p in files.items()
            ):
                raise FileExistsError(
                    f"Edited PNG found on frame {f}. Choose another output folder."
                )
        elif any(p.exists() for p in files.values()):
            raise FileExistsError(
                f"Untracked PNG on frame {f}. Choose another output folder."
            )
        original, lens = prepare(f)
        result = original
        if len(nn) == 3:
            prev = prepare(f - 1)[0]
            nxt = prepare(f + 1)[0]
            if prev.shape != original.shape or nxt.shape != original.shape:
                raise ValueError(f"EXR dimensions changed near frame {f}.")
            result = matching.clean(prev, original, nxt, f)
        pq = None
        h, w = original.shape[:2]
        report = {"recipe": recipe, "size": [w, h], "sha256": {}}
        if args.hdr:
            clean = result if result is original else as_float(to_codes(result))
            linear = light.high_range(lens, f, original, clean)
            report.update(light.nits(linear))
            pq = to_codes(linear)
        for k, p in files.items():
            coded = to_codes(result) if k == "SDR" else pq
            report["sha256"][k] = write_png(p, coded, k == "PQ")
        protected((json.dumps(report, indent=2) + "\n").encode(), header, replace=True)
        print(
            f"Frame {f:04}   {w} × {h}   {time.perf_counter() - start:.2f} s",
            flush=True,
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "source",
        type=Path,
        help="A single .exr, or the directory with the numbered EXRs",
    )
    parser.add_argument(
        "-o",
        "--output",
        default=Path("Prints"),
        type=Path,
        help="Destination folder for PNGs and frame records",
    )
    parser.add_argument(
        "--range",
        metavar=("FIRST", "LAST"),
        nargs=2,
        type=int,
        dest="limits",
        help="Develop these frames inclusive",
    )
    parser.add_argument(
        "--blender",
        help="Path to Blender 4.5, its install directory or its config.ocio",
    )
    parser.add_argument(
        "--dry", action="store_true", help="Omit the wet window for frames 522–551"
    )
    parser.add_argument(
        "--still",
        action="store_true",
        help="Disable correction of diffuse-light noise using neighboring frames",
    )
    parser.add_argument(
        "--hdr",
        action="store_true",
        help="Also prepare a second set of 16-bit PQ PNGs for HDR10",
    )
    parser.add_argument(
        "--shore", action="store_true", help="Use the daylight print for the exterior camera"
    )
    args = parser.parse_args()
    try:
        develop(args)
    except (ValueError, OSError, RuntimeError) as exc:
        sys.exit(str(exc))
