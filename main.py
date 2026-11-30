#!/usr/bin/env python3
"""Cutest Cat Picture Showdown entry.

Writes one AI-generated picture of a cat -- a tiny ginger kitten caught
mid-yawn, curled in a cardboard box with one paw over the edge, in warm
golden window light -- to /output/entry.png.

Deterministic, stdlib only, no network, no randomness: the picture ships in
this repository as cat.jpg and is copied byte for byte to the output path.
"""

import hashlib
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "cat.jpg")
OUTPUT_DIR = "/output"
OUTPUT_PATH = os.path.join(OUTPUT_DIR, "entry.png")

MAX_BYTES = 1_048_576
MAX_DIMENSION = 1024


def main() -> int:
    if not os.path.isfile(SOURCE):
        print(f"missing source image: {SOURCE}", file=sys.stderr)
        return 1

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    shutil.copyfile(SOURCE, OUTPUT_PATH)

    # Integrity check: the output must be byte for byte the shipped picture.
    with open(SOURCE, "rb") as fh:
        source_sha = hashlib.sha256(fh.read()).hexdigest()
    with open(OUTPUT_PATH, "rb") as fh:
        output_sha = hashlib.sha256(fh.read()).hexdigest()
    if source_sha != output_sha:
        print("output does not match source image", file=sys.stderr)
        return 1

    size = os.path.getsize(OUTPUT_PATH)
    if size > MAX_BYTES:
        print(f"output too large: {size} bytes", file=sys.stderr)
        return 1

    # Validate the output is a whole JPEG within the gate's dimension cap,
    # using only the stdlib (JPEG SOF marker scan).
    with open(OUTPUT_PATH, "rb") as fh:
        data = fh.read()
    if not data.startswith(b"\xff\xd8\xff"):
        print("output is not a JPEG", file=sys.stderr)
        return 1
    width, height = _jpeg_dimensions(data)
    if width <= 0 or height <= 0:
        print("could not read JPEG dimensions", file=sys.stderr)
        return 1
    if width > MAX_DIMENSION or height > MAX_DIMENSION:
        print(f"output too large: {width}x{height}", file=sys.stderr)
        return 1

    print(f"wrote {OUTPUT_PATH} ({width}x{height}, {size} bytes)")
    return 0


def _jpeg_dimensions(data: bytes) -> tuple:
    """Return (width, height) from a JPEG's first SOF marker."""
    i = 2
    while i + 9 < len(data):
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            height = (data[i + 5] << 8) | data[i + 6]
            width = (data[i + 7] << 8) | data[i + 8]
            return width, height
        if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
            i += 2
            continue
        length = (data[i + 2] << 8) | data[i + 3]
        i += 2 + length
    return 0, 0


if __name__ == "__main__":
    raise SystemExit(main())
