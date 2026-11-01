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

# Lab's three object-event item balls are 16x16 and use NPC_3's fixed palette.
pal_lines = (ROOT / "graphics/object_events/palettes/npc_3.pal").read_text().splitlines()
assert pal_lines[:3] == ["JASC-PAL", "0100", "16"]
colors = [tuple(map(int, line.split())) for line in pal_lines[3:19]]
small = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
board = board_frame().crop((2, 6, 30, 26))
board.thumbnail((14, 10), Image.Resampling.NEAREST)
small.alpha_composite(board, ((16 - board.width) // 2, (16 - board.height) // 2))
indexed = Image.new("P", small.size, 0)
indexed.putpalette([v for rgb in colors for v in rgb] + [0] * (768 - 48))
px = small.load()
for y in range(16):
    for x in range(16):
        r, g, b, a = px[x, y]
        if a < 128:
            continue
        idx = min(range(1, 16), key=lambda i:
                  (r-colors[i][0])**2 + (g-colors[i][1])**2 + (b-colors[i][2])**2)
        indexed.putpixel((x, y), idx)
indexed.save(ROOT / "graphics/object_events/pics/misc/item_ball.png",
             transparency=0, optimize=True)
print("Converted supplied Roboboard artwork for lab objects and selection screen")
