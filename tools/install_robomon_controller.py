#!/usr/bin/env python3
"""Install approved THE CONTROLLER (#96) battle artwork supplied by the user.

FRONT and BACK are losslessly packed 64x64 indexed reductions of the user's
November 2026 reference photos, not generated character artwork. Original
white JPEG backgrounds were removed and colours snapped to a shared GBA
16-colour palette. FRONT shows the angry face/buttons; BACK is plain blue.
"""
from pathlib import Path
from PIL import Image
import base64
import zlib

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "graphics/pokemon/the_controller"
COLORS = [
    (0, 0, 0), (45, 108, 164), (123, 198, 251), (20, 20, 20),
    (57, 57, 57), (96, 96, 96), (105, 220, 132), (105, 215, 238),
    (237, 115, 101), (223, 208, 53), (255, 255, 255), (242, 28, 38),
    (178, 35, 41), (23, 85, 132), (220, 220, 220), (0, 0, 0),
]
FRONT = "eNrtldkSwiAMRaEGu03L//+tKSROlwRSfVPuOFXpPUmA0DrX1NTU1PTj6lA256rhpgiKq7MFyKatgtUf1VkisMeLqvJFmgJU0/uSqryvqLx8IhIPBdzC4xsfBkMBZAHUO8TDE18PwAiEAOfa7/A+50+X6PH6fGKA+hLs+aSUHhDfAvR9X94HvrUATwJoCgLvNR4gT377zj+Y6PVO2A1TXsjcg/hxHPVOOjTdNu9l4R3kCgTeK22TsgfugBjjNJV5oWWJRxQ1T8WjIN4D5mf8zPd50oz4MBXz7/5fLUvA+uMFFPlyJTutIi/MRJlcHj6v/tWsLU8a7aq8ur3yqblYxe4UTg6t3JlXn2ryyXc678xP4PAl72TXan4BKLYPXiCmuHoA9ynvZJsZz1b78H/rBb8JCVA="
BACK = "eNrtldsKwkAMRDMBX/f/P1dpK/aSbMYEFDTnrcucaZteVqRpmqb5cfQBlxyeTjU4KeUKXqGBI8o0PDMwCf2pvRWEp8eM0EfAfHwI0Zo+vwDUCvAR3x8B3qCoWwXIFyDB7rUDSgWo+aj5+K6/O6ZF06evZJi+cSfOza3L5+lfw954llUNfffx2m/9JUr6sk3uHHU/DvvLF99X+gd4s2OZH+hhQ6Y3ACeW2ECoXr9Asr7YMVpfo/zyf3MHciUFsA=="

def sprite(encoded):
    raw = zlib.decompress(base64.b64decode(encoded))
    if len(raw) != 64 * 64:
        raise ValueError("Controller reference must have 4096 indexed pixels")
    im = Image.new("P", (64, 64))
    im.putpalette([v for rgb in COLORS for v in rgb] + [0] * (768 - 48))
    im.putdata(raw)
    return im

def icon_from_front(front):
    """Remap front art into an existing engine icon palette (slot 0)."""
    original = Image.open(ROOT / "graphics/pokemon/zigzagoon/icon.png")
    assert original.mode == "P" and original.size == (32, 64)
    palette = original.getpalette()
    colors = [tuple(palette[3*i:3*i+3]) for i in range(16)]
    rgba = front.convert("RGBA")
    rgba.putalpha(Image.frombytes("L", (64, 64),
                  bytes(255 if p else 0 for p in front.getdata())))
    cropped = rgba.crop(rgba.getbbox())
    cropped.thumbnail((30, 29), Image.Resampling.NEAREST)
    result = Image.new("P", (32, 64), 0)
    result.putpalette(palette)
    x0, y0 = (32-cropped.width)//2, 30-cropped.height
    for y in range(cropped.height):
        for x in range(cropped.width):
            r, g, b, a = cropped.getpixel((x, y))
            if a < 128:
                continue
            slot = min(range(1, 16), key=lambda i:
                       (r-colors[i][0])**2+(g-colors[i][1])**2+
                       (b-colors[i][2])**2)
            result.putpixel((x0+x, y0+y), slot)
            result.putpixel((x0+x, y0+y+32), slot)
    return result

def main():
    DEST.mkdir(parents=True, exist_ok=True)
    front, back = sprite(FRONT), sprite(BACK)
    for name, im in (("front", front), ("back", back)):
        im.save(DEST / (name + ".png"), transparency=0, optimize=True)
    animated = Image.new("P", (64, 128), 0)
    animated.putpalette(front.getpalette())
    animated.paste(front, (0, 0))
    animated.paste(front, (0, 64))
    animated.save(DEST / "anim_front.png", transparency=0, optimize=True)
    palette = "JASC-PAL\n0100\n16\n" + "".join("%d %d %d\n" % c for c in COLORS)
    for name in ("normal", "shiny"):
        (DEST / (name + ".pal")).write_text(palette)
    icon_from_front(front).save(DEST / "icon.png", transparency=0, optimize=True)
    assert all(i in set(range(16)) for i in front.getdata())
    assert {6, 7, 8, 9, 11}.issubset(set(front.getdata()))
    assert set(back.getdata()).issubset({0, 1, 2, 5, 14})
    print("Installed approved THE CONTROLLER front/back, palettes, icon and animation")

if __name__ == "__main__":
    main()
