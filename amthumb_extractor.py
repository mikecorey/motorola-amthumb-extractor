#!/usr/bin/env python3
"""
Extract RGB565 thumbnails from legacy Motorola BREW
amthumb.db (MABD) thumbnail databases.

Reverse-engineered from a Motorola KRZR microSD card.
"""

import argparse
import struct
from pathlib import Path

import numpy as np
from PIL import Image


def extract(source, output, scale=1):
    data = Path(source).read_bytes()

    if data[:4] != b"MABD":
        raise ValueError("Invalid MABD file signature")

    record_size = struct.unpack_from("<I", data, 0x2C)[0]
    header_size = struct.unpack_from("<I", data, 0x38)[0]

    if record_size < 20 or not 60 <= header_size <= len(data):
        raise ValueError("Invalid database structure")

    count = (len(data) - header_size) // record_size

    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)

    extracted = 0

    for i in range(count):
        start = header_size + i * record_size
        record = data[start:start + record_size]

        timestamp, length, w, h, flags = struct.unpack_from(
            "<5I", record
        )

        # Rows are padded to a 32-bit boundary.
        stride = (w + 1) & ~1
        size = stride * h * 2

        if not w or not h or size + 20 > len(record):
            continue

        # Decode little-endian RGB565 pixels.
        pixels = np.frombuffer(
            record[20:20 + size],
            dtype="<u2"
        ).reshape(h, stride)

        # Flip vertically and remove row padding.
        pixels = pixels[::-1, :w].astype(np.int32)

        rgb = np.stack([
            ((pixels >> 11) & 31) * 255 // 31,
            ((pixels >> 5) & 63) * 255 // 63,
            (pixels & 31) * 255 // 31
        ], axis=-1).astype(np.uint8)

        image = Image.fromarray(rgb)

        if scale > 1:
            image = image.resize(
                (w * scale, h * scale),
                Image.Resampling.NEAREST
            )

        destination = output / f"thumb_{i:04d}.png"
        image.save(destination)

        extracted += 1
        print(f"Extracted {destination}: {w}x{h}")

    print(f"Recovered {extracted} thumbnails from {count} slots.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Extract legacy Motorola MABD thumbnails."
    )

    parser.add_argument("source", help="Path to amthumb.db")
    parser.add_argument("-o", "--output", default="recovered")
    parser.add_argument("-s", "--scale", type=int, default=1)

    args = parser.parse_args()

    if args.scale < 1:
        parser.error("Scale must be at least 1")

    extract(args.source, args.output, args.scale)