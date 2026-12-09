#!/usr/bin/env python3
"""Check native Force stadium layout/collision and its exact catch gates."""
from collections import deque
import json
from pathlib import Path
import re
import struct

ROOT=Path(__file__).resolve().parents[1]
STAGES=('Light','Darkness','Nature','Technology','Chaos','Peace','Creation','Destruction','Life','Death')
ENTRY=(8,11)
NODE=(8,3)
EXIT=(8,12)

def source(rel):return (ROOT/rel).read_text()
def model(rel):return json.loads(source(rel))
def W(rel):return tuple(x[0] for x in struct.iter_unpack('<H',(ROOT/rel).read_bytes()))
def walkable(tiles,w,h):
    seen={ENTRY}
    wake=deque(seen)
    while wake:
        x,y=wake.popleft()
        for a,b in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
            if 0<=a<w and 0<=b<h and not tiles[b*w+a]&0xc00 and (a,b) not in seen:
                seen.add((a,b))
                wake.append((a,b))
    return seen

layouts={ent['id']:ent for ent in model('data/layouts/layouts.json')['layouts']}
hub=source('data/maps/RealmOfForces/scripts.inc')
groups=model('data/maps/map_groups.json')['gMapGroup_IndoorLittleroot']
flags=source('include/constants/flags.h')
used=[]
for i,name in enumerate(STAGES):
    upper=name.upper()
    mid='Force'+name+'Stadium'
    directory=f'data/maps/{mid}/'
    script=source(directory+'scripts.inc')
    events=model(directory+'map.json')
    layout=layouts[events['layout']]
    w,h=layout['width'],layout['height']
    mapdata=W(layout['blockdata_filepath'])
    border=W(layout['border_filepath'])
    assert len(mapdata)==w*h and len(border)==4 and border[0]&0xc00
    cells=walkable(mapdata,w,h)
    assert (NODE[0],NODE[1]+1) in cells and ENTRY in cells
    for x,y in (NODE,EXIT):
        assert mapdata[y*w+x]&0xc00 and (x,y) not in cells
    assert all(x not in (0,w-1) and y not in (0,h-1) for x,y in cells)
    assert events['music']=='MUS_NONE' and not events['connections']
    assert events['bg_events'][0]['script']==f'Force{name}_Encounter'
    assert events['bg_events'][1]['script']=='ForceStadium_ReturnToHub'
    assert groups.count(mid)==1
    ids=re.findall(rf'(?m)^#define FLAG_FORCE_STADIUM_CAUGHT_{upper}\s+0x([0-9A-F]+)',flags)
    assert len(ids)==1
    used+=ids
    assert f'goto_if_unset FLAG_FORCE_STADIUM_CAUGHT_{upper}, Forces_Enter{name}' in hub
    assert f'setwildbattle SPECIES_FORCE_{upper}, 100, ITEM_NONE' in script
    assert f'goto_if_eq VAR_RESULT, B_OUTCOME_CAUGHT, Force{name}_Caught' in script
    assert f'Force{name}_Caught:\n    setflag FLAG_FORCE_STADIUM_CAUGHT_{upper}' in script
    assert 'B_OUTCOME_LOST, ForceStadium_PlayerLost' in script and 'B_OUTCOME_DREW, ForceStadium_PlayerLost' in script
    if i+1<len(STAGES):
        assert f'warp MAP_FORCE_{STAGES[i+1].upper()}_STADIUM, 8, 11' in script
    else:
        assert 'goto ForceFinale_Offer' in script and 'warp MAP_FORCE_' not in script
        assert 'stop teams bent on taking over' in script
        assert f'goto_if_set FLAG_FORCE_STADIUM_CAUGHT_{upper}, ForceStadium_Release' in script
    assert f'call_if_set FLAG_FORCE_STADIUM_CAUGHT_{upper}, Force{name}_DrawCaptured' in script
    art=f'data/tilesets/secondary/force_{name.lower()}/'
    attr=W(art+'metatile_attributes.bin')
    metas=W(art+'metatiles.bin')
    assert len(metas)==8*len(attr)
    assert len(attr)<=56, (name, 'expected reusable terrain metatiles',len(attr))
    assert len(cells)>100, (name, 'arena no longer broadly walkable')
    assert max((cell&0x3ff)-512 for cell in mapdata)<len(attr)
    assert all((v&0x3ff)>=512 and (v>>12)==6 for i,v in enumerate(metas) if i%8<4)
    assert all((v&0x3ff)>=512 and (v>>12) in (6,7) for i,v in enumerate(metas) if i%8>=4)
    captured = {(int(x),int(y)):(int(tile),collision)
                for x,y,tile,collision in re.findall(r'setmetatile (\d+), (\d+), (\d+), (TRUE|FALSE)',script)}
    assert NODE in captured
    assert len(captured)>1
    assert all(512<=tile<512+len(attr) for tile,_ in captured.values())
    has_portal=False
    for n,cell in enumerate(mapdata):
        at=n%w,n//w
        tile=cell&0x3ff
        foreground=metas[(tile-512)*8+4:(tile-511)*8]
        if any(t&0x3ff !=512 for t in foreground):
            assert at in captured, (name, 'old encounter art remains', at)
        if at in captured:
            repl,_=captured[at]
            foreground=metas[(repl-512)*8+4:(repl-511)*8]
            assert all(t>>12==6 for t in foreground)
            has_portal|=any(t&0x3ff!=512 for t in foreground)
    assert has_portal==(name!='Death')
    encounter=mapdata[NODE[1]*w+NODE[0]]&0x3ff
    assert any(tile&0x3ff != 512 for tile in metas[(encounter-512)*8+4:(encounter-511)*8])
    assert len({v&0x3ff for v in metas if v>>12==7})>10
assert len(used)==len(set(used))
assert 'goto_if_unset FLAG_FORCE_STADIUM_CAUGHT_LIGHT, ForceStadium_PrizeReturn' in hub
for ticket in ('FORCE_ORB','GALACTIC_ORB'):
    assert hub.count(f'additem ITEM_{ticket}, 1')==1
    assert hub.count(f'setflag FLAG_FORCE_STADIUM_GOT_{ticket}')==1
assert 'special HealPlayerParty\n    warp MAP_ETTY_PLAYER_HOUSE_2F, 4, 2' in hub
finale=source('data/maps/ForceFinale/scripts.inc')
assert 'warp MAP_FORCE_FINALE, 7, 4' in finale and 'ForceFinale_Ceremony' in finale
lee=source('data/maps/LeeThrone/scripts.inc')
assert 'goto ForceFinale_Enter' in lee
assert 'goto_if_unset FLAG_LEE_DEFEATED, ForceFinale_LeaveForEtty' in finale
assert finale.count('setflag FLAG_FORCE_TIME_RIFT_OPEN') == 1 and 'setflag FLAG_FORCE_TIME_RIFT_OPEN' not in lee
assert finale.index('msgbox LeeThrone_ForceRiftText') < finale.index('setflag FLAG_FORCE_TIME_RIFT_OPEN')
print('PASS: ten distinct pixel-art layouts, routes to challenge and exit, exact catch sequence, one-time prize retry and Etty whiteout.')
