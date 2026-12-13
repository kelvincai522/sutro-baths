"""Keep English descriptions of sounds optional on the full film."""

import json
import re
import struct
import subprocess as sp


def attach(args, source, index=2):
    """Add a WebVTT track to an FFmpeg command with video and audio already mapped."""
    first = args.index("-map")
    args[first:first] = ["-i", str(source)]
    last = args.index("-movflags")
    args[last:last] = [
        "-map", f"{index}:s:0",
        "-c:s", "mov_text",
        "-metadata:s:s:0", "language=eng",
        "-metadata:s:s:0", "handler_name=Sounds and music",
        "-disposition:s:0", "0",
    ]


def _boxes(file, start, end, kind):
    while start + 8 <= end:
        file.seek(start)
        size, tag = struct.unpack(">I4s", file.read(8))
        prefix = 8
        if size == 1:
            size = struct.unpack(">Q", file.read(8))[0]
            prefix = 16
        elif size == 0:
            size = end - start
        if size < prefix or start + size > end:
            raise ValueError("Invalid MP4 box size.")
        if tag == kind:
            yield start + prefix, start + size
        start += size


def finalize(path, source):
    """Check the newly assembled file before moving it to the requested output."""
    # Some muxers automatically enable the first caption track. Only change
    # the enabled bit of this specific track, leaving chapter markers alone.
    with path.open("r+b") as file:
        moov, = _boxes(file, 0, path.stat().st_size, b"moov")
        positions = []
        for track in _boxes(file, *moov, b"trak"):
            media, = _boxes(file, *track, b"mdia")
            handler, = _boxes(file, *media, b"hdlr")
            file.seek(handler[0]+8)
            if file.read(4) not in (b"sbtl", b"subt"):
                continue
            header, = _boxes(file, *track, b"tkhd")
            positions.append(header[0]+3)
        if len(positions) != 1:
            raise ValueError("Expected one caption track.")
        flag = positions[0]
        file.seek(flag)
        value = file.read(1)[0]
        if value & 1:
            file.seek(flag)
            file.write(bytes([value & 0xFE]))
    info = json.loads(sp.check_output([
        "ffprobe", "-v", "error", "-select_streams", "s",
        "-show_streams", "-of", "json", str(path)
    ]))
    stream, = info["streams"]
    if (stream["disposition"]["default"] or stream["codec_name"] != "mov_text"
            or stream["tags"]["language"] != "eng"):
        raise ValueError("Unexpected caption settings.")
    got = sp.check_output([
        "ffmpeg", "-v", "error", "-nostdin", "-i", str(path),
        "-map", "0:s:0", "-f", "webvtt", "-"
    ]).decode("utf-8")
    # FFmpeg may omit the hours from a short WebVTT file.
    got = re.sub(r"(^| --> )(?=\d\d:\d\d\.)", r"\g<1>00:", got, flags=re.M)
    if got.strip().replace("\r", "") != source.read_text(encoding="utf-8").strip():
        raise ValueError("Caption text or timing changed during encoding.")
    print("Verified", got.count(" --> "), "optional sound captions.")
