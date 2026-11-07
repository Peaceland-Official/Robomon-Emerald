#!/usr/bin/env python3
"""Fail fast if Eree's map, art or battle wiring is incomplete."""
import json
import struct
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
def read(path):
    return (ROOT / path).read_text(encoding="utf8")
def require(cond, why):
    if not cond:
        raise AssertionError(why)
def map_json(name):
    return json.loads(read(f"data/maps/{name}/map.json"))
def cells(path, w, h):
    b = (ROOT / path).read_bytes()
    require(len(b) == w*h*2, f"{path} size {len(b)} != {w*h*2}")
    return struct.unpack("<" + "H" * (w*h), b)
etty = map_json("Etty")
lab = map_json("Etty_EreeLab")
layouts = {x["id"]:x for x in json.loads(read("data/layouts/layouts.json"))["layouts"]}
for m in (etty, lab):
    layout = layouts[m["layout"]]
    cells(layout["blockdata_filepath"], layout["width"], layout["height"])
    require((ROOT / layout["border_filepath"]).exists(), f"{m['id']} missing border")
    for event in m["object_events"] + m["bg_events"]:
        require(0 <= event["x"] < layout["width"] and 0 <= event["y"] < layout["height"],
                f"{m['id']} invalid event coordinate")
# Stepping on either lab doorway tile must exit automatically. A-button
# background signs alone do not trigger when walking through the door.
for exit_x in (6, 7):
    require(any(e.get("type") == "trigger" and e["x"] == exit_x
                and e["y"] == 12 and e.get("script") == "Etty_EreeLab_EventScript_Exit"
                and e.get("var") == "VAR_TEMP_0" and str(e.get("var_value")) == "0"
                for e in lab["coord_events"]),
            f"Eree lab exit tile {exit_x},12 does not automatically warp")
require(lab["id"] == "MAP_ETTY_EREE_LAB", "Wrong Eree lab map id")
require(lab["music"] == "MUS_DUMMY", "Lab music must remain disabled")
require(etty["music"] == "MUS_DUMMY", "Etty music must remain disabled")
require(any(e.get("script") == "Etty_EreeLabDoor" and (e["x"],e["y"])==(15,16)
            for e in etty["bg_events"]), "Etty lair door is missing")
require(any(e.get("script") == "Etty_EreesLairSign" for e in etty["bg_events"]),
        "Etty lab exterior sign missing")
require(not any(w["dest_map"] == "MAP_ETTY_EREE_LAB" for w in etty["warp_events"]),
        "Ungated warp bypasses guard")
require(any(e.get("graphics_id") == "OBJ_EVENT_GFX_EREE"
            and e.get("movement_type") == "MOVEMENT_TYPE_FACE_UP"
            for e in lab["object_events"]), "Eree must face his workbench")
require(any(e.get("graphics_id") == "OBJ_EVENT_GFX_ITEM_BALL"
            and e.get("flag") == "FLAG_ETTY_EREE_REWARD_HIDDEN"
            for e in lab["object_events"]), "Visible hidden-until-victory Fire Stone missing")
town_width = layouts[etty["layout"]]["width"]
town_height = layouts[etty["layout"]]["height"]
town = cells(layouts[etty["layout"]]["blockdata_filepath"], town_width, town_height)
require(town[16*town_width+15] == town[16*town_width+7], "Eree's copied lab door is not present")
# Eree's laboratory must not look like an unmodified second copy of
# Wem's lab. Its three-row, seven-wide gabled roof is assembled from the
# existing house-roof metatiles; its original laboratory walls/door remain.
for roof_row, source_y in enumerate((4, 5, 6)):
    for dest_x in range(11, 18):
        source_x = 2 if dest_x == 11 else 6 if dest_x == 17 else 3
        actual = town[(12 + roof_row) * town_width + dest_x]
        expected = town[source_y * town_width + source_x]
        require(actual == expected,
                f"Eree facade roof tile ({dest_x},{12 + roof_row}) is incorrect")
        wem_roof_tile = town[(12 + roof_row) * town_width + dest_x - 8]
        require(actual != wem_roof_tile or dest_x not in (11, 17),
                "Eree's lab facade is indistinguishable from Wem's roof")
require(town[15*town_width+15] == town[15*town_width+7],
        "Eree lab lower walls must remain unchanged")
# Eree's door is a solid door metatile, approached from walkable ground.
require(town[16*town_width+15] & 0x400, "Eree exterior door should be a solid door")
require(not (town[17*town_width+15] & 0x400), "Eree entrance approach is blocked")
lab_tiles = cells(layouts[lab["layout"]]["blockdata_filepath"],13,13)
wem_tiles = cells("data/layouts/LittlerootTown_ProfessorBirchsLab/map.bin",13,13)
require(lab_tiles != wem_tiles, "Eree's lab must not be identical to Wem's lab")
for exit_x in (6, 7):
    require(not (lab_tiles[12*13+exit_x] & 0x400),
            f"Eree lab exit {exit_x},12 is blocked")
require(not (lab_tiles[11*13+6] & 0x400), "Eree lab entrance landing is blocked")
require(not (lab_tiles[5*13+6] & 0x400), "Eree NPC stands on blocked floor")
for name, x, y in (("Assistant", 3, 8), ("Technician", 9, 8)):
    require(not (lab_tiles[y*13+x] & 0x400),
            f"Eree's {name} NPC stands on a blocked furniture tile")

# An NPC being on a non-collision tile is not enough: the player must be
# able to approach and talk to them from the laboratory's actual entrance.
# Treat NPC-occupied tiles as obstacles, as the engine does for stationary
# objects. Check Eree before the battle and the Fire Stone after Eree flees.
from collections import deque
lab_objects = lab["object_events"]
for local_id, xy, script_label in (
    ("LOCALID_ETTY_EREE", (6, 5), "Etty_EreeLab_EventScript_Eree"),
    ("LOCALID_ETTY_EREE_REWARD", (6, 5), "Etty_EreeLab_EventScript_FireStone"),
    ("LOCALID_ETTY_EREE_ASSISTANT", (3, 8), "Etty_EreeLab_EventScript_Assistant"),
    ("LOCALID_ETTY_EREE_TECHNICIAN", (9, 8), "Etty_EreeLab_EventScript_Technician"),
):
    matching = [o for o in lab_objects if o["local_id"] == local_id]
    require(len(matching) == 1, f"{local_id}: expected exactly one lab NPC")
    obj = matching[0]
    require((obj["x"], obj["y"]) == xy, f"{local_id}: unexpected NPC position")
    require(obj["script"] == script_label, f"{local_id}: incorrect interaction script")
    require(script_label + "::" in read("data/maps/Etty_EreeLab/scripts.inc"),
            f"{local_id}: referenced dialogue/event is undefined")

def lab_walkable(x, y):
    return 0 <= x < 13 and 0 <= y < 13 and not (lab_tiles[y * 13 + x] & 0x400)

def reachable_from_door(occupied):
    start = (6, 11)
    require(lab_walkable(*start) and start not in occupied,
            "Lab arrival tile is inaccessible")
    seen, pending = {start}, deque([start])
    while pending:
        x, y = pending.popleft()
        for next_xy in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if next_xy not in seen and next_xy not in occupied and lab_walkable(*next_xy):
                seen.add(next_xy)
                pending.append(next_xy)
    return seen

staff = {(3, 8), (9, 8)}
for stage, target, occupied in (
    ("Eree confrontation", (6, 5), staff | {(6, 5)}),
    ("Fire Stone pickup", (6, 5), staff | {(6, 5)}),
    ("Assistant dialogue", (3, 8), staff | {(6, 5)}),
    ("Technician dialogue", (9, 8), staff | {(6, 5)}),
):
    reachable = reachable_from_door(occupied)
    x, y = target
    require(any(pos in reachable for pos in ((x - 1, y), (x + 1, y),
                                              (x, y - 1), (x, y + 1))),
            f"{stage} cannot be interacted with from the lab entrance")
print("PASS: laboratory NPCs, boss and reward have reachable A-button approaches")
# Eree must have a clear, unblocked path to flee in either direction.
for side_x in (5, 7):
    for y in (5, 6, 7, 8):
        require(not (lab_tiles[y*13+side_x] & 0x400),
                f"Eree flee animation blocked at {side_x},{y}")

# Eree must face a real instrument-covered 4x2 lab workbench, not the
# yellow cabinet that formerly occupied (6,4). Compare against the
# original lab's complete equipment-table top and supporting lower row.
for y in range(2):
    for x in range(4):
        require(lab_tiles[(3+y)*13 + 5+x] == (wem_tiles[(1+y)*13 + 6+x] | 0x400),
                f"Eree experiment workbench tile {5+x},{3+y} is incomplete")
require(lab_tiles[4*13+9] == 0x3202,
        "Old yellow storage cabinet still obstructs Eree's experiment table")
for x in range(5, 9):
    require(lab_tiles[4*13+x] & 0x400,
            f"Eree workbench lower edge {x},4 must be solid furniture")
require(not (lab_tiles[5*13+6] & 0x400),
        "Eree cannot stand immediately south of the experiment table")
heals = json.loads(read("src/data/heal_locations.json"))["heal_locations"]
require(any(h["id"] == "HEAL_LOCATION_ETTY_PLAYER_HOUSE_2F"
            and h["map"] == "MAP_ETTY_PLAYER_HOUSE_2F" for h in heals),
        "Eree defeat must respawn at the actual Etty house")
script = read("data/maps/Etty_EreeLab/scripts.inc")
# Both laboratory researchers were captured by Eree. They must actually
# request rescue before the battle and react to Eree's defeat afterwards.
# Static script assertions are not a substitute for emulator dialogue tests.
for role in ("Assistant", "Technician"):
    label = f"Etty_EreeLab_EventScript_{role}"
    before = script.split(label + "::", 1)[1].split(label + "Freed::", 1)[0]
    freed = script.split(label + "Freed::", 1)[1].split("end", 1)[0]
    plea = script.split(f"Etty_EreeLab_Text_{role}:", 1)[1].split("Etty_EreeLab_Text_", 1)[0]
    require("lock" in before and "faceplayer" in before,
            f"{role} cannot be spoken to properly")
    require(f"goto_if_set FLAG_ETTY_EREE_DEFEATED, {label}Freed" in before,
            f"{role} never switches to rescued dialogue")
    require(f"msgbox Etty_EreeLab_Text_{role}, MSGBOX_DEFAULT" in before,
            f"{role} does not speak before the Eree battle")
    require(f"msgbox Etty_EreeLab_Text_{role}Freed, MSGBOX_DEFAULT" in freed,
            f"{role} does not speak after the Eree battle")
    require("release" in before and "release" in freed,
            f"{role} dialogue may leave the player locked")
    require("Please help us!" in plea and
            "Eree has captured us!" in plea,
            f"{role} is missing the agreed captured-NPC dialogue")
print("PASS: both Eree lab researchers ask for rescue and acknowledge victory")
require("setvar VAR_TEMP_0, 0" in script, "Eree lab doorway trigger variable not initialized")
town_script = read("data/maps/Etty/scripts.inc")
party = read("src/data/trainer_parties.h")
trainer = read("src/data/trainers.h")
for text in ("TRAINER_EREE", "Etty_EreeStartBattleText",
             "Etty_EreeDefeatedText", "FLAG_ETTY_EREE_DEFEATED",
             "FLAG_ETTY_EREE_FIRE_STONE_TAKEN", "ITEM_FIRE_STONE",
             "LOCALID_ETTY_EREE_REWARD", "Etty_EreeLab_EventScript_Victory"):
    require(text in script, f"Boss script missing {text}")
for text in ("getpartysize", "Etty_EreeGuardNoStarterText", "ITEM_POTION",
             "FLAG_ETTY_EREE_GUARD_OIL_GIVEN", "warp MAP_ETTY_EREE_LAB, 6, 11"):
    require(text in town_script, f"Guard missing {text}")
# Talking to the guard must be a functional alternative to using the door:
# give the oil once, do not consume the one-time flag when the bag is full,
# and do not tell a player with a starter that the gift was already given.
guard = town_script.split("Etty_EreeGuard::", 1)[1].split("Etty_EreeLabDoor_BagFullText:", 1)[0]
require("goto_if_set FLAG_ETTY_EREE_GUARD_OIL_GIVEN, Etty_EreeGuard_AfterOil" in guard,
        "Guard repeats the Normal Oil gift or gives premature after-gift dialogue")
require("additem ITEM_POTION, 1" in guard and
        "goto_if_eq VAR_RESULT, FALSE, Etty_EreeGuard_BagFull" in guard and
        "playse SE_SUCCESS" in guard and
        "giveitem ITEM_POTION" not in guard and "playfanfare" not in guard,
        "Talking to Eree guard must give oil, handle a full bag, and use SFX only")
require(guard.index("goto_if_eq VAR_RESULT, FALSE, Etty_EreeGuard_BagFull") <
        guard.index("setflag FLAG_ETTY_EREE_GUARD_OIL_GIVEN"),
        "Guard consumes its one-time oil gift even if the bag is full")
require("Etty_EreeGuard_BeforeStarter::" in guard and
        "Etty_EreeGuard_AfterOil::" in guard,
        "Guard's before-starter and after-gift branches are missing")
print("PASS: guard awards Normal Oil once via dialogue or the lab door")

# Preserve the exact confrontation the player approved. The trainer's
# pre-battle dialogue is stored in the town script, not the lab script.
start_text = town_script.split("Etty_EreeStartBattleText:", 1)[1].split("Etty_EreeDefeatedText:", 1)[0]
for approved_line in ("ARGH! YOU STARTLED ME!", "NO ONE STARTLES ME!",
                      "YOU'LL PAY FOR THAT!"):
    require(approved_line in start_text,
            f"Eree's approved confrontation dialogue lost: {approved_line}")
require(start_text.index("ARGH! YOU STARTLED ME!") <
        start_text.index("NO ONE STARTLES ME!") <
        start_text.index("YOU'LL PAY FOR THAT!"),
        "Eree's approved confrontation dialogue is out of order")

# A trainer with the right four moves *among others* is not sufficient.
# Enforce the exact approved set, in the approved order, for Watcheree.
eree_party = party.split("sParty_Eree[]", 1)[1].split("};", 1)[0]
require(".species = SPECIES_WATCHEREE" in eree_party,
        "Eree must send Watcheree, not a substitute species")
move_list = eree_party.split(".moves = {", 1)[1].split("}", 1)[0]
actual_moves = [move.strip() for move in move_list.split(",")]
expected_moves = ["MOVE_GIGA_DRAIN", "MOVE_RAZOR_LEAF",
                  "MOVE_BRICK_BREAK", "MOVE_SLEEP_POWDER"]
require(actual_moves == expected_moves,
        f"Watcheree's four moves changed: {actual_moves}")
print("PASS: original Eree confrontation and exact Watcheree moves preserved")
require("SPECIES_WATCHEREE" in party and "TRAINER_PIC_EREE" in trainer,
        "Eree trainer is not using original character art")
for path, dims in (
    ("graphics/pokemon/watcheree/front.png",(64,64)),
    ("graphics/pokemon/watcheree/anim_front.png",(64,128)),
    ("graphics/pokemon/watcheree/back.png",(64,64)),
    ("graphics/pokemon/watcheree/icon.png",(32,64)),
    ("graphics/object_events/pics/people/eree.png",(16,288)),
    ("graphics/trainers/front_pics/eree.png",(64,64)),
):
    with Image.open(ROOT / path) as im:
        require(im.size == dims and im.mode == "P", f"{path} wrong image format")
        require(max(im.getdata()) < 16, f"{path} uses >16-color palette")
        require(len(set(im.getdata())) > 2, f"{path} is blank or placeholder")
# Reject the two art regressions reported during gameplay: blue foliage
# and the recovered source's broad white/red smile. This checks the actual
# generated indexed sprites, not merely palette declarations in the installer.
with Image.open(ROOT / "graphics/pokemon/watcheree/front.png") as watch:
    require(any(watch.getpixel((x, y)) == 2 for y in range(4, 20) for x in range(64)),
            "Watcheree is missing its green foliage")
    require(not any(watch.getpixel((x, y)) in (4, 5)
                    for y in range(32, 42) for x in range(15, 45)),
            "Watcheree has the rejected red/white smiling mouth")
    require(all(watch.getpixel((x, y)) == 1
                for y in (36, 37) for x in range(22, 40)),
            "Watcheree serious mouth was altered")
    palette = watch.getpalette()
    require(tuple(palette[6:9]) == (65, 175, 0),
            "Watcheree foliage palette must remain green, not blue")
with Image.open(ROOT / "graphics/trainers/front_pics/eree.png") as portrait:
    palette = portrait.getpalette()
    require(tuple(palette[3:6]) == (135, 255, 0),
            "Eree portrait foliage palette must remain green, not blue")
    require(not any(palette[3 * idx + 2] > palette[3 * idx + 1]
                    for idx in set(portrait.getdata()) if idx != 0),
            "Eree portrait uses a blue-dominant nontransparent color")
print("PASS: Watcheree and Eree retain green foliage and no rejected grin")
# Eree's runtime overworld palette must be separate from shared NPC_3:
# Roboboards change NPC_3 index 8 to blue, which previously turned Eree blue.
eree_palette = read("graphics/object_events/palettes/eree.pal").splitlines()
require(eree_palette[:3] == ["JASC-PAL", "0100", "16"],
        "Eree's dedicated overworld palette is malformed")
require(tuple(map(int, eree_palette[3 + 8].split())) == (115, 189, 0),
        "Eree overworld foliage index 8 is not the approved green")
with Image.open(ROOT / "graphics/object_events/pics/people/eree.png") as overworld:
    require(8 in set(overworld.getdata()), "Eree overworld never uses green foliage slot 8")
info = read("src/data/object_events/object_event_graphics_info.h")
eree_info = info.split("gObjectEventGraphicsInfo_Eree = {", 1)[1].split("};", 1)[0]
require(".paletteTag = OBJ_EVENT_PAL_TAG_EREE" in eree_info and
        ".paletteSlot = PALSLOT_NPC_SPECIAL" in eree_info,
        "Eree is still using the shared blue-tinted NPC_3 runtime palette")
require("gObjectEventPal_Eree" in read("src/data/object_events/object_event_graphics.h") and
        "{gObjectEventPal_Eree,                  OBJ_EVENT_PAL_TAG_EREE}" in read("src/event_object_movement.c"),
        "Eree's dedicated palette is not registered in the object engine")
print("PASS: Eree overworld has its own runtime green palette (no Roboboard blue)")

# Static state-machine regression checks. These are not substitutes for
# playing the battle in an emulator, but catch accidental one-time reward
# duplication and the common full-bag reward-loss regression.
transition = script.split("Etty_EreeLab_OnTransition::", 1)[1].split("Etty_EreeLab_HideReward::", 1)[0]
require("call_if_unset FLAG_ETTY_EREE_DEFEATED, Etty_EreeLab_HideReward" in transition and
        "call_if_set FLAG_ETTY_EREE_DEFEATED, Etty_EreeLab_ShowReward" in transition and
        "call_if_set FLAG_ETTY_EREE_FIRE_STONE_TAKEN, Etty_EreeLab_HideReward" in transition,
        "Fire Stone visibility does not persist correctly across map re-entry")
victory = script.split("Etty_EreeLab_EventScript_FleeDone::", 1)[1].split("Etty_EreeLab_Movement_FleeRight:", 1)[0]
require(victory.index("setflag FLAG_ETTY_EREE_DEFEATED") <
        victory.index("clearflag FLAG_ETTY_EREE_REWARD_HIDDEN") <
        victory.index("addobject LOCALID_ETTY_EREE_REWARD"),
        "Victory must persist boss defeat before revealing the Fire Stone")
reward = script.split("Etty_EreeLab_EventScript_FireStone::", 1)[1].split("Etty_EreeLab_EventScript_BagFull::", 1)[0]
require(reward.index("additem ITEM_FIRE_STONE, 1") <
        reward.index("goto_if_eq VAR_RESULT, FALSE, Etty_EreeLab_EventScript_BagFull") <
        reward.index("setflag FLAG_ETTY_EREE_FIRE_STONE_TAKEN") <
        reward.index("removeobject LOCALID_ETTY_EREE_REWARD") <
        reward.index("playse SE_SUCCESS"),
        "Fire Stone must remain collectible if bag is full and disappear only after pickup with SFX")
require("giveitem ITEM_FIRE_STONE" not in reward and "playfanfare" not in reward,
        "Fire Stone pickup must not use a musical item fanfare")
require("setrespawn HEAL_LOCATION_ETTY_PLAYER_HOUSE_2F" in
        script.split("Etty_EreeLab_SetHomeMale::", 1)[1].split("Etty_EreeLab_SetHomeFemale::", 1)[0] and
        "setrespawn HEAL_LOCATION_ETTY_PLAYER_HOUSE_2F" in
        script.split("Etty_EreeLab_SetHomeFemale::", 1)[1].split("Etty_EreeLab_EventScript_Victory::", 1)[0],
        "Both Riku and Mei must return to their Etty home after a whiteout")
print("PASS: Fire Stone persistence/full-bag ordering and both player defeat respawns")

# Map-level MUS_DUMMY does not silence trainer-battle music or fanfares.
# Verify that the shared sound engine disables BGM while preserving SFX.
sound = read("src/sound.c")
require("COMMON_DATA bool8 gDisableMusic = TRUE;" in sound,
        "Music must be disabled from startup")
require("void InitMapMusic(void)\n{\n    // Never re-enable BGM after resetting the map music state.\n    gDisableMusic = TRUE;" in sound,
        "Map initialization re-enables music")
require("sFanfareCounter = gDisableMusic ? 0 :" in sound,
        "Item/battle fanfare can play a melody")
require("if (!gDisableMusic)\n        m4aSongNumStart(songNum);" in sound,
        "Fanfare playback bypasses music-free setting")
require("void PlaySE(u16 songNum)" in sound and "m4aSongNumStart(songNum);" in sound.split("void PlaySE(u16 songNum)", 1)[1][:100],
        "Sound effects must remain enabled")
print("PASS: Eree lab, exterior, boss moves, original-art sprites and Fire Stone wiring")
