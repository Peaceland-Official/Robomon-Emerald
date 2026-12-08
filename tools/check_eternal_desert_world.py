#!/usr/bin/env python3
"""Check Eternal Desert map reachability, quest flags and North Gate exclusivity."""
from collections import deque
import json
from pathlib import Path
import struct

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
assert any((ev['x'],ev['y'],ev['script'])==(26,1,'Etty_ToNorthGate') for ev in etty['coord_events'])
assert 'EternalDesertMomEnteredFromEtty' in text('data/maps/Etty_PlayerHouse_1F/scripts.inc')
assert 'dowildbattle' in text('data/maps/EternalDesert/scripts.inc')
print('PASS: only North Gate entrance, guard cannot be bypassed, open gate and boss accessible, sand encounters present.')
