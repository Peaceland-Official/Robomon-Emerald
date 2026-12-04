#!/usr/bin/env python3
"""Fix Mei's Gen III battle back sprite without changing her silhouette.

The existing 64x256 battle back sheet was authored with its own 16-colour
palette (green hat), but the engine loads the *shared* Mei trainer palette
from graphics/trainers/palettes/may.pal. Its original pixel indices do not
match that palette, causing corrupted hair, face, and clothes in Delta.

Map each original colour index to the matching shared trainer-palette index.
The cap and garment colours use Mei's approved pink outfit shades. All four
64x64 battle animation frames retain their exact shapes and transparency.
"""
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SPRITE = ROOT / "graphics/trainers/back_pics/may.png"
PALETTE = ROOT / "graphics/trainers/palettes/may.pal"

# Original May battle-back PNG indices -> corrected shared Mei trainer palette.
# Skin/hair/ink remain their original RGB shades; only green hat and
# red garment shades become the pink outfit of intro/overworld Mei.
REMAP = (
    0,   # transparent
    9,   # pale skin
    5,   # light skin
    4,   # shaded skin
    3,   # brown hair
    7,   # grey shading
    6,   # dark ink
    2,   # brown hair highlight
    1,   # dark brown hair
    10,  # grey-white
    11,  # light green hat -> light pink
    13,  # dark green hat -> medium pink
    11,  # red outfit highlight -> light pink
    14,  # dark red outfit -> dark pink
    8,   # white highlight
    12,  # black outline
)

EXPECTED_SOURCE_COLORS = (
    (115, 197, 164), (255, 222, 205), (222, 164, 148),
    (205, 131, 115), (123, 90, 82), (98, 98, 115),
    (41, 57, 65), (164, 106, 82), (74, 49, 57),
    (205, 205, 222), (139, 222, 115), (98, 156, 90),
    (255, 98, 90), (197, 65, 65), (255, 255, 255),
    (0, 0, 0),
)

def main():
    sprite = Image.open(SPRITE)
    if sprite.mode != "P" or sprite.size != (64, 256):
        raise ValueError("Unexpected Mei battle-back image format/dimensions")
    palette = sprite.getpalette()
    original = tuple(tuple(palette[i * 3:i * 3 + 3]) for i in range(16))
    if original != EXPECTED_SOURCE_COLORS:
        raise ValueError("Mei battle-back palette changed; inspect before remapping")

    lines = PALETTE.read_text().splitlines()
    if lines[:3] != ["JASC-PAL", "0100", "16"]:
        raise ValueError("Expected 16-colour trainer palette")
    colors = [tuple(map(int, line.split())) for line in lines[3:19]]
    if len(colors) != 16:
        raise ValueError("Expected 16 trainer palette entries")
    if (colors[11], colors[13], colors[14]) != (
        (247, 144, 181), (207, 78, 128), (182, 44, 89)
    ):
        raise ValueError("Approved Mei pink shades are missing")

    pixels = list(sprite.getdata())
    if any(index >= 16 for index in pixels):
        raise ValueError("Unexpected pixel index in Mei back sprite")

    # Delta gameplay evidence (Nov 4): the original May back sprite has
    # bare upper arms even after the pink palette remap. Cover only the
    # skin-coloured pixels in the two arm regions of each 64x64 frame.
    # Never change the head, hair, transparency, outline, or silhouette.
    # Work in ORIGINAL palette indices before applying REMAP.
    # Target SOURCE indices that REMAP converts to light/medium/dark pink.
    sleeve_shades = {1: 10, 2: 11, 3: 13}
    covered_per_frame = []
    for frame in range(4):
        changed = 0
        for y in range(24, 64):
            for x in range(64):
                # The earlier 34..58 mask left exposed forearms at the
                # bottom of frames 0/3 and the raised/extended poses in
                # frames 1/2. These additional masks were reviewed against
                # the ACTUAL recoloured 4-frame PNG from Actions 41880082122.
                # Keep the face (middle/upper pixels) and all outlines.
                original_arm = 34 <= y < 59 and 10 <= x < 55 and (x <= 25 or x >= 40)
                arm_extension = (
                    (frame in (0, 3) and (
                        (y >= 59 and (x <= 24 or x >= 40))
                        or (47 <= y <= 55 and 36 <= x <= 40)))
                    or (frame == 1 and (
                        (y >= 45 and 32 <= x <= 43)
                        or (45 <= y <= 51 and 25 <= x <= 30)))
                    or (frame == 2 and y >= 53 and x <= 12)
                )
                if not (original_arm or arm_extension):
                    continue
                offset = (frame * 64 + y) * 64 + x
                old = pixels[offset]
                if old in sleeve_shades:
                    pixels[offset] = sleeve_shades[old]
                    changed += 1
        covered_per_frame.append(changed)
    if sum(covered_per_frame) < 20:
        raise ValueError(
            f"Mei arm-sleeve recolour affected too few pixels: {covered_per_frame}"
        )
    print(f"Mei covered sleeves: original skin pixels recoloured by frame: {covered_per_frame}")

    result = Image.new("P", sprite.size)
    result.putpalette([channel for color in colors for channel in color]
                      + [0] * (256 * 3 - 16 * 3))
    result.putdata([REMAP[index] for index in pixels])
    result.save(SPRITE, optimize=True, transparency=0)

    check = Image.open(SPRITE)
    assert check.size == (64, 256) and check.mode == "P"
    assert sum(pixel != 0 for pixel in check.getdata()) == sum(
        pixel != 0 for pixel in pixels
    ), "Sprite silhouette changed"
    print("Mei battle back: 4 frames reindexed; approved pink palette; silhouette unchanged")

def fix_riku():
    path = ROOT / "graphics/trainers/back_pics/brendan.png"
    sprite = Image.open(path)
    assert sprite.mode == "P" and sprite.size == (64, 256)
    colors = [tuple(map(int, line.split())) for line in
              (ROOT / "graphics/trainers/palettes/brendan.pal").read_text().splitlines()[3:19]]
    assert len(colors) == 16
    palette = sprite.getpalette()
    source = [tuple(palette[i*3:i*3+3]) for i in range(16)]
    # Stock Brendan has a white cap, green headband, red backpack and
    # exposed arms. Recolour those regions to Riku's hair and blue outfit.
    pixels = list(sprite.getdata())
    assert max(pixels) < 16
    output = []
    for frame in range(4):
        opaque = [(x,y) for y in range(64) for x in range(64)
                  if pixels[(frame*64+y)*64+x]]
        top = min(y for x,y in opaque)
        for y in range(64):
            for x in range(64):
                i = pixels[(frame*64+y)*64+x]
                if not i:
                    output.append(0)
                    continue
                red, green, blue = source[i]
                # Preserve dark outlines.
                if max(red,green,blue) < 90:
                    slot = 8
                # White cap and green band become brown hair, retaining shading.
                elif y < top+24 and (
                    (min(red,green,blue)>145 and max(red,green,blue)-min(red,green,blue)<55)
                    or (green>red*1.15 and green>blue*1.1)):
                    slot = 2 if max(red,green,blue)>180 else 1
                # Skin below the head becomes long blue sleeves.
                elif red>green and green>blue and red>145 and y>=top+25:
                    slot = 15 if red>225 else 6 if red>190 else 11
                # Red bag and green outfit are unified with the blue shirt.
                elif (red>green*1.35 and red>blue*1.35) or (green>red*1.1 and green>blue*1.1):
                    slot = 15 if max(red,green,blue)>210 else 6 if max(red,green,blue)>130 else 10
                else:
                    slot = min(range(1,16), key=lambda j:
                        sum((a-b)**2 for a,b in zip(source[i],colors[j])))
                output.append(slot)
    sprite.putdata(output)
    sprite.putpalette([v for rgb in colors for v in rgb] + [0]*720)
    sprite.save(path, transparency=0, bits=4)
    assert sum(i != 0 for i in Image.open(path).getdata()) == sum(i != 0 for i in pixels)
    print("Riku battle back: brown hair and blue covered outfit across four frames")

if __name__ == "__main__":
    main()
    fix_riku()
