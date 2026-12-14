#!/usr/bin/env python3
"""Loaf Achieved, Barely — copy the bundled entry.png to the output dir.

Revision note: validation runs before copying, so an oversized or
malformed image can never reach the output directory.

Validates the PNG signature, dimensions (<=1024x1024) and size
(<=1 MiB) before writing, using only the standard library.
"""
import os
import struct
import sys
from pathlib import Path

MAX_BYTES = 1_048_576
MAX_DIM = 1024
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def validate(data: bytes) -> tuple[int, int]:
    if len(data) > MAX_BYTES:
        raise ValueError(f"entry.png is {len(data)} bytes, over {MAX_BYTES}")
    if len(data) < 24 or not data.startswith(PNG_SIGNATURE):
        raise ValueError("entry.png is not a PNG file")
    if data[12:16] != b"IHDR":
        raise ValueError("entry.png is missing its IHDR chunk")
    width, height = struct.unpack(">II", data[16:24])
    if not (0 < width <= MAX_DIM and 0 < height <= MAX_DIM):
        raise ValueError(f"entry.png dimensions {width}x{height} exceed {MAX_DIM}x{MAX_DIM}")
    return width, height


def main() -> int:
    source = Path(__file__).resolve().parent / "entry.png"
    data = source.read_bytes()
    width, height = validate(data)
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    out_dir.mkdir(parents=True, exist_ok=True)
    destination = out_dir / "entry.png"
    destination.write_bytes(data)
    print(f"wrote {destination} ({width}x{height}, {len(data)} bytes)")
    return 0


# Propagate the exit code so validation failures are not silent.
if __name__ == "__main__":
    sys.exit(main())
