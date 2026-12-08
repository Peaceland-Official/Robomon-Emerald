#!/usr/bin/env python3
"""Source/bitmap regressions for Corrupted Realm; not an emulator test."""
from collections import deque
from pathlib import Path
import json, re, struct
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
def contents(path):
    return (ROOT / path).read_text()
def meta(path):
    return json.loads(contents(path))
def words(path):
    return [v for (v,) in struct.iter_unpack("<H", (ROOT / path).read_bytes())]

m = meta("data/maps/CorruptedRealm/map.json")
layout = next(row for row in meta("data/layouts/layouts.json")["layouts"] if row["id"] == m["layout"])
assert any("CorruptedRealm" in group for key,group in meta("data/maps/map_groups.json").items() if key.startswith("gMapGroup_"))
w,h = layout["width"],layout["height"]
blocks = words(layout["blockdata_filepath"])
at = words("data/tilesets/secondary/corrupted_realm/metatile_attributes.bin")
t = words("data/tilesets/secondary/corrupted_realm/metatiles.bin")
assert len(blocks) == w*h and len(t) == 8*len(at)
assert all(512 <= (block & 1023) < 512 + len(at) for block in blocks)
block = lambda pos: blocks[pos[1]*w+pos[0]]
attr = lambda pos: at[(block(pos)&1023)-512]
arrival = (10,12)
assert block(arrival)>>10 == 12 and attr(arrival) == 0
assert block((10,13))>>10 == 12 and attr((10,13)) == 0
assert all(o["script"] != "CorruptedRealm_Inspect" for o in m["object_events"])
assert any((e["x"],e["y"],e["script"])==(10,11,"CorruptedRealm_Inspect") for e in m["bg_events"])
assert any((e["x"],e["y"],e["script"])==(10,13,"CorruptedRealm_Exit") for e in m["coord_events"])
queue=deque([arrival])
reach={arrival}
while queue:
    x,y=queue.popleft()
    for pos in [(x+1,y),(x-1,y),(x,y+1),(x,y-1)]:
        if 0 <= pos[0] < w and 0 <= pos[1] < h and pos not in reach and block(pos)>>10 == 12:
            reach.add(pos);queue.append(pos)
assert (10,13) in reach and sum(attr(pos)==2 for pos in reach)>100
void_constants = contents("include/constants/realm_void.h")
def void_pos(const):
    return tuple(int(re.search(rf"#define VOID_CORRUPTED_{x} (\d+)", void_constants).group(1)) for x in const)
assert any((e["x"],e["y"],e["script"])==(*void_pos(("X", "Y")), "CorruptedRealm_Enter")
           for e in meta("data/maps/RealmVoid/map.json")["bg_events"])
hub=contents("data/maps/RealmVoid/scripts.inc")
assert "call RealmVoid_CheckCorrupted" in hub
assert re.search(
    r"RealmVoid_CheckCorrupted:\n"
    r"\s*goto_if_set FLAG_RUSTY_MACHINE_CAUGHT, RealmVoid_DrawCorrupted\n"
    r"\s*goto_if_set FLAG_CORRUPTED_TP_ACCESS, RealmVoid_DrawCorrupted\n"
    r"\s*return",
    hub,
)
s=contents("data/scripts/corrupted_realm.inc")
assert re.search(
    r"CorruptedRealm_Enter::\n"
    r"\s*goto_if_set FLAG_RUSTY_MACHINE_CAUGHT, CorruptedRealm_WarpFromVoid\n"
    r"\s*goto_if_unset FLAG_CORRUPTED_TP_ACCESS, RealmVoid_Locked\n"
    r"CorruptedRealm_WarpFromVoid:",
    s,
)
tp=contents("src/robomon_progression.c")
assert re.search(r"case TP_CORRUPTED_REALM:[^:]*FlagSet\(FLAG_CORRUPTED_TP_ACCESS\);",tp)
assert not re.search(r"FlagSet\(FLAG_(RUSTY_MACHINE_CAUGHT|CORRUPTED_BOSS_CAUGHT)\);",tp)
assert "warp MAP_CORRUPTED_REALM, 10, 12" in s and "warp MAP_REALM_VOID, VOID_CORRUPTED_X, VOID_CORRUPTED_RETURN_Y" in s
names=("WALKER","CRAWLER","HUNTER","PINCER","FLYER","AIR_BITER")
assert tuple(re.findall(r"goto_if_unset FLAG_CORRUPTED_DEX_CAUGHT_(\w+), CorruptedRealm_NotReady",s))==names
assert "setwildbattle SPECIES_CORRUPTED_ONE, 90" in s and "Don’t kill them! Catch them!" in s
assert "goto_if_eq VAR_RESULT, B_OUTCOME_CAUGHT, CorruptedRealm_BossCaptured" in s
assert re.search(r"B_OUTCOME_WON[^\n]*\n[^\n]*CorruptedRealm_RetryText[^\n]*\n\s*goto CorruptedRealm_Battle", s)
ws=contents("src/wild_encounter.c")
grass=ws.split("if (gMapHeader.mapLayoutId == LAYOUT_CORRUPTED_REALM)",1)[1].split("if (gMapHeader.mapLayoutId",1)[0]
assert all(f"SPECIES_{name}" in grass for name in names)
evos = contents("src/data/pokemon/evolution.h")
for base, evolved in (("WALKER", "CRAWLER"), ("HUNTER", "PINCER"), ("FLYER", "AIR_BITER")):
    assert f"[SPECIES_{base}] = {{{{EVO_LEVEL, 30, SPECIES_{evolved}}}}}" in evos
assert '"ALLCORRUPTEDMON"' in tp
gift = tp.split("static void GiveCorruptedRoster(void)\n{", 1)[1].split("static bool8 TpNeedsStoryMon", 1)[0]
assert tuple(re.findall(r"\{SPECIES_(\w+), \d+\}", gift)) == (*names, "CORRUPTED_SKELETON", "CORRUPTED_ONE")
assert "GiveMonToPlayer" in gift and "needed > freeSlots" in gift and "FlagSet(" not in gift
assert set(re.findall(r"case (LAYOUT_\w+):", gift)) == {
    "LAYOUT_UNDERWORLD", "LAYOUT_UNDERWORLD_PRISON", "LAYOUT_UNDERWORLD_CASTLE"
}
assert gift.index("sCheatCorruptedWrongRealm") < gift.index("GiveMonToPlayer")
assert "CORRUPTED_WILD_COUNT = 6" in gift and "i < CORRUPTED_WILD_COUNT" in gift
assert "GetSetPokedexFlag(SpeciesToNationalPokedexNum(roster[i].species), FLAG_SET_CAUGHT)" in gift
assert "Register all six wild Corrupted" in s
assert "MetatileBehavior_IsTallGrass" in grass and "SPECIES_CORRUPTED_ONE" not in grass
assert "SPECIES_CORRUPTED_ONE, 90" in ws.split("MAP_TIME_RIFT",1)[1].split("LAYOUT_CHIBI_VERSE",1)[0]
assert "species == SPECIES_CORRUPTED_ONE" in contents("src/script_pokemon_util.c")
for name in (*names,"CORRUPTED_ONE","CORRUPTED_SKELETON"):
    root=ROOT / "graphics/pokemon" / ("corrupted_"+name.lower())
    for file,size in (("front.png",(64,128)),("back.png",(64,64)),("icon.png",(32,64))):
        im=Image.open(root/file)
        assert im.mode=="P" and im.size==size and max(im.getdata()) < 16, (name,file)
    for pal in ("normal.pal","shiny.pal"):
        assert len((root/pal).read_text().splitlines())==19, (name,pal)
print("PASS: Corrupted Realm map, portal access, six grass encounters, catch-only retry, Rift rule, and sprite dimensions")
