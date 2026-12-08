#!/usr/bin/env python3
"""Check placement, colour banks, collision, and portal exits in the new hub."""
from collections import deque
import json
from pathlib import Path
import re
import struct
from PIL import Image

root = Path(__file__).resolve().parents[1]
def read(path):
    return (root / path).read_text()
def words(path):
    return [v for v, in struct.iter_unpack('<H', (root / path).read_bytes())]

void = json.loads(read('data/maps/RealmVoid/map.json'))
rift = json.loads(read('data/maps/TimeRift/map.json'))
assert void['layout'] == 'LAYOUT_REALM_VOID_HUB' and rift['layout'] == 'LAYOUT_REALM_VOID'
layouts = json.loads(read('data/layouts/layouts.json'))['layouts']
layout = next(k for k in layouts if k['id'] == void['layout'])
w, h = layout['width'], layout['height']
blocks = words(layout['blockdata_filepath'])
assert len(blocks) == w * h and (w + 15) * (h + 14) <= 8944
tilebank = words('data/tilesets/secondary/realm_void_hub/metatiles.bin')
assert len(tilebank) % 8 == 0
# Palette index 0 is transparent on the GBA and would expose the shared
# building tileset's backdrop. The base layer and border must be opaque.
atlas = Image.open(root / 'data/tilesets/secondary/realm_void_hub/tiles.png')
for i in range(0, len(tilebank), 8):
    for v in tilebank[i : i + 4]:
        n = (v & 1023) - 512
        x, y = n % 16 * 8, n // 16 * 8
        assert all(color != 0 for count, color in atlas.crop((x, y, x + 8, y + 8)).getcolors())

e = {(x['x'], x['y']): x['script'] for x in void['bg_events']}
positions = dict(RustyRealm_Enter=(6,6), Underworld_Enter=(6,20), FoodRealm_Enter=(17,12),
                 RealmVoid_EnterChibi=(27,12), CorruptedRealm_Enter=(37,20),
                 RealmVoid_SandReserved=(38,6), FalsePrincess_EnterRift=(24,22), RealmVoid_Return=(21,25))
assert e == {p:k for k,p in positions.items()}
walk = {(x,y) for y in range(h) for x in range(w) if blocks[y*w+x] >> 10 == 12}
spawn = (21,24)
seen = {spawn}
q = deque([spawn])
while q:
    x,y = q.popleft()
    for p in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
        if p in walk and p not in seen:
            seen.add(p)
            q.append(p)
assert walk == seen
for x,y in e:
    assert (x,y) not in walk
    assert any((x+dx,y+dy) in seen for dx,dy in ((0,1),(0,-1),(1,0),(-1,0)))
for name,bank in zip(list(positions)[:6],range(7,13)):
    x,y = positions[name]
    tile = (blocks[y*w+x] & 1023) - 512
    assert tile >= 0 and all((word>>12) == bank for word in tilebank[tile*8:tile*8+4])
    assert (x,y+1) in walk
colors = [tuple(map(int, read(f'data/tilesets/secondary/realm_void_hub/{i:02}.pal').splitlines()[12].split())) for i in range(7,12)]
rust, green, brown, blue, purple = colors
assert rust[0] > rust[1] > rust[2] and rust[0] > brown[0]
assert green[1] > green[0] and max(green) < 80
assert brown[0] > brown[1] > brown[2]
assert blue[2] > blue[1] > blue[0] >= 165
assert purple[2] > purple[0] > purple[1] and max(purple) < 130
assert 'FlagSet(FLAG_CORRUPTED_TP_ACCESS)' in read('src/robomon_progression.c')
assert 'migrateVoid = gMapHeader.mapLayoutId == LAYOUT_REALM_VOID_HUB' in read('src/overworld.c')
assert re.search(r'RealmVoid_SandReserved::\s+msgbox RealmVoid_SandReservedText, MSGBOX_SIGN\s+closemessage\s+end', read('data/maps/RealmVoid/scripts.inc'))
print('PASS: six stations, five coloured portal banks, walkable hub, inert sand station, and separate Rift.')
