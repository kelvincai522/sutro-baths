"""Combine verified developed frames, sample-aligned stereo and chapter marks into an MP4."""

import argparse
import hashlib
import json
import math
import shutil
import subprocess as sp
import sys
import tempfile
from pathlib import Path

import cv2
import numpy as np
import sound_captions

BASE = Path(__file__).resolve().parent
SOUNDS = {
    "mix": "Sutro-Baths-stereo.wav",
    "hall": "Water-and-gallery.wav",
    "score": "An-afternoon-at-Sutro-Baths.wav",
}
MARKS = [
    (0, "South promenade"),
    (188, "Raised deck"),
    (375, "The plunge"),
    (448, "Under the glass"),
    (531, "The overarm"),
    (583, "Flying rings"),
    (674, "North toboggan"),
    (808, "High dive"),
    (956, "The clock"),
    (1075, "Warm pools"),
    (1277, "The iron and glass hall"),
]


def chapters(output, first, last, outside=False):
    """Rebase the chapter boundaries after extracting an arbitrary range."""
    text = [";FFMETADATA1", "title=Sutro Baths", "genre=Animation"]
    if outside:
        text[1] = "title=Sutro Baths | The western shore"
        output.write_text("\n".join(text) + "\n", encoding="utf-8")
        return
    for i, (pos, name) in enumerate(MARKS):
        stop = MARKS[i + 1][0] if i + 1 < len(MARKS) else 1440
        low = max(pos - first + 1, 0)
        high = min(stop, last) - first + 1
        if low < high:
            text.extend(
                [
                    "[CHAPTER]",
                    "TIMEBASE=1/24",
                    f"START={low}",
                    f"END={high}",
                    "title=" + name,
                ]
            )
    output.write_text("\n".join(text) + "\n", encoding="utf-8")


def sources(folder, want_hdr, limits):
    name = "PQ" if want_hdr else "SDR"
    records = folder / "records"
    frames = sorted(
        int(x.stem) for x in records.glob("????.json") if x.stem.isdecimal()
    )
    if not frames:
        raise ValueError(f"No developed frames in {folder}")
    first, last = limits or (frames[0], frames[-1])
    if not 1 <= first <= last <= 1440:
        raise ValueError("Expected frames 1–1440 inclusive.")
    maps = []
    for f in range(first, last + 1):
        file = records / f"{f:04d}.json"
        info = json.loads(file.read_text(encoding="utf-8"))
        if (
            info["recipe"]["frame"] != f
            or name not in info["sha256"]
            or maps
            and info["size"] != maps[0][2]["size"]
        ):
            raise ValueError(f"Missing frame or format changed for {name} at {f}.")
        path = folder / name / f"{f:04d}.png"
        if not path.is_file():
            raise FileNotFoundError(path)
        maps.append((path, info["sha256"][name], info))
    return first, last, maps


def video_flags(hdr, frames, target, preset, quality):
    w, h = target
    primaries, transfer, matrix, format_ = (
        ("bt2020", "smpte2084", "bt2020nc", "yuv420p10le")
        if hdr
        else ("bt709", "bt709", "bt709", "yuv420p")
    )
    scale = (
        f"zscale=w={w}:h={h}:filter=spline36:rangein=full:matrixin=gbr:"
        f"transferin={transfer}:primariesin={primaries}:range=limited:matrix={matrix}:"
        f"transfer={transfer}:primaries={primaries}:chromal=left:dither=error_diffusion,"
        f"format={format_},setsar=1/1"
    )
    flags = [
        "-vf",
        scale,
        "-c:v",
        "libx265" if hdr else "libx264",
        "-pix_fmt",
        format_,
        "-preset",
        preset,
        "-crf",
        str(quality),
        "-threads:v",
        "9",
        "-colorspace",
        matrix,
        "-color_primaries",
        primaries,
        "-color_trc",
        transfer,
        "-color_range",
        "tv",
        "-chroma_sample_location",
        "left",
    ]
    if hdr:
        cll = math.ceil(max(r["MaxCLL"] for _, _, r in frames))
        fall = math.ceil(max(r["FALL"] for _, _, r in frames))
        volume = "G(13250,34500)B(7500,3000)R(34000,16000)WP(15635,16450)L(10000000,5)"
        options = (
            "log-level=warning:pools=9:frame-threads=3:wpp=1:keyint=72:min-keyint=72:"
            "scenecut=0:open-gop=0:colorprim=bt2020:transfer=smpte2084:colormatrix=bt2020nc:"
            f"range=limited:chromaloc=0:hdr10=1:hdr10-opt=1:master-display={volume}:max-cll={cll},{fall}:"
            "aq-mode=3:aq-strength=0.84:psy-rd=1.85:psy-rdoq=1.18:deblock=-1,-1:bframes=4:"
            "ref=4:sao=1:selective-sao=2:level-idc=5.1:high-tier=1:vbv-maxrate=98000:"
            "vbv-bufsize=98000:vbv-init=0.9"
        )
        return flags + [
            "-profile:v",
            "main10",
            "-x265-params",
            options,
            "-tag:v",
            "hvc1",
            "-bsf:v",
            "filter_units=remove_types=32|33|34",
        ]
    options = (
        "keyint=96:min-keyint=96:scenecut=0:open-gop=0:aq-mode=3:aq-strength=0.8:"
        "colorprim=bt709:transfer=bt709:colormatrix=bt709:force-cfr=1:ref=4:bframes=3"
    )
    return flags + [
        "-profile:v",
        "high",
        "-level:v",
        "5.1" if w > 1920 else "4.1",
        "-tune",
        "film",
        "-x264-params",
        options,
    ]


def encode(args):
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        raise FileNotFoundError("FFmpeg and ffprobe must be on PATH.")
    if args.output.exists():
        raise FileExistsError(f"Choose another output file. {args.output} exists.")
    if args.output.suffix.lower() != ".mp4":
        raise ValueError("Use .mp4 for the output.")
    first, last, maps = sources(args.folder, args.hdr, args.limits)
    cameras = {item[2]["recipe"].get("camera", "hall") for item in maps}
    if len(cameras) != 1:
        raise ValueError("Use a separate folder for each camera.")
    outside = cameras == {"shore"}
    if outside and (last > 288 or args.hdr or args.audio not in ("mix", "none")):
        raise ValueError("The shore takes up to 288 SDR frames with its mix or silence.")
    w, h = maps[0][2]["size"]
    dw = 1920 if args.hd else w
    dh = dw * 9 // 16
    if w > 3840 or dw > w or dw % 16 or dh % 2:
        raise ValueError("Use 3840 × 2160, 1920 × 1080, 1280 × 720 or 960 × 540 input.")
    if args.hd and args.hdr:
        raise ValueError(
            "Use the original dimensions for HDR so light level data stay accurate."
        )
    crf = (
        args.crf
        if args.crf is not None
        else (14.8 if args.hdr else 17.9 if args.hd else 15.2 if outside else 15.8)
    )
    print(f"{len(maps)} frames   {dw} × {dh}   24 fps   {args.audio}", flush=True)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=args.output.parent) as staging:
        tmp = Path(staging)
        path = tmp / "output.mp4"
        tags = tmp / "titles.txt"
        chapters(tags, first, last, outside)
        cmd = [
            "ffmpeg",
            "-hide_banner",
            "-nostats",
            "-loglevel",
            "warning",
            "-xerror",
            "-nostdin",
            "-filter_threads",
            "4",
            "-video_size",
            f"{w}x{h}",
            "-pixel_format",
            "gbrp16le",
            "-framerate",
            "24",
            "-f",
            "rawvideo",
            "-i",
            "pipe:0",
            "-f",
            "ffmetadata",
            "-i",
            str(tags),
        ]
        if args.audio != "none":
            mix = BASE / "shore" / "Coast.wav" if outside else BASE / "audio" / SOUNDS[args.audio]
            cmd += ["-i", str(mix)]
        cmd += ["-map", "0:v:0", "-map_chapters", "1", "-map_metadata", "1"]
        if args.audio != "none":
            cmd += [
                "-map",
                "2:a:0",
                "-af",
                f"atrim=start_sample={(first - 1) * 2000}:end_sample={last * 2000},asetpts=PTS-STARTPTS",
                "-c:a",
                "aac",
                "-aac_coder",
                "twoloop",
                "-b:a",
                "320k",
                "-ar",
                "48000",
                "-ac",
                "2",
                "-metadata:s:a:0",
                "language=zxx",
            ]
        cmd += video_flags(args.hdr, maps, (dw, dh), args.preset, crf)
        cmd += [
            "-movflags",
            "+faststart+write_colr",
            "-video_track_timescale",
            "24000",
            "-movie_timescale",
            "24000",
            str(path),
        ]
        captions = first == 1 and last == (288 if outside else 1440) and args.audio == "mix"
        source = BASE / "audio" / "Sutro-Baths.vtt"
        if outside:
            source = BASE / "shore" / "Coast.vtt"
        if captions:
            sound_captions.attach(cmd, source, index=3)
            if outside:
                cmd[cmd.index("handler_name=Sounds and music")] = "handler_name=Sounds of the coast"
        with sp.Popen(cmd, stdin=sp.PIPE) as process:
            for index, (file, sha, _) in enumerate(maps):
                buf = file.read_bytes()
                if hashlib.sha256(buf).hexdigest() != sha:
                    raise ValueError(f"Frame differs from its record in {file}.")
                x = cv2.imdecode(np.frombuffer(buf, dtype="u1"), cv2.IMREAD_UNCHANGED)
                if x is None or x.dtype != np.uint16 or x.shape != (h, w, 3):
                    raise ValueError(f"Cannot decode a 16-bit RGB image from {file}.")
                # OpenCV stores BGR. FFmpeg accepts the red component last in planar GBR.
                gbr = np.ascontiguousarray(x.transpose(2, 0, 1)[[1, 0, 2]], dtype="<u2")
                process.stdin.write(gbr.data)
                if (index + 1) % 48 == 0:
                    print(f"Sent {index + 1} of {len(maps)}", flush=True)
            process.stdin.close()
            if process.wait() != 0:
                raise RuntimeError("Video encoding failed.")
        if captions:
            sound_captions.finalize(path, source)
        data = json.loads(
            sp.check_output(
                [
                    "ffprobe",
                    "-v",
                    "error",
                    "-show_streams",
                    "-show_chapters",
                    "-of",
                    "json",
                    str(path),
                ]
            )
        )
        video = next(s for s in data["streams"] if s["codec_type"] == "video")
        if (
            [video["width"], video["height"]] != [dw, dh]
            or video["avg_frame_rate"] != "24/1"
            or int(video["nb_frames"]) != len(maps)
            or abs(float(video["duration"]) - len(maps) / 24.0) > 0.0005
            or video["color_transfer"] != ("smpte2084" if args.hdr else "bt709")
            or len(data["chapters"])
            != tags.read_text(encoding="utf-8").count("[CHAPTER]")
        ):
            raise ValueError("Timing or color verification failed.")
        if args.audio != "none":
            audio = next(s for s in data["streams"] if s["codec_type"] == "audio")
            if (
                int(audio["duration_ts"]) != len(maps) * 2000
                or int(audio["sample_rate"]) != 48000
            ):
                raise ValueError("Incorrect audio duration.")
        if args.output.exists():
            raise FileExistsError(args.output)
        path.replace(args.output)
    print("Verified", args.output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "folder", type=Path, help="The output directory from develop.py"
    )
    parser.add_argument("output", type=Path, help="New MP4 file")
    parser.add_argument(
        "--range", nargs=2, metavar=("FIRST", "LAST"), type=int, dest="limits"
    )
    parser.add_argument("--audio", choices=list(SOUNDS) + ["none"], default="mix")
    parser.add_argument(
        "--hdr", action="store_true", help="HEVC, 10-bit PQ with HDR10 metadata"
    )
    parser.add_argument("--hd", action="store_true", help="Scale UHD to 1920 × 1080")
    parser.add_argument(
        "--crf", type=float, help="Override the encoder quality setting"
    )
    parser.add_argument("--preset", default="slow", choices=["slow", "medium", "fast"])
    options = parser.parse_args()
    try:
        encode(options)
    except (ValueError, OSError, RuntimeError, sp.CalledProcessError) as exc:
        sys.exit(str(exc))
