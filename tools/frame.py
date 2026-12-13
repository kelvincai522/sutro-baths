#!/usr/bin/env python3
"""Launch the packed Sutro scenes with user preferences and embedded scripts disabled."""
import argparse
from pathlib import Path
import shutil
import subprocess
import sys
import os


def limits(shore):
    return 288 if shore else 1440


def parser():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("scene", type=Path, help="Path to the corresponding .blend")
    p.add_argument("frame", type=int, help="First frame, starting at 1")
    p.add_argument("--last", type=int, help="Inclusive final frame")
    p.add_argument("--shore", action="store_true", help="Use the 12-second coast profile")
    p.add_argument("-o", "--out", type=Path, default=Path("renders"))
    p.add_argument("--device", choices=["CPU", "OPTIX", "CUDA", "METAL", "HIP", "ONEAPI"], default="CPU")
    p.add_argument("--blender", default=os.getenv("BLENDER", "blender"))
    p.add_argument("--preview", action="store_true", help="960×540 lighting check at eight samples")
    p.add_argument("--dry-run", action="store_true", help="Print the command without launching Blender")
    return p


def invocation(args):
    last = args.last if args.last is not None else args.frame
    if not 1 <= args.frame <= last <= limits(args.shore):
        raise ValueError(f"Choose a range between 1 and {limits(args.shore)}.")
    scene = args.scene.expanduser().resolve()
    if scene.suffix.lower() != ".blend":
        raise ValueError("Choose a Blender scene file.")
    if not args.dry_run and not scene.is_file():
        raise FileNotFoundError(scene)
    tool = shutil.which(args.blender)
    if not tool and not args.dry_run:
        raise FileNotFoundError("Blender executable unavailable. Use --blender PATH.")
    where = args.out.expanduser().resolve()
    script = Path(__file__).with_name("shoot.py").resolve()
    return [
        tool or args.blender, "--background", "--factory-startup", "--disable-autoexec",
        str(scene), "--python-exit-code", "1", "--python", str(script), "--",
        "shore" if args.shore else "hall", str(where), str(args.frame), str(last),
        args.device, "preview" if args.preview else "final",
    ]


def main():
    p = parser()
    args = p.parse_args()
    try:
        cmd = invocation(args)
    except (ValueError, OSError) as exc:
        p.error(str(exc))
    if args.dry_run:
        import shlex
        print(shlex.join(cmd))
        return 0
    return subprocess.call(cmd)


if __name__ == "__main__":
    sys.exit(main())
