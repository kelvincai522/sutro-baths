#!/usr/bin/env python3
"""Validate the timing and packaging of a delivery using FFmpeg and FFprobe."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

FRAMES = {"shore": 288, "hall": 1440, "combined": 1728, "hd": 1440, "hdr": 1440}
CHAPTERS = {"shore": 0, "hall": 11, "combined": 12, "hd": 11, "hdr": 11}


def require(ok, why):
    if not ok:
        raise ValueError(why)


def validate(movie, edition):
    n = FRAMES[edition]
    by_type = {s["codec_type"]: s for s in movie["streams"]}
    for kind in ["video", "audio", "subtitle"]:
        require(kind in by_type, "Missing " + kind)
    v, a, c = (by_type[kind] for kind in ["video", "audio", "subtitle"])
    w, h = (1920, 1080) if edition == "hd" else (3840, 2160)
    require((v["width"], v["height"]) == (w, h), f"Expected {w} × {h}")
    require(v["avg_frame_rate"] == v["r_frame_rate"] == "24/1", "Expected 24 fps")
    require(int(v["nb_frames"]) == n, f"Expected {n} frames")
    if edition == "hdr":
        require((v["codec_name"], v["codec_tag_string"], v["pix_fmt"]) ==
                ("hevc", "hvc1", "yuv420p10le"), "Expected 10-bit HEVC")
        color = ("bt2020nc", "smpte2084", "bt2020")
    else:
        require(v["codec_name"] == "h264" and v["pix_fmt"] == "yuv420p", "Expected the AVC release")
        color = ("bt709", "bt709", "bt709")
    require(tuple(v[x] for x in ("color_space", "color_transfer", "color_primaries")) == color,
            "Unexpected color metadata")
    require(a["codec_name"] == "aac" and a["channels"] == 2 and int(a["sample_rate"]) == 48000,
            "Expected 48 kHz stereo AAC")
    require(a["time_base"] == "1/48000" and int(a["duration_ts"]) == n * 2000,
            "Stereo mix length differs from picture")
    for track in (v, a, movie["format"]):
        require(abs(float(track["start_time"])) < 1e-6, "Nonzero start timestamp")
        require(abs(float(track["duration"]) - n/24) < .0011, "Incorrect track duration")
    require(c["codec_name"] == "mov_text" and not c["disposition"]["default"], "Expected optional captions")
    chapters = movie.get("chapters", [])
    require(len(chapters) == CHAPTERS[edition], "Unexpected chapter count")
    previous = 0.
    for row in chapters:
        require(abs(float(row["start_time"]) - previous) < .0011, "Gap in chapters")
        require(row.get("tags", {}).get("title"), "A chapter title is missing")
        previous = float(row["end_time"])
        require(previous > float(row["start_time"]), "Empty chapter")
    if chapters:
        require(abs(previous-n/24) < .0011, "Last chapter ends early")
    if edition == "combined":
        require(abs(float(chapters[1]["start_time"]) - 12) < .0011, "Shore to hall cut missing")


def check(path, edition, decode=False):
    p = str(path.resolve())
    movie = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_streams", "-show_format", "-show_chapters", "-of", "json", p]))
    validate(movie, edition)
    if decode:
        # Compute a frame hash after decoding. Reordering follows presentation time.
        raw = subprocess.check_output([
            "ffmpeg", "-v", "error", "-xerror", "-nostdin", "-i", p, "-map", "0:v:0",
            "-fps_mode", "passthrough", "-f", "framehash", "-hash", "sha256", "-"])
        rows = [row.split(b",") for row in raw.splitlines() if row and row[0:1].isdigit()]
        require([int(row[2]) for row in rows] == list(range(FRAMES[edition])), "Invalid presentation order")
        require(len({row[-1].strip() for row in rows}) == FRAMES[edition], "Repeated decoded frame")
    h = hashlib.sha256()
    with path.open("rb") as f:
        for b in iter(lambda: f.read(1048576), b""):
            h.update(b)
    return {"edition": edition, "path": path.name, "frames": FRAMES[edition],
            "decoded": decode, "sha256": h.hexdigest()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("edition", choices=tuple(FRAMES))
    parser.add_argument("video", type=Path)
    parser.add_argument("--decode", action="store_true", help="Check every decoded video frame")
    args = parser.parse_args()
    try:
        record = check(args.video, args.edition, args.decode)
    except (ValueError, KeyError, IndexError, TypeError, OSError, subprocess.CalledProcessError) as e:
        parser.error(str(e))
    print(json.dumps(record, indent=2))


if __name__ == "__main__":
    main()
