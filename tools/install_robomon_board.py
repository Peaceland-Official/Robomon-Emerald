#!/usr/bin/env python3
"""Adapt the existing graphics/Roboboard.png for lab and starter selection.

Reuses supplied board artwork and the existing selection hand. No new character
artwork is generated. The overworld board uses the already assigned NPC_3
palette so replacing the item-ball image does not change other NPC palettes.
"""
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
source = Image.open(ROOT / "graphics/Roboboard.png").convert("RGBA")
original_path = ROOT / "graphics/starter_choose/pokeball_selection.png"
original = Image.open(original_path).convert("RGBA")
if original.size != (32, 128):
    raise ValueError("Starter selection must be four 32x32 frames")

def board_frame():
    """Flat grey board with the original six red/blue squares, no casing."""
    canvas = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    art = source.copy()
    # Black in the reference is background, not part of the board.
    pixels = art.load()
    for y in range(art.height):
        for x in range(art.width):
            r, g, b, a = pixels[x, y]
            if r < 12 and g < 12 and b < 12:
                pixels[x, y] = (0, 0, 0, 0)
    bounds = art.getbbox()
    if bounds is None:
        raise ValueError("Roboboard reference has no visible pixels")
    art = art.crop(bounds)
    art.thumbnail((28, 20), Image.Resampling.NEAREST)
    canvas.alpha_composite(art, ((32 - art.width) // 2, (32 - art.height) // 2))
    return canvas

frames = (board_frame(), board_frame(),
          board_frame(),
          original.crop((0, 96, 32, 128)))
sheet = Image.new("RGBA", (32, 128))
for i, frame in enumerate(frames):
    sheet.alpha_composite(frame, (0, 32 * i))
flat = Image.new("RGB", sheet.size, (255, 255, 255))
flat.paste(sheet.convert("RGB"), mask=sheet.getchannel("A"))
palette = flat.quantize(colors=15, method=Image.Quantize.MEDIANCUT).getpalette()[:45]
mapping = Image.new("P", (1, 1))
mapping.putpalette(palette + [0] * (768 - len(palette)))
mapped = flat.quantize(palette=mapping, dither=Image.Dither.NONE)
out = Image.new("P", sheet.size, 0)
out.putpalette([0, 0, 0] + palette + [0] * (768 - 3 - len(palette)))
out.putdata([0 if a < 128 else i + 1
             for i, a in zip(mapped.getdata(), sheet.getchannel("A").getdata())])
out.save(original_path, transparency=0, optimize=True)

# The lab item-ball sprite uses the NPC_3 palette, which has no blue.
# Keep the board's own exact palette and update the corresponding palette
# entries used by this graphic.
palette_path = ROOT / "graphics/object_events/palettes/npc_3.pal"
lines = palette_path.read_text().splitlines()
assert lines[:3] == ["JASC-PAL", "0100", "16"]
colors = [tuple(map(int, line.split())) for line in lines[3:19]]
colors[8] = (0, 165, 255)
colors[11] = (255, 0, 0)
lines[3:19] = ["{} {} {}".format(*rgb) for rgb in colors]
palette_path.write_text(chr(10).join(lines) + chr(10))
small = Image.new("RGBA", (16, 16))
board = board_frame()
board.thumbnail((14, 12), Image.Resampling.NEAREST)
small.alpha_composite(board, (1, 2))
indexed = Image.new("P", small.size, 0)
indexed.putpalette([v for rgb in colors for v in rgb] + [0] * (768 - 48))
for y in range(16):
    for x in range(16):
        r, g, b, a = small.getpixel((x, y))
        if a < 128:
            continue
        if r > 175 and r > g * 1.5 and r > b * 1.5:
            idx = 11
        elif b > 115 and b > r * 1.3:
            idx = 8
        else:
            idx = min(range(1, 16), key=lambda i: sum((v - colors[i][k]) ** 2 for k, v in enumerate((r, g, b))))
        indexed.putpixel((x, y), idx)
indexed.save(ROOT / "graphics/object_events/pics/misc/item_ball.png", transparency=0, optimize=True)
print("Installed flat red/blue Roboboards")

# Intro-only release sprite: three 16x16 frames for the original release
# animation (closed, opening, open). The board vanishes as before.
intro_sheet = Image.new("RGBA", (16, 48), (0, 0, 0, 0))
base = board_frame()
base.thumbnail((14, 12), Image.Resampling.NEAREST)
for frame in range(3):
    # Keep the flat board visible in the first two animation frames.
    # The third frame is a thinner opening board; the release effect is unchanged.
    art = base.copy()
    if frame == 2:
        art = art.resize((base.width, max(4, base.height // 2)), Image.Resampling.NEAREST)
    intro_sheet.alpha_composite(art, ((16 - art.width) // 2, frame * 16 + (16 - art.height) // 2))
intro_flat = Image.new("RGB", intro_sheet.size, (255, 255, 255))
intro_flat.paste(intro_sheet.convert("RGB"), mask=intro_sheet.getchannel("A"))
intro_pal = intro_flat.quantize(colors=15, method=Image.Quantize.MEDIANCUT).getpalette()[:45]
intro_map = Image.new("P", (1, 1))
intro_map.putpalette(intro_pal + [0] * (768 - len(intro_pal)))
intro_indices = intro_flat.quantize(palette=intro_map, dither=Image.Dither.NONE)
intro_out = Image.new("P", intro_sheet.size, 0)
intro_out.putpalette([0, 0, 0] + intro_pal + [0] * (768 - 3 - len(intro_pal)))
intro_out.putdata([0 if a < 128 else i + 1 for i, a in zip(intro_indices.getdata(), intro_sheet.getchannel("A").getdata())])
intro_out.save(ROOT / "graphics/intro_roboboard.png", transparency=0, optimize=True, bits=4)
print("Installed intro-only Roboboard release frames; Ritty unchanged")
