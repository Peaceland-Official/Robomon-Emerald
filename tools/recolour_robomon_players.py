#!/usr/bin/env python3
"""Recolour player outfits without quantizing or damaging original sprite palettes.

Always use the original Git revision as source, so repeat runs are idempotent.
Keep the original indexed pixel data and edit only suitable garment palette
entries; never quantize skin, hair, outlines or transparency.
"""
from pathlib import Path
import io
import subprocess
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
BASE = Path("graphics/object_events/pics/people")
ROOT_COMMIT = subprocess.check_output(
    ["git", "rev-list", "--max-parents=0", "HEAD"], cwd=ROOT, text=True
).splitlines()[0]

# Original red garment shades are mapped to a consistent outfit palette.
# Original pixel indices, shading boundaries and animation frames stay intact.
OUTFIT = {
    "brendan": (48, 58, 203),  # Riku: royal blue
    "may": (133, 54, 185),     # Mei: purple
}

def is_red_garment(r, g, b):
    # Avoid pink skin, brown hair, pale highlights and dark outlines.
    return r >= 110 and r > g * 1.65 and r > b * 1.45 and g < 120 and b < 125

def recolour(person, animation):
    rel = BASE / person / (animation + ".png")
    source = subprocess.check_output(
        ["git", "show", f"{ROOT_COMMIT}:{rel.as_posix()}"], cwd=ROOT
    )
    original = Image.open(io.BytesIO(source))
    if original.mode != "P":
        raise ValueError(f"{rel}: expected indexed PNG, got {original.mode}")
    original.load()
    palette = original.getpalette()
    if palette is None:
        raise ValueError(f"{rel}: missing palette")
    used = set(original.getdata())
    transparency = original.info.get("transparency")
    if isinstance(transparency, int):
        used.discard(transparency)
    # Never add colours or remap pixels. Only replace selected existing
    # palette entries, preserving all 16 indexed slots and transparency.
    replacements = 0
    base = OUTFIT[person]
    for index in sorted(used):
        if index * 3 + 2 >= len(palette):
            continue
        r, g, b = palette[index * 3:index * 3 + 3]
        if not is_red_garment(r, g, b):
            continue
        # Relative luminance keeps existing dark and light garment shades.
        intensity = max(0.55, min(1.25, (r + g + b) / 330.0))
        new_rgb = [min(255, round(channel * intensity)) for channel in base]
        palette[index * 3:index * 3 + 3] = new_rgb
        replacements += 1
    result = original.copy()
    result.putpalette(palette)
    result.save(ROOT / rel, transparency=transparency)
    print(f"{rel}: recoloured {replacements} palette entries; original indices preserved")

for person in ("brendan", "may"):
    for animation in ("walking", "running"):
        recolour(person, animation)
