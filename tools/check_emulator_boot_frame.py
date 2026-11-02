#!/usr/bin/env python3
"""Check a real mGBA boot screenshot for a nonblank rendered frame.

This is a boot/display smoke test, NOT a scripted encounter playthrough.
The screenshot must be captured by mGBA running under Xvfb, never by the
static tile-preview renderer.
"""
from pathlib import Path
from PIL import Image
import sys

if len(sys.argv) != 2:
    raise SystemExit("Usage: check_emulator_boot_frame.py screenshot.png")
path = Path(sys.argv[1])
if not path.is_file():
    raise AssertionError(f"mGBA screenshot missing: {path}")
with Image.open(path) as source:
    image = source.convert("RGB")
    width, height = image.size
    if width < 240 or height < 160:
        raise AssertionError(f"mGBA screenshot too small: {width}x{height}")
    colors = image.getcolors(maxcolors=1_000_000)
    if colors is None:
        unique_colors = ">1,000,000"
    else:
        unique_colors = len(colors)
    lit_pixels = sum(1 for r, g, b in image.getdata()
                     if max(r, g, b) >= 55)
    if colors is not None and len(colors) < 12:
        raise AssertionError(f"mGBA screenshot is nearly blank: {len(colors)} colors")
    if lit_pixels < 5000:
        raise AssertionError(f"mGBA screenshot has only {lit_pixels} visible pixels")
print(f"PASS: mGBA rendered nonblank {width}x{height} boot frame; "
      f"{unique_colors} colors, {lit_pixels} lit pixels")
print("NOT TESTED: title navigation, Etty map, Eree battle, defeat, victory, Fire Stone")
