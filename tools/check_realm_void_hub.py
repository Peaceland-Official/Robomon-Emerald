#!/usr/bin/env python3
"""Check placement, colour banks, collision, and portal exits in the new hub."""
from collections import deque
import json
from pathlib import Path
import re
import struct
from PIL import Image
from robomon_portal_art import draw_portal

root = Path(__file__).resolve().parents[1]
def read(path):
    return (root / path).read_text()
def words(path):
    return [v for v, in struct.iter_unpack('<H', (root / path).read_bytes())]

void = json.loads(read('data/maps/RealmVoid/map.json'))
rift = json.loads(read('data/maps/TimeRift/map.json'))
assert void['layout'] == 'LAYOUT_REALM_VOID_SCREEN' and rift['layout'] == 'LAYOUT_REALM_VOID'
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
positions = dict(RustyRealm_Enter=(2,2), Underworld_Enter=(2,6), FoodRealm_Enter=(6,3),
                 RealmVoid_EnterChibi=(10,3), CorruptedRealm_Enter=(12,6),
                 FalsePrincess_EnterRift=(9,7), RealmVoid_Return=(7,8))
assert e == {p:k for k,p in positions.items()}
assert (w,h) == (15,10)
prev_layout = next(k for k in layouts if k['id'] == 'LAYOUT_REALM_VOID_HUB')
assert (prev_layout['width'],prev_layout['height']) == (45,27)
assert prev_layout['blockdata_filepath'] != layout['blockdata_filepath']
walk = {(x,y) for y in range(h) for x in range(w) if blocks[y*w+x] >> 10 == 12}
spawn = (7,6)
seen = {spawn}
dist = {spawn: 0}
q = deque([spawn])
while q:
    x,y = q.popleft()
    for p in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
        if p in walk and p not in seen:
            seen.add(p)
            dist[p] = dist[x,y] + 1
            q.append(p)
assert walk == seen == {(x,y) for y in range(1,h-1) for x in range(1,w-1)} - e.keys()
# Main portals are separated by at least four tiles, even on one screen.
main = list(positions.values())[:5]
assert all(abs(x-u)+abs(y-v)>=4 for i,(x,y) in enumerate(main) for u,v in main[i+1:])
assert "IsSingleScreenVoid" in read("src/field_camera.c")
# The map and border render fully black outside rings.
plain = [blocks[y*w+x] for x,y in walk]
plain += words(layout['border_filepath'])
for tile in set(plain):
    offset = ((tile & 1023) - 512)*8
    for word in tilebank[offset:offset+4]:
        bank = word >> 12
        n = (word & 1023) - 512
        xx, yy = n % 16 * 8, n // 16 * 8
        palette = read(f'data/tilesets/secondary/realm_void_hub/{bank:02}.pal').splitlines()[3:]
        assert all(palette[index] == '0 0 0' for _, index in atlas.crop((xx, yy, xx+8, yy+8)).getcolors())
for x,y in e:
    assert (x,y) not in walk
    approach = [(x+dx,y+dy) for dx,dy in ((0,1),(0,-1),(1,0),(-1,0)) if (x+dx,y+dy) in seen]
    assert approach and min(dist[p] for p in approach) <= 8
for name,bank in zip(list(positions)[:5],range(7,12)):
    x,y = positions[name]
    tile = (blocks[y*w+x] & 1023) - 512
    assert tile >= 0 and all((word>>12) == bank for word in tilebank[tile*8:tile*8+4])
    assert (x,y+1) in walk
colors = [tuple(map(int, read(f'data/tilesets/secondary/realm_void_hub/{i:02}.pal').splitlines()[11].split())) for i in range(7,12)]
rust, green, brown, blue, purple = colors
assert rust[0] > rust[1] > rust[2] and rust[0] > brown[0]
assert green[1] > green[0] and max(green) < 80
assert brown[0] > brown[1] > brown[2]
assert blue[2] > blue[1] >= 200 > blue[0]
assert purple[2] > purple[0] > purple[1] and max(purple) < 150
# Every realm uses the same upright shape and four distinct marks.
portal = draw_portal(Image.new('P',(16,16),3),8,9)
for name in list(positions)[:5]:
    x, y = positions[name]
    tile = (blocks[y*w+x] & 1023)
    if name in ('RustyRealm_Enter', 'CorruptedRealm_Enter'):
        key = 'RUSTY' if name.startswith('Rusty') else 'CORRUPTED'
        tile = int(re.search(rf'VOID_METATILE_{key}_ACTIVE (\d+)', read('include/constants/realm_void.h'))[1])
    ring = Image.new('P', (16, 16))
    for i, word in enumerate(tilebank[(tile-512)*8:(tile-512)*8+4]):
        k = (word & 1023) - 512
        xx, yy = k % 16 * 8, k // 16 * 8
        ring.paste(atlas.crop((xx, yy, xx+8, yy+8)), (i%2*8, i//2*8))
    assert ring.tobytes() == portal.tobytes(), name
assert 'gMapHeader.mapLayoutId != LAYOUT_REALM_VOID_SCREEN' in read('src/fieldmap.c')
assert 'FlagSet(FLAG_CORRUPTED_TP_ACCESS)' in read('src/robomon_progression.c')
assert 'migrateVoid = gMapHeader.mapLayoutId == LAYOUT_REALM_VOID_SCREEN' in read('src/overworld.c')
assert 'RealmVoid_SandReserved' not in read('data/maps/RealmVoid/scripts.inc')
assert all('Desert' not in script and 'Sand' not in script for script in e.values())
print('PASS: fixed-screen 15x10 Void, exact portal graphics and colours, all approaches within 8 steps, no desert link.')
