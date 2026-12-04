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

def icon_from_front(front, palette_index):
    """Remap front art into the engine palette assigned to the species."""
    path = ROOT / f"graphics/pokemon/icon_palettes/icon_palette_{palette_index}.pal"
    palette = [int(channel) for line in path.read_text().splitlines()[3:]
               for channel in line.split()]
    colors = [tuple(palette[3*i:3*i+3]) for i in range(16)]
    rgba = front.convert("RGBA")
    rgba.putalpha(Image.frombytes("L", (64, 64),
                  bytes(255 if p else 0 for p in front.getdata())))
    cropped = rgba.crop(rgba.getbbox())
    cropped.thumbnail((16, 16), Image.Resampling.NEAREST)
    result = Image.new("P", (32, 64), 0)
    result.putpalette(palette)
    # Fit the narrow area left of the name, including the idle offset and bounce.
    x0, y0 = (32 - cropped.width) // 2 + 4, (32 - cropped.height) // 2 + 1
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
    icon_from_front(front, 2).save(DEST / "icon.png", transparency=0, optimize=True)
    assert all(i in set(range(16)) for i in front.getdata())
    assert {6, 7, 8, 9, 11}.issubset(set(front.getdata()))
    assert set(back.getdata()).issubset({0, 1, 2, 5, 14})
    print("Installed approved THE CONTROLLER front/back, palettes, icon and animation")

if __name__ == "__main__":
    main()

# Civillian: indexed reductions of the supplied front and rear drawings.
def install_civillian():
    dest = ROOT / "graphics/pokemon/civillian"
    dest.mkdir(parents=True, exist_ok=True)
    normal = [(255,0,255),(0,0,0),(235,0,0),(12,174,220)] + [(i*8,i*8,i*8) for i in range(4,16)]
    shiny = [(255,0,255),(0,0,0),(200,255,24),(43,50,18)] + [(i*8,i*8,i*8) for i in range(4,16)]
    encoded = [
        "eJztleEOgyAMhGX3/u88tYAtmqV3mMwl6x814bteodRl+cdDo8RQOUrC1gF4nQJJ/gKtkROY5QcBcLwzYE8nR/L2MsujyP4P8it8U8HxSvPwnwI/iAn+WX6ZbODVgE8JsENgv77yAAjjAxbE7DEBZwTdDKVhNgJPCQz+kRxfB74TaALbPKQmMF57WldAsnsa7/1v1lfFvIEVLG7/60d+C4ttVshPnEFbGhqIb8CRR7KCuvLEE/ktVbwAZPlj/UzUVDLfZW7iidaNApg0MMs/ZQN/lL/tAPjx33nm13XBU7++a564+mceT+ElhcALAqX02an1kJ+kAu8msVSA5e02JL5ugEBPHJwT+LzgDaQUB6E=",
        "eJztldsOxCAIRLX8/z+vNwi07obBbmKT8twzTBXGlN7atLKtKAdJ9O+I6LgUkY+foKN8Blb57wKuM3z5v/GeAXo8nxYHuBjQLcvWgSHQ1jccACY+qBeQPV1AGSExA2l0G4aHBE7+qV4eIDAIYoGah1AC09Haqh9wTg/z2n+1XhT9BnLLasWzpJtvn5r+wB1wLzNAfgMyrGfeKcALcOaBBZjwCfj90Sq6QNwqzIvMTTwwulaAFg2s8rsc4EP52y4Aj3/hkadrwkNP35wHVv/K0y58SMHwAYGcJTtjM6STNMBLEvc3OMDz6xk+Pz6AAL1wcUrg9wcfySAHqA=="
    ]
    frames = []
    for name, payload in zip(("front","back"), encoded):
        im = sprite(payload)
        # Clean stray cyan pixels inside the red head, preserving black facial features.
        occupied = [(x,y) for y in range(64) for x in range(64) if im.getpixel((x,y))]
        top = min(y for x,y in occupied)
        for y in range(top, min(top+19,64)):
            for x in range(64):
                if im.getpixel((x,y)) == 3:
                    im.putpixel((x,y), 2)
        # Arms are cyan, not red. Remove red flecks below the head
        # without changing the black outline or transparent background.
        for y in range(min(top+19,64),64):
            for x in range(64):
                if im.getpixel((x,y)) == 2:
                    im.putpixel((x,y), 3)
        im.putpalette([v for rgb in normal for v in rgb]+[0]*720)
        im.save(dest/(name+".png"), transparency=0, bits=4)
        frames.append(im)
    anim = Image.new("P",(64,128))
    anim.putpalette(frames[0].getpalette())
    anim.paste(frames[0],(0,0))
    anim.paste(frames[0],(0,64))
    anim.save(dest/"anim_front.png", transparency=0, bits=4)
    for name, colors in (("normal",normal),("shiny",shiny)):
        (dest/(name+".pal")).write_text("JASC-PAL\n0100\n16\n"+"".join("%d %d %d\n"%c for c in colors))
    assert normal[2:4] != shiny[2:4]
    assert (dest/"normal.pal").read_bytes() != (dest/"shiny.pal").read_bytes()
    for name in ("front", "back", "anim_front"):
        with Image.open(dest/(name+".png")) as check:
            assert check.getpalette()[6:12] == [235,0,0,12,174,220]
    # Civilian’s native-size party icon is checked in alongside these assets.

if __name__ == "__main__":
    install_civillian()


def install_factory_lady():
    """Hand-pixelled pink hijab and full-length abaya, using NPC_1 palette."""
    path = ROOT / "graphics/object_events/pics/people/factory_lady.png"
    palette = [int(v) for v in (ROOT / "graphics/object_events/palettes/npc_1.pal").read_text().splitlines()[3:] for v in v.split()]
    sheet = Image.new("P", (64, 32), 0)
    sheet.putpalette(palette + [0] * (768-len(palette)))
    from PIL import ImageDraw
    for index in range((sheet.width//16)*(sheet.height//32)):
        frame = Image.new("P", (16,32), 0)
        d = ImageDraw.Draw(frame)
        # Full-length garment, with covered shoulders and arms.
        d.polygon([(5,12),(10,12),(13,17),(14,29),(12,30),(3,30),(1,29),(2,17)], fill=6, outline=7)
        d.polygon([(5,15),(10,15),(11,28),(4,28)], fill=5)
        d.line([(3,18),(3,26)], fill=7)
        d.line([(12,18),(12,26)], fill=7)
        d.rectangle((4,30,6,30), fill=15)
        d.rectangle((9,30,11,30), fill=15)
        # Scarf encloses the entire head, neck and upper chest.
        d.polygon([(5,3),(10,3),(12,5),(13,11),(12,15),(8,18),(3,15),(2,11),(3,5)], fill=5, outline=7)
        if index != 1:
            x = 4 if index == 2 else 5
            d.rounded_rectangle((x,6,x+5,12), radius=2, fill=1)
            d.point((x+1,9), fill=15)
            if index != 2:
                d.point((x+4,9), fill=15)
            d.line((x+2,11,x+3,11), fill=3)
        d.line([(4,14),(8,16),(11,14)], fill=6)
        # Shorter, wider silhouette with a friendly expression.
        if index != 1:
            d.point((x+1,10), fill=2)
            d.point((x+4,10), fill=2)
            d.line([(x+1,11),(x+2,12),(x+3,12),(x+4,11)], fill=4)
        cropped = frame.crop((0,3,16,31)).resize((16,24), Image.Resampling.NEAREST)
        frame = Image.new("P", (16,32), 0)
        frame.putpalette(sheet.getpalette())
        frame.paste(cropped,(0,7))
        sheet.paste(frame, ((index%(sheet.width//16))*16,(index//(sheet.width//16))*32))
    sheet.save(path, bits=4, transparency=0)
    print("Installed pink hijab and abaya Factory lady sprite")

if __name__ == "__main__":
    install_factory_lady()
