"""Generate the original small neutral reference-room texture."""
# SPDX-License-Identifier: Apache-2.0
import argparse
from pathlib import Path
import struct
import zlib


def chunk(kind, data):
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))


def build():
    side = 32
    # Broad, low-contrast bands: intentionally no high-frequency texture noise.
    rows = []
    for y in range(side):
        value = 235 if 8 <= y < 16 else 255
        rows.append(b"\x00" + bytes([value, value, value]) * side)
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", struct.pack(">IIBBBBB", side, side, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(b"".join(rows), 9))
            + chunk(b"IEND", b""))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(build())


if __name__ == "__main__":
    main()
