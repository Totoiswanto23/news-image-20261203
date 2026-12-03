#!/usr/bin/env python3
"""news-image-20261203 entry (Python 3.13, standard library only).

Copies the entry image beside this file to /output/entry.png
(MAKEFUN_OUTPUT_DIR stands in for /output outside the grader).

Run it:
    mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py

The gate takes a whole PNG or JPEG of at most 1 MiB and 1024 by 1024
pixels. This program copies entry.png either way, but it names on stderr
each limit the picture is past, so a local run shows it before submitting.
It also verifies the copy is byte for byte the source.
"""
import hashlib
import os
import shutil
import struct
import sys

MAX_BYTES = 1_048_576
MAX_WIDTH = 1024
MAX_HEIGHT = 1024

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")


def picture_size(data):
    """Width and height from a PNG IHDR or a JPEG frame header, else None."""
    if len(data) >= 24 and data[:8] == b"\x89PNG\r\n\x1a\n" and data[12:16] == b"IHDR":
        w, h = struct.unpack(">II", data[16:24])
        return w, h
    if len(data) >= 3 and data[:2] == b"\xff\xd8":
        at = 2
        while at + 9 <= len(data) and data[at] == 0xFF:
            marker = data[at + 1]
            if marker == 0xFF:
                at += 1
            elif marker in (0x01,) or 0xD0 <= marker <= 0xD8:
                at += 2
            elif 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
                h = (data[at + 5] << 8) | data[at + 6]
                w = (data[at + 7] << 8) | data[at + 8]
                return w, h
            elif marker in (0xD9, 0xDA):
                return None
            else:
                at += 2 + ((data[at + 2] << 8) | data[at + 3])
    return None


def picture_refusals(data):
    """Each gate limit the picture is past, one line each."""
    found = []
    if len(data) > MAX_BYTES:
        found.append(
            f"picture cap: entry.png is {len(data):,} bytes "
            f"(max {MAX_BYTES:,})"
        )
    size = picture_size(data)
    if size is None:
        found.append(
            "picture: entry.png is neither a PNG nor a JPEG whose size "
            "can be read (by its first bytes, whatever its name says)"
        )
    elif size[0] > MAX_WIDTH or size[1] > MAX_HEIGHT:
        found.append(
            f"picture cap: entry.png is {size[0]}x{size[1]} pixels "
            f"(max {MAX_WIDTH}x{MAX_HEIGHT})"
        )
    elif size[0] < 1 or size[1] < 1:
        found.append(
            f"picture cap: entry.png is {size[0]}x{size[1]} pixels (min 1x1)"
        )
    return found


def main():
    with open(SRC, "rb") as fh:
        data = fh.read()
    refusals = picture_refusals(data)
    if refusals:
        print("main.py: entry.png is past the gate limits:", file=sys.stderr)
        for line in refusals:
            print(f"  {line}", file=sys.stderr)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, "entry.png")
    shutil.copyfile(SRC, dest)
    with open(dest, "rb") as fh:
        copied = fh.read()
    if hashlib.sha256(copied).hexdigest() != hashlib.sha256(data).hexdigest():
        print("main.py: copied entry.png differs from the source", file=sys.stderr)
        return 1
    size = picture_size(data)
    print(
        f"main.py: copied entry.png ({len(data):,} bytes, "
        f"{size[0]}x{size[1]} pixels) to {dest}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
