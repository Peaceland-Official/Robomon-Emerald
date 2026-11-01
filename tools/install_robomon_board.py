#!/usr/bin/env python3
"""Adapt the existing graphics/Roboboard.png for lab and starter selection.

Reuses supplied board artwork and the existing selection hand. No new character
artwork is generated. The overworld board uses the already assigned NPC_3
palette so replacing the item-ball image does not change other NPC palettes.
"""
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
source = Image.open(ROOT / "graphics/Roboboard.png").convert("RGBA")
original_path = ROOT / "graphics/starter_choose/pokeball_selection.png"
original = Image.open(original_path).convert("RGBA")
if original.size != (32, 128):
    raise ValueError("Starter selection must be four 32x32 frames")

def board_frame(highlight=None):
    canvas = Image.new("RGBA", (32, 32))
    draw = ImageDraw.Draw(canvas)
    draw.rounded_rectangle((2, 4, 29, 27), radius=3, fill=(39, 46, 55, 255),
                           outline=(12, 20, 28, 255), width=2)
    art = source.resize((24, 17), Image.Resampling.LANCZOS)
    canvas.alpha_composite(art, (4, 7))
    if highlight is not None:
        draw.rounded_rectangle((2, 4, 29, 27), radius=3, outline=highlight, width=2)
    return canvas

frames = (board_frame(), board_frame((110, 241, 198, 255)),
          board_frame((255, 217, 89, 255)),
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
small = Image.new("RGBA", (16, 16))
d = ImageDraw.Draw(small)
d.rectangle((0, 2, 15, 14), fill=(32, 40, 50, 255), outline=(0, 0, 0, 255))
small.alpha_composite(source.resize((12, 9), Image.Resampling.LANCZOS), (2, 5))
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
