#!/usr/bin/env python3
"""Check Eternal Desert map reachability, quest flags and North Gate exclusivity."""
from collections import deque
import json
from pathlib import Path
import struct
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
def js(p):return json.loads((ROOT/p).read_text())
def text(p):return (ROOT/p).read_text()
def grid(name):
    layout=next(layout for layout in js('data/layouts/layouts.json')['layouts']
                if layout['name']==name+'_Layout')
    w,h=layout['width'],layout['height']
    buf=(ROOT/layout['blockdata_filepath']).read_bytes()
    vals=struct.unpack('<'+'H'*(w*h),buf)
    assert (w+15)*(h+14)<=8944
    return {(x,y):vals[y*w+x] for y in range(h) for x in range(w)}
def reach(m,start,obstacles):
    seen={start}
    q=deque(seen)
    while q:
        x,y=q.popleft()
        for p in [(x+1,y),(x-1,y),(x,y+1),(x,y-1)]:
            if p in m and p not in seen and p not in obstacles and not m[p]&0xc00:
                seen.add(p)
                q.append(p)
    return seen

gate,desert=grid('EttyNorthGate'),grid('EternalDesert')
guard=(15,10)
assert (15,5) not in reach(gate,(15,18),{guard}), 'Closed gate must not be bypassable'
assert (15,5) in reach(gate,(15,18),{(16,8)}), 'Open gate must permit both ways'
assert all(not gate[p]&0xc00 for p in [(15,10),(15,9),(15,8),(16,8)])
tiles=reach(desert,(40,48),set())
assert len(tiles)>3500 and (40,14) in tiles
attrs=(ROOT/'data/tilesets/secondary/eternal_desert/metatile_attributes.bin').read_bytes()
assert sum(attrs[((desert[p]&0x3ff)-512)*2]==6 for p in tiles)>300
assert 'MAP_ETERNAL_DESERT' not in text('data/maps/RealmVoid/scripts.inc')
assert not any('Sand' in ev['script'] for ev in js('data/maps/RealmVoid/map.json')['bg_events'])
etty=js('data/maps/Etty/map.json')
gate_events = js('data/maps/EttyNorthGate/map.json')
desert_events = js('data/maps/EternalDesert/map.json')
def connection(events, target, offset, direction):
    assert {'map':target, 'offset':offset, 'direction':direction} in events['connections']
connection(etty, 'MAP_ETTY_NORTH_GATE', 11, 'up')
connection(gate_events, 'MAP_ETTY', -11, 'down')
connection(gate_events, 'MAP_ETERNAL_DESERT', -25, 'up')
connection(desert_events, 'MAP_ETTY_NORTH_GATE', 25, 'down')
assert not etty['coord_events'] and not gate_events['coord_events']
assert not gate_events['warp_events'] and not desert_events['warp_events']
assert not any('Portal' in ev['script'] for ev in gate_events['bg_events']+desert_events['bg_events'])
assert [(x,y) for (x,y),t in gate.items() if y==20 and not t&0xc00]==[(15,20)]
assert [(x,y) for (x,y),t in gate.items() if y==0 and not t&0xc00]==[(14,0),(15,0),(16,0)]
assert [(x,y) for (x,y),t in desert.items() if y==51 and not t&0xc00]==[(39,51),(40,51),(41,51)]
assert (15,0) not in reach(gate,(15,20),{guard})
assert (15,0) in reach(gate,(15,20),{(16,8)})
assert all((x,51) in tiles for x in (39,40,41))
# Reusing Etty's exact metatile ids here keeps connected edges intact. Only
# these copied secondary ids can be present on the Etty-facing side.
assert {(t&0x3ff) for (x,y),t in gate.items() if y>=14 and t&0x3ff>=512}=={0x201}
# Keep Etty's exact old VRAM tiles, metatile entries and used map palettes.
# A connection changes the adjacent map without a fade or blanket redraw.
base_tiles=ROOT/'data/tilesets/secondary/petalburg'
combined_tiles=ROOT/'data/tilesets/secondary/eternal_desert'
for name in ('metatiles.bin','metatile_attributes.bin'):
    assert (combined_tiles/name).read_bytes().startswith((base_tiles/name).read_bytes())
native=Image.open(base_tiles/'tiles.png')
assert Image.open(combined_tiles/'tiles.png').crop((0,0,*native.size)).tobytes()==native.tobytes()
for bank in (6,8,9,10):
    assert (combined_tiles/f'{bank:02d}.pal').read_bytes()==(base_tiles/'palettes'/f'{bank:02d}.pal').read_bytes()
layout_data={it['name']:it for it in js('data/layouts/layouts.json')['layouts']}
for name in ('Etty','EttyNorthGate','EternalDesert'):
    assert layout_data[name+'_Layout']['primary_tileset']=='gTileset_General'
    assert layout_data[name+'_Layout']['secondary_tileset']=='gTileset_EternalDesert'
scripts=text('data/maps/EternalDesert/scripts.inc')
assert f'.equ ETERNAL_DESERT_SWIRL, {desert[(40,13)]&0x3ff}' in scripts
assert not any('warp MAP_' in text(p) for p in (
    'data/maps/EttyNorthGate/scripts.inc','data/maps/EternalDesert/scripts.inc'))
assert 'EternalDesertMomEnteredFromEtty' in text('data/maps/Etty_PlayerHouse_1F/scripts.inc')
assert 'dowildbattle' in text('data/maps/EternalDesert/scripts.inc')
print('PASS: reciprocal walks Etty ↔ Gate ↔ Desert; guard cannot be bypassed; no portal; boss accessible; sand encounters present.')
