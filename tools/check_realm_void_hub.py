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
assert walk == seen == {(x,y) for y in range(h) for x in range(w)} - e.keys()
# The map, border, and reserved sand slot render fully black outside rings.
plain = [blocks[y*w+x] for x,y in walk]
plain += words(layout['border_filepath'])
sx, sy = positions['RealmVoid_SandReserved']
plain.append(blocks[sy*w+sx])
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
    assert any((x+dx,y+dy) in seen for dx,dy in ((0,1),(0,-1),(1,0),(-1,0)))
for name,bank in zip(list(positions)[:6],range(7,13)):
    x,y = positions[name]
    tile = (blocks[y*w+x] & 1023) - 512
    assert tile >= 0 and all((word>>12) == bank for word in tilebank[tile*8:tile*8+4])
    assert (x,y+1) in walk
colors = [tuple(map(int, read(f'data/tilesets/secondary/realm_void_hub/{i:02}.pal').splitlines()[11].split())) for i in range(7,12)]
rust, green, brown, blue, purple = colors
assert rust[0] > rust[1] > rust[2] and rust[0] > brown[0]
assert green[1] > green[0] and max(green) < 80
assert brown[0] > brown[1] > brown[2]
assert blue[2] > blue[1] > blue[0] >= 165
assert purple[2] > purple[0] > purple[1] and max(purple) < 130
# The five portals use the original ring silhouette. Placement and colour
# may change independently without substituting drawings from the sketch.
native = Image.open(root / 'data/tilesets/secondary/chibi_verse/portal_idle.png')
original_ring = bytes(pixel != 1 for pixel in native.tobytes())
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
    assert bytes(pixel != 3 for pixel in ring.tobytes()) == original_ring, name
assert 'if (gMapHeader.mapLayoutId != LAYOUT_REALM_VOID_HUB)\n        LoadSavedMapView();' in read('src/fieldmap.c')
assert 'FlagSet(FLAG_CORRUPTED_TP_ACCESS)' in read('src/robomon_progression.c')
assert 'migrateVoid = gMapHeader.mapLayoutId == LAYOUT_REALM_VOID_HUB' in read('src/overworld.c')
assert re.search(r'RealmVoid_SandReserved::\s+msgbox RealmVoid_SandReservedText, MSGBOX_SIGN\s+closemessage\s+end', read('data/maps/RealmVoid/scripts.inc'))
print('PASS: six stations, five coloured portal banks, walkable hub, inert sand station, and separate Rift.')
