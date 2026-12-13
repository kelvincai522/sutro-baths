"""Feed the 10-bit encoder in exposure order and fill static light metadata at the end.

The last image can change both MaxCLL and MaxFALL. Reserve exactly their four
bytes in each content light level SEI, including in hvcC. Check structure, input
checksums and all picture units before and after writing the measured values.
"""
import hashlib
import json
import os
from pathlib import Path
import shutil
import struct
import subprocess
import sys

from loadpress import Roll, records
from telecine import EDIT, PROBE, Segment, inspect, maxes, specify

RESERVED = (999, 199)
PREFIX = bytes.fromhex("4e 01 90 04")


def payload(levels):
    top, average = levels
    if not (256 <= top <= 1001 and 4 <= average < 256):
        raise ValueError("Need a separate encoding pass for this light range")
    value = struct.pack(">HH", *levels)
    if b"\x00\x00" in value:
        raise ValueError("Emulation prevention requires a change in SEI length")
    return value


def headers(fp, expected):
    fp.seek(0)
    head = fp.read(1024 * 1024)
    box = head.index(b"hvcC")
    end = box - 4 + struct.unpack_from(">I", head, box - 4)[0]
    assert end <= len(head) and head[box + 4] == 1
    assert head[box + 25] & 3 == 3
    ptr = box + 27
    found = []
    for _ in range(head[box + 26]):
        code, n = struct.unpack_from(">BH", head, ptr)
        ptr += 3
        for _ in range(n):
            length = struct.unpack_from(">H", head, ptr)[0]
            ptr += 2
            raw = head[ptr:ptr+length]
            if code & 63 == 39 and raw.startswith(PREFIX):
                assert raw == PREFIX + expected + b"\x80"
                found.append(ptr + len(PREFIX))
            ptr += length
    assert ptr == end and len(found) == 1
    return found


def inventory(path, levels, length):
    expected = payload(levels)
    command = PROBE + ["-select_streams", "v:0", "-show_packets",
                       "-show_entries", "packet=size,pos,flags", "-of", "json", str(path)]
    packets = json.loads(subprocess.check_output(command))["packets"]
    assert len(packets) == length
    pictures = hashlib.sha256()
    keys = 0
    with path.open("rb") as fp:
        entries = headers(fp, expected)
        for pkt in packets:
            base = int(pkt["pos"])
            fp.seek(base)
            data = fp.read(int(pkt["size"]))
            i = light = vcl = 0
            while i < len(data):
                size = struct.unpack_from(">I", data, i)[0]
                i += 4
                assert size >= 2 and i + size <= len(data)
                kind = (data[i] >> 1) & 63
                if kind < 32:
                    pictures.update(data[i-4:i+size])
                    vcl += 1
                elif kind == 39 and data[i:i+4] == PREFIX:
                    assert data[i:i+size] == PREFIX + expected + b"\x80"
                    entries.append(base + i + len(PREFIX))
                    light += 1
                i += size
            key = "K" in pkt["flags"]
            assert vcl and i == len(data) and light == int(key)
            keys += int(key)
    assert keys == (length + 71)//72 and len(set(entries)) == keys + 1
    return pictures.hexdigest(), entries


def finish(path, seg, old, final):
    inspect(path, seg, old, False)
    digest, positions = inventory(path, old, seg.length)
    source = payload(old)
    target = payload(final)
    with path.open("r+b") as stream:
        for pos in positions:
            stream.seek(pos)
            assert stream.read(4) == source
            stream.seek(pos)
            stream.write(target)
        stream.flush()
        os.fsync(stream.fileno())
    assert inventory(path, final, seg.length) == (digest, positions)
    inspect(path, seg, final)
    print("Content light levels", final, "copies", len(positions),
          "picture data unchanged", digest, flush=True)


def encode(key, first=1, last=1440):
    seg = Roll(first, last, "H")
    seg.key = key
    seg.precheck()
    stage = EDIT / (".tmp-" + key + ".mp4")
    dest = EDIT / (key + ".mp4")
    args = seg.raw() + specify(RESERVED, workers=7, extra="info=0") + [str(stage)]
    seg.ffmpeg(args, records / (key + "-hdr10.log"))
    seg.validate()
    actual = maxes(seg)
    finish(stage, seg, RESERVED, actual)
    stage.replace(dest)


def test():
    # The earlier two-GOP sample makes an independent, reversible fixture.
    src = EDIT / "aerial.mp4"
    checked = EDIT / ".roundtrip-cll.mp4"
    seg = Segment(1,144,"H")
    shutil.copyfile(src, checked)
    previous = (985, 67)
    finish(checked, seg, previous, RESERVED)
    finish(checked, seg, RESERVED, previous)
    assert checked.read_bytes() == src.read_bytes()
    checked.unlink()
    print("Byte-exact metadata round trip", flush=True)


if __name__ == "__main__":
    if sys.argv[1:] == ["--test"]:
        test()
    elif sys.argv[1:] == ["--trial"]:
        encode("proof-cll", 1, 8)
    elif sys.argv[1:] == ["--film"]:
        encode("tidewater-pq")
    else:
        raise SystemExit("Choose --test, --trial or --film")
