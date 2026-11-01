#!/usr/bin/env python3
"""Make separate Yuto/Yuna rival overworld sprites from approved Riku/Mei art.

This is an indexed-palette recolour of the existing 9-frame walking sheets.
Neither player's sprite or palette is modified. Yuto has green pixel dots,
never the star motif. Yuna retains Mei's face, hair shape and animations.
"""
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
PEOPLE = ROOT / "graphics/object_events/pics/people"
PALETTES = ROOT / "graphics/object_events/palettes"

def load_palette(name):
    lines = (PALETTES / (name + ".pal")).read_text().splitlines()
    if lines[:3] != ["JASC-PAL", "0100", "16"]:
        raise ValueError(f"Invalid 16-colour palette for {name}")
    colors = [tuple(map(int, row.split())) for row in lines[3:19]]
    if len(colors) != 16:
        raise ValueError(f"Expected 16 palette colours for {name}")
    return colors

def install(name, base, replacements, dots=False):
    original = Image.open(PEOPLE / base / "walking.png")
    if original.mode != "P" or original.size != (144, 32):
        raise ValueError(f"{base}: expected indexed 144x32 walking sheet")
    out = original.copy()
    if dots:
        for frame in range(9):
            offset = 16 * frame
            # Erase original star-coloured garment pixels, not face highlights.
            for y in range(22, 29):
                for x in range(2, 14):
                    if out.getpixel((offset + x, y)) == 9:
                        out.putpixel((offset + x, y), 10)
            # Small isolated green dots instead of stars, across the orange outfit.
            for x, y in ((5, 23), (8, 23), (11, 23),
                         (4, 25), (7, 25), (10, 25),
                         (5, 27), (8, 27), (11, 27)):
                if out.getpixel((offset + x, y)) in (10, 11, 12, 13):
                    out.putpixel((offset + x, y), 9)
    colors = load_palette(base)
    for index, rgb in replacements.items():
        colors[index] = rgb
    out.putpalette([v for color in colors for v in color] + [0] * (768 - 48))
    dest = PEOPLE / name
    dest.mkdir(parents=True, exist_ok=True)
    out.save(dest / "walking.png", transparency=0, optimize=True)
    pal = "JASC-PAL\n0100\n16\n" + "".join(
        f"{r} {g} {b}\n" for r, g, b in colors
    )
    (PALETTES / (name + ".pal")).write_text(pal)
    print(f"{name}: independent indexed walking sheet and palette installed")

# Riku remains brown-haired, blue and gold; only Yuto is blonde/orange/green.
install("yuto", "brendan", {
    1: (110, 72, 29), 2: (185, 132, 47), 3: (248, 209, 102),
    9: (56, 213, 73), 10: (255, 139, 38), 11: (184, 77, 22),
    12: (255, 177, 72), 13: (137, 57, 23),
}, dots=True)

# Mei remains untouched; Yuna uses the identical frame shapes and face.
install("yuna", "may", {
    4: (181, 126, 48), 5: (31, 100, 56),
    7: (247, 213, 102), 8: (155, 112, 40),
    10: (128, 227, 119), 11: (46, 160, 75),
    12: (82, 198, 95), 13: (28, 108, 53),
})
