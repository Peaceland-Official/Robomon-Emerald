#!/usr/bin/env python3
"""Generate Robomon's hand-pixelled 64x48 small white airplane sprite.

Run: python3 tools/generate_robomon_airplane.py
Uses only Python's standard library. Transparent PNG, no generative AI.
"""
from pathlib import Path
import struct
import zlib

W, H = 64, 48
pixels = [[(0, 0, 0, 0) for _ in range(W)] for _ in range(H)]

def rect(x1, y1, x2, y2, color):
    for y in range(max(0, y1), min(H, y2)):
        for x in range(max(0, x1), min(W, x2)):
            pixels[y][x] = color

outline = (45, 62, 84, 255)
white = (245, 248, 247, 255)
shade = (186, 204, 213, 255)
blue = (64, 145, 189, 255)
red = (211, 76, 67, 255)
# Top-down silhouette: tail, fuselage, main wings, nose.
rect(27, 6, 37, 43, outline)
rect(28, 7, 36, 42, white)
rect(29, 9, 35, 16, blue)
rect(30, 17, 34, 38, shade)
rect(30, 7, 34, 10, white)
rect(24, 32, 40, 36, outline)
rect(25, 33, 39, 35, white)
rect(29, 35, 35, 43, outline)
rect(30, 35, 34, 42, red)
rect(9, 19, 55, 26, outline)
rect(10, 20, 54, 25, white)
rect(13, 24, 27, 27, shade)
rect(37, 24, 51, 27, shade)
rect(28, 16, 36, 32, outline)
rect(29, 17, 35, 31, white)
rect(30, 18, 34, 22, blue)
rect(30, 24, 34, 26, blue)
rect(30, 28, 34, 30, blue)
# Light grey wingtip details.
rect(10, 21, 13, 24, shade)
rect(51, 21, 54, 24, shade)

def chunk(tag, data):
    return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)

scanlines = b"".join(b"\x00" + bytes(channel for pixel in row for channel in pixel) for row in pixels)
png = (b"\x89PNG\\r\\n\\x1a\\n"
       + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 6, 0, 0, 0))
       + chunk(b"IDAT", zlib.compress(scanlines, 9))
       + chunk(b"IEND", b""))
out = Path("graphics/robomon/airplane.png")
out.parent.mkdir(parents=True, exist_ok=True)
out.write_bytes(png)
print(f"Created {out} ({W}x{H})")
