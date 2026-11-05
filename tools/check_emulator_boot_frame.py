#!/usr/bin/env python3
"""Require a rendered screenshot from real mGBA, allowing initial black fades."""
from pathlib import Path
from PIL import Image
import sys

if len(sys.argv) < 2:
    raise SystemExit("Usage: check_emulator_boot_frame.py frame1.png [frame2.png ...]")
failures = []
for filename in sys.argv[1:]:
    path = Path(filename)
    if not path.is_file():
        failures.append(f"{path}: missing")
        continue
    with Image.open(path) as source:
        image = source.convert("RGB")
        width, height = image.size
        if width < 240 or height < 160:
            failures.append(f"{path}: too small ({width}x{height})")
            continue
        colors = image.getcolors(maxcolors=1_000_000)
        unique_colors = len(colors) if colors is not None else ">1,000,000"
        lit_pixels = sum(1 for r, g, b in image.getdata() if max(r, g, b) >= 55)
        if colors is not None and len(colors) < 12:
            failures.append(f"{path}: nearly blank ({len(colors)} colors)")
            continue
        if lit_pixels < 5000:
            failures.append(f"{path}: only {lit_pixels} visible pixels")
            continue
        print(f"PASS: mGBA rendered nonblank {width}x{height} frame at {path}; {unique_colors} colors, {lit_pixels} lit pixels")
        print("NOT TESTED: title navigation, Etty map, Eree battle, defeat, victory, Fire Stone")
        break
else:
    raise AssertionError("No valid rendered mGBA frame: " + "; ".join(failures))
