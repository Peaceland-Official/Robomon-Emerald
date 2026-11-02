#!/usr/bin/env python3
"""Compare frames from a real mGBA run after elapsed time and keyboard input.

This is an emulator progress smoke test, not proof of Etty navigation or an
Eree encounter playthrough. Animation alone can change pixels, so the
screenshots must still be inspected before claiming input reached a menu.
"""
from pathlib import Path
from PIL import Image, ImageChops
import sys

if len(sys.argv) < 4:
    raise SystemExit("Usage: check_emulator_progress_frames.py boot.png title.png after_start.png [after_confirm.png]")

frames = []
for name in sys.argv[1:]:
    with Image.open(name) as source:
        frames.append((Path(name).name, source.convert("RGB")))
dimensions = {frame.size for _, frame in frames}
if len(dimensions) != 1:
    raise AssertionError(f"Emulator frames have inconsistent sizes: {dimensions}")

width, height = frames[0][1].size
# The SDL window occupies the middle of the Xvfb desktop; exclude its black
# borders when measuring change. This remains a smoke test, not image OCR.
region = (width // 5, height // 5, width * 4 // 5, height * 4 // 5)
for (before_name, before), (after_name, after) in zip(frames, frames[1:]):
    a, b = before.crop(region), after.crop(region)
    diff = ImageChops.difference(a, b).convert("RGB")
    changed = sum(1 for r, g, bl in diff.getdata() if max(r, g, bl) > 24)
    total = a.width * a.height
    percent = 100 * changed / total
    print(f"{before_name} -> {after_name}: {changed}/{total} pixels changed ({percent:.2f}%)")
    if changed < 1000:
        raise AssertionError(f"Emulator display did not visibly progress from {before_name} to {after_name}")
print("PASS: real mGBA frames changed over time / after attempted keyboard input")
print("NOT TESTED: successful menu selection, overworld navigation, Eree battle, rewards or respawn")
