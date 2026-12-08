#!/usr/bin/env python3
"""Produce the indexed GBA textures for ROBOMON's realm arrival banners."""
from pathlib import Path
from random import Random
from PIL import Image, ImageDraw

target = Path('graphics/map_popup')
themes = {
    # body, lighter patterns, darker patterns, lip, rim, dark face flag
    'rusty': ('a95721','c2763a','99491f','ed9a51','653014',True),
    'underworld': ('183822','285338','102918','64966d','0b2011',True),
    'food': ('95623d','ad7b50','815032','dca574','4f2e1d',True),
    'chibi': ('cde8f7','e4f6ff','b8ddec','f2fbff','678ba3',False),
    'corrupted': ('422466','512d79','331b51','986ec4','231634',True),
    'desert': ('e9bb55','f3d480','daa33e','ffe7a0','86703a',False),
    'void': ('262534','343247','1b1928','797292','11101d',True),
    'rift': ('4d5688','606d9e','404971','a5b6ed','282e56',True),
    'skylands': ('84b7cb','9dc8db','75a5c0','d4f0f6','456c84',False),
}
for ind, (name, (base, high, low, light, rim, dark)) in enumerate(themes.items()):
    rng = Random(435 + ind)
    colors = ['000000','fff5e3' if dark else '202139','fffdf3' if dark else '251e30','221831' if dark else light,
              '292030', 'ffffff', light, high, base, low, rim, rim, rim, rim, rim, rim]
    palette = [v for rgb in colors for v in bytes.fromhex(rgb)] + [0] * 720
    body = Image.new('P', (80, 24), 8)
    edges = Image.open(target / 'wood_outline.png').copy()
    for y in range(24):
        for x in range(80):
            # Texture on the appropriate material, kept quiet behind the lettering.
            if name == 'rusty':
                ink = 9 if (y in (7, 17) or (x+13*(y//8))%24 == 0) else rng.choice([8]*18 + [7,9])
            elif name == 'corrupted':
                ink = 9 if (x + y*3) % 39 in (1,2) else rng.choice([8]*18 + [7,9])
            elif name in ('chibi','rift','skylands'):
                ink = 7 if (x + y*2) % 28 == 0 else rng.choice([8]*24 + [7,9])
            elif name == 'food':
                ink = 9 if (x//8 + y//8)%2 == 0 and y % 4 == 0 else rng.choice([8]*20 + [7,9])
            else:
                ink = rng.choice([8]*16 + [7,9])
                if name == 'desert' and (y + ((x//8)%3)) % 10 == 0 and x % 9 < 6:
                    ink = 7
            body.putpixel((x,y), ink)
    remap = {0:0, 8:10, 10:6, 11:7, 12:8, 13:9, 14:10}
    edges = Image.frombytes('P', edges.size, bytes(remap[x] for x in edges.tobytes()))
    for image, suffix in ((body,''),(edges,'_outline')):
        image.putpalette(palette)
        image.save(target / f'realm_{name}{suffix}.png')
