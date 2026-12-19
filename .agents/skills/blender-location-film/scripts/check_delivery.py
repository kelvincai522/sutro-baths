"""Verify a constant-frame-rate movie against an explicit delivery spec."""

import argparse
from fractions import Fraction
import json
import subprocess


def probe(path, *options):
    command = ["ffprobe", "-v", "error", *options, "-of", "json", "-i", path]
    return json.loads(subprocess.check_output(command))


def verify(args):
    streams = probe(args.movie, "-show_streams")["streams"]
    video = next((s for s in streams if s["codec_type"] == "video"
                  and not s.get("disposition", {}).get("attached_pic")), None)
    if video is None:
        raise ValueError("no video stream")
    if (video["width"], video["height"]) != (args.width, args.height):
        raise ValueError(f"unexpected dimensions {video['width']}x{video['height']}")
    if Fraction(video["avg_frame_rate"]) != args.fps:
        raise ValueError(f"unexpected frame rate {video['avg_frame_rate']}")
    if args.require_audio and not any(s["codec_type"] == "audio" for s in streams):
        raise ValueError("missing audio")
    index = str(video["index"])
    frames = probe(args.movie, "-select_streams", index, "-show_frames",
                   "-show_entries", "frame=best_effort_timestamp")["frames"]
    if len(frames) != args.frames:
        raise ValueError(f"expected {args.frames} frames, found {len(frames)}")
    tick = Fraction(video["time_base"])
    first = int(frames[0]["best_effort_timestamp"])
    previous = first - 1
    for i, frame in enumerate(frames):
        pts = int(frame["best_effort_timestamp"])
        if pts <= previous or abs((pts - first) * tick - i / args.fps) > tick:
            raise ValueError(f"irregular timestamp at zero-based frame {i}")
        previous = pts
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-i", args.movie,
                    "-map", "0:" + index, "-map", "0:a?", "-f", "null", "-"], check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("movie")
    for name in ("width", "height", "frames"):
        parser.add_argument("--" + name, type=int, required=True)
    parser.add_argument("--fps", required=True)
    parser.add_argument("--require-audio", action="store_true")
    args = parser.parse_args()
    try:
        args.fps = Fraction(args.fps)
        if min(args.fps, args.width, args.height, args.frames) <= 0:
            raise ValueError("dimensions, rate and count must be positive")
        verify(args)
    except (OSError, subprocess.CalledProcessError, ValueError, ZeroDivisionError, KeyError) as exc:
        parser.error(str(exc))
    print(f"Verified {args.frames} frames at {args.fps} fps, {args.width}x{args.height}")


if __name__ == "__main__":
    main()
