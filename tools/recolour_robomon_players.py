#!/usr/bin/env python3
"""Safely recolour Robomon overworld sprites from pristine Git source.

Never process the previously recoloured PNGs: doing so compounds palette
damage and corrupts the transparency colour.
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

# Preserve original face, hair, outlines and shading. Modify only the
# original garment palette, not colours inferred from arbitrary pixel hues.
# The 16x32 walking/running cells have their upper body around y=12..23.
TARGETS = {
    "brendan": {
        "red": (55, 48, 210),       # Riku: royal-blue outfit
        "accent": (245, 210, 35),  # Riku: yellow trim
    },
    "may": {
        "red": (139, 56, 206),     # Mei: purple outfit
        "accent": (211, 47, 69),  # Mei: red heart accents
    },
}

def recolour(person, animation):
    rel = BASE / person / (animation + ".png")
    source = subprocess.check_output(
        ["git", "show", f"{ROOT_COMMIT}:{rel.as_posix()}"], cwd=ROOT
    )
    original = Image.open(io.BytesIO(source)).convert("RGBA")
    pixels = original.load()
    width, height = original.size
    # Pixel-level edits only on clothing areas. Do not touch faces, hair,
    # footwear or outlines. Transparent pixels remain transparent.
    for y in range(height):
        local_y = y % 32
        for x in range(width):
            r, g, b, a = pixels[x, y]
            if a < 128 or not (14 <= local_y <= 26):
                continue
            # Target strongly red cloth only, excluding brown hair and skin.
            if r > 105 and r > g * 1.65 and r > b * 1.35 and g < 115:
                base = TARGETS[person]["red"]
                brightness = max(0.56, min(1.13, (r + g + b) / 310))
                pixels[x, y] = (*[min(255, round(v * brightness)) for v in base], a)
    # Reserve transparency at index zero. Palette is built from sprite pixels
    # only; preserve RGB rather than allowing a magenta backdrop to be merged.
    opaque_colors = {}
    for r, g, b, a in original.getdata():
        if a >= 128:
            opaque_colors[(r, g, b)] = opaque_colors.get((r, g, b), 0) + 1
    # GBA sprites support 15 visible colours. Quantize only when required,
    # using the most frequent colours and never the transparent backdrop.
    if len(opaque_colors) > 15:
        from collections import Counter
        common = [rgb for rgb, _ in Counter(opaque_colors).most_common(15)]
        def nearest(rgb):
            return min(range(len(common)), key=lambda i: sum(
                (rgb[k] - common[i][k]) ** 2 for k in range(3)
            ))
        colors = common
    else:
        colors = list(opaque_colors)
        def nearest(rgb):
            return colors.index(rgb)
    out = Image.new("P", original.size)
    palette = [255, 0, 255]
    for rgb in colors:
        palette.extend(rgb)
    palette.extend([0] * (768 - len(palette)))
    out.putpalette(palette)
    out.putdata([
        0 if a < 128 else nearest((r, g, b)) + 1
        for r, g, b, a in original.getdata()
    ])
    out.info["transparency"] = 0
    target = ROOT / rel
    out.save(target)
    print(f"Restored and recoloured {rel}: {len(colors)} opaque colours")

for person in ("brendan", "may"):
    for animation in ("walking", "running"):
        recolour(person, animation)
