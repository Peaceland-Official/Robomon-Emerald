#!/usr/bin/env python3
"""Protect the approved ROBOMON story and unique-battle state machines.

Source-level checks only. A passing result does NOT mean the encounters
have been played through in Delta or mGBA.
"""
import json
import re
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def source(path):
    return (ROOT / path).read_text(encoding="utf-8")

def require(ok, message):
    if not ok:
        raise AssertionError(message)

def block(text, label):
    match = re.search(r"(?ms)^" + re.escape(label) +
                      r"::?\s*\n(.*?)(?=^[A-Za-z_][A-Za-z_0-9]*::?\s*$|\Z)", text)
    require(match is not None, f"Missing script label {label}")
    return match.group(1)

lab_path = "data/maps/LittlerootTown_ProfessorBirchsLab"
lab = source(f"{lab_path}/scripts.inc")
etty_intro = block(source("data/maps/Etty/scripts.inc"), "Etty_EventScript_WemWelcome")
for phrase in ("Etty_WemWelcomeText", "Etty_WemHouseText",
               "setvar VAR_LITTLEROOT_INTRO_STATE, 7"):
    require(phrase in etty_intro, "Etty welcome must still direct the player home first")
require(not re.search(r"\byut[oa]\b|\byuna\b", lab + source("data/maps/Etty/scripts.inc"), re.I),
        "Yuto and Yuna must not appear or speak in the Etty welcome or lab")
require("LOCALID_BIRCHS_LAB_RIVAL" not in lab and "{RIVAL}" not in lab,
        "Wem's Lab must not retain rival actions or dialogue, including legacy branches")
events = json.loads(source(f"{lab_path}/map.json"))["object_events"]
require({e["script"] for e in events} == {
    "LittlerootTown_ProfessorBirchsLab_EventScript_Aide",
    "LittlerootTown_ProfessorBirchsLab_EventScript_Birch",
    "Robomon_Lab_BoardBilly", "Robomon_Lab_BoardBob", "Robomon_Lab_BoardSapling"},
    "Wem, the aide and all three boards are the only laboratory object events")
intro = block(lab, "Robomon_Lab_FirstMeeting")
require("setvar VAR_LITTLEROOT_INTRO_STATE, 9" in intro and
        "releaseall" in intro and "checkplayergender" not in intro,
        "Both playable characters must unlock the same starter choices")
for label, fragment in (
    ("Robomon_Lab_Text_WemWelcome", "Ahh, {PLAYER}!"),
    ("Robomon_Lab_Text_WemPotential", "overthrow Lee!"),
    ("Robomon_Lab_Text_WemLee", "hidden away by Lee"),
    ("Robomon_Lab_Text_WemStarters", "Choose one of these ROBOMON"),
):
    require(f"msgbox {label}" in intro and fragment in block(lab, label),
            f"Approved Professor Wem dialogue missing: {label}")
for species, script in (("SPECIES_ARON", "Billy"), ("SPECIES_ZIGZAGOON", "Bob"),
                        ("SPECIES_TREECKO", "Sapling")):
    choose = block(lab, f"Robomon_Lab_Board{script}")
    require(f"givemon {species}, 5" in choose and
            f"MON_GIVEN_TO_PARTY, Robomon_Lab_Chosen{script}" in choose and
            "Robomon_Lab_CancelBoard" in choose,
            f"Starter {script} must retain its animation, choice and handoff")
selected = block(lab, "Robomon_Lab_StarterChosen")
for snippet in ("setflag FLAG_SYS_POKEMON_GET", "setvar VAR_LITTLEROOT_INTRO_STATE, 10",
                "Robomon_Lab_HideChosenBoards", "msgbox Robomon_Lab_Text_WemFinal", "release"):
    require(snippet in selected, f"Starter completion lost {snippet}")
require(selected.count("removeobject") == 3 and "addobject" not in selected,
        "Finish by putting away all three boards without spawning a rival")
for fragment in ("Well, it is decided!", "{PLAYER} gets {STR_VAR_1}", "ROBOMON adventure!"):
    require(fragment in block(lab, "Robomon_Lab_Text_WemFinal"),
            f"Missing solo post-selection phrase {fragment}")
print("PASS: Etty and Wem's Lab have no rival; solo starter progression preserved")

# Protect both Rouse exits against the original softlock: the player lands
# at (8,7), then must be able to step south onto either scripted exit tile.
# Collision and path reachability are independently checked by check_etty_maps.
rouse_ground = json.loads(source("data/maps/Etty_Rouse_1F/map.json"))
rouse_ground_scripts = source("data/maps/Etty_Rouse_1F/scripts.inc")
for event_type in ("coord_events", "bg_events"):
    exits = {(e["x"], e["y"]) for e in rouse_ground[event_type]
             if e.get("script") == "Rouse_Exit"}
    require(exits == {(8, 8), (9, 8)},
            f"Rouse {event_type} must cover both walk-on exit tiles")
rouse_exit = block(rouse_ground_scripts, "Rouse_Exit")
require("lockall" in rouse_exit and
        "warp MAP_ETTY, 14, 9" in rouse_exit and
        "waitstate" in rouse_exit,
        "Rouse exit must warp back to Etty without releasing input early")
town = json.loads(source("data/maps/Etty/map.json"))
require(any(e.get("script") == "Etty_RouseDoor" and
            (e["x"], e["y"]) == (14, 8) for e in town["bg_events"]),
        "Etty Rouse entrance event missing or moved")
require("warp MAP_ETTY_ROUSE_1F, 8, 7" in
        block(source("data/maps/Etty/scripts.inc"), "Etty_RouseDoor"),
        "Rouse entry must land immediately north of the exit tiles")
print("PASS: Rouse ground-floor entrance and both exit triggers wired")

# Verify both stair warps resolve to each other's declared warp index.
# A source script existing is insufficient if the player cannot return
# downstairs from the upstairs Controller room.
upper_map = json.loads(source("data/maps/Etty_Rouse_2F/map.json"))
ground_stairs = rouse_ground["warp_events"]
upper_stairs = upper_map["warp_events"]
require(len(ground_stairs) == 1 and len(upper_stairs) == 1,
        "Rouse must have one paired staircase warp per floor")
require(ground_stairs[0]["dest_map"] == "MAP_ETTY_ROUSE_2F" and
        str(ground_stairs[0]["dest_warp_id"]) == "0" and
        upper_stairs[0]["dest_map"] == "MAP_ETTY_ROUSE_1F" and
        str(upper_stairs[0]["dest_warp_id"]) == "0",
        "Rouse upstairs/downstairs warp destinations are not reciprocal")
require((ground_stairs[0]["x"], ground_stairs[0]["y"]) == (8, 2) and
        (upper_stairs[0]["x"], upper_stairs[0]["y"]) == (7, 1),
        "Rouse staircase tiles unexpectedly moved; inspect layouts")
print("PASS: Rouse staircase warp indices and destinations reciprocal")


# The exterior sign window must disappear after the player dismisses it;
# otherwise the box can linger over the outdoor map until a building warp.
etty_scripts = source("data/maps/Etty/scripts.inc")
for sign in (
    "Etty_PlayersHouseSign", "Etty_RandomPersonsHouseSign",
    "Etty_OldLadysHouseSign", "Etty_ProfessionalNappersHouseSign",
    "Etty_BreadEnthusiastsHouseSign", "Etty_RetiredRobotsHouseSign",
    "Etty_MissingSockCollectorsHouseSign", "Etty_RouseSign", "Etty_WemsLabSign",
    "Etty_RoboMartSign", "Etty_FactorySign", "Etty_EreesLairSign",
):
    commands = block(etty_scripts, sign)
    require("MSGBOX_SIGN" in commands and "closemessage" in commands and
            commands.index("MSGBOX_SIGN") < commands.index("closemessage"),
            f"{sign} must explicitly dismiss its message box")
print("PASS: Etty exterior building signs dismiss their text windows")

# Eree's Lair guard is NOT the hungry chicken guard. His Normal Oil reward
# must remain a real one-time inventory item, with no musical item fanfare.
# Both the A-button door and the guard NPC can give the reward; whichever
# is used first must set the same flag only after additem succeeds.
for label, bag_full in (
    ("Etty_EreeLabDoor", "Etty_EreeLabDoor_BagFull"),
    ("Etty_EreeGuard", "Etty_EreeGuard_BagFull"),
):
    reward = block(etty_scripts, label)
    required = (
        "additem ITEM_POTION, 1",
        f"goto_if_eq VAR_RESULT, FALSE, {bag_full}",
        "setflag FLAG_ETTY_EREE_GUARD_OIL_GIVEN",
        "playse SE_SUCCESS",
    )
    require(all(command in reward for command in required),
            f"{label}: Normal Oil reward or SFX-only handling missing")
    require(all(reward.index(a) < reward.index(b)
                for a, b in zip(required, required[1:])),
            f"{label}: reward flag must follow successful Bag add")
    require("giveitem " not in reward and "playfanfare" not in reward,
            f"{label}: musical item fanfare must not return")
    require("CHICKEN" not in reward.upper(),
            f"{label}: Eree's guard must not become the hungry chicken guard")
print("PASS: Eree guard Normal Oil is bag-safe and SFX-only at both entrances")



rouse = source("data/maps/Etty_Rouse_2F/scripts.inc")
console = block(rouse, "Rouse_GameConsole")
require("goto_if_set FLAG_ETTY_CONTROLLER_RESOLVED, Rouse_GameConsole_Completed" in console,
        "Controller must be one-time per save")
require("getpartysize" in console and
        "goto_if_eq VAR_RESULT, 0, Rouse_GameConsole_NoRobomon" in console,
        "Controller cannot be challenged without a ROBOMON")
require("setwildbattle SPECIES_THE_CONTROLLER, 30" in console and
        "dowildbattle" in console and
        console.index("setwildbattle") < console.index("dowildbattle"),
        "Console does not actually start The Controller battle")
require("specialvar VAR_RESULT, GetBattleOutcome" in console,
        "Controller result is not read from the completed battle")
for outcome in ("B_OUTCOME_WON", "B_OUTCOME_CAUGHT"):
    require(f"goto_if_eq VAR_RESULT, {outcome}, Rouse_GameConsole_Resolved" in console,
            f"Controller does not persist the {outcome} result")
require("FLAG_ETTY_CONTROLLER_RESOLVED" not in
        console.split("specialvar VAR_RESULT, GetBattleOutcome", 1)[1],
        "Controller must remain available if the player runs away")
resolved = block(rouse, "Rouse_GameConsole_Resolved")
require("setflag FLAG_ETTY_CONTROLLER_RESOLVED" in resolved,
        "Win/catch does not mark the Controller as resolved")
require("setflag FLAG_ETTY_CONTROLLER_RESOLVED" not in
        block(rouse, "Rouse_GameConsole_Leave"),
        "Declining the encounter must not consume it")
require("setflag FLAG_ETTY_CONTROLLER_RESOLVED" not in
        block(rouse, "Rouse_GameConsole_NoRobomon"),
        "Having no ROBOMON must not consume the encounter")
upper = json.loads(source("data/maps/Etty_Rouse_2F/map.json"))
require(sum(e.get("script") == "Rouse_GameConsole"
            for e in upper["bg_events"]) == 1,
        "There must be exactly one upstairs console encounter")
species = source("src/data/pokemon/species_info.h")
controller_match = re.search(
    r"(?ms)^\s*\[SPECIES_OLD_UNOWN_C\]\s*=\s*\{(.*?)(?=^\s*\[SPECIES_|\Z)",
    species,
)
require(controller_match is not None, "Controller species definition missing")
controller = controller_match.group(1)
require(".types = { TYPE_ELECTRIC, TYPE_DARK }" in controller,
        "The Controller must be Thunder (Electric)/Dark")
names = source("src/data/text/species_names.h")
require('[SPECIES_OLD_UNOWN_C] = _("CONTROLLER")' in names,
        "Controller's battle name regressed to '?'")
require("#define SPECIES_THE_CONTROLLER SPECIES_OLD_UNOWN_C" in
        source("include/constants/species.h"),
        "The Controller must use its unique species slot")
print("PASS: Controller encounter, name, type and one-time battle outcomes")
# The engine's ten-character nickname/save fields must not be widened just
# to display the unique boss's full name in battle messages.
battle_message = source("src/battle_message.c")
require('sText_RouseControllerBattleName[] = _("THE CONTROLLER")' in battle_message,
        "Controller's full title is missing from battle text")
require("GetMonData(&gEnemyParty[monIndex], MON_DATA_SPECIES) == SPECIES_THE_CONTROLLER" in battle_message
        and "toCpy = sText_RouseControllerBattleName;" in battle_message
        and "!(gBattleTypeFlags & BATTLE_TYPE_TRAINER)" in battle_message,
        "Controller battle text override must be restricted to wild Controller")
require('[SPECIES_OLD_UNOWN_C] = _("CONTROLLER")' in names,
        "Preserve ten-character species storage for save compatibility")
for opponent_placeholder in ("B_TXT_OPPONENT_MON1_NAME", "B_TXT_OPPONENT_MON2_NAME"):
    section = battle_message.split("case " + opponent_placeholder + ":", 1)
    require(len(section) == 2
            and "toCpy = sText_RouseControllerBattleName;" in section[1].split("break;", 1)[0],
            f"{opponent_placeholder} must display full Controller title in wild battles")
print("PASS: full THE CONTROLLER title is used in wild battle dialogue (not status bar)")


eree = source("data/maps/Etty_EreeLab/scripts.inc")
battle = block(eree, "Etty_EreeLab_EventScript_Eree")
require("trainerbattle_single TRAINER_EREE" in battle and
        "Etty_EreeLab_EventScript_Victory" in battle,
        "Eree must have a real trainer battle and a victory callback")
require("setrespawn HEAL_LOCATION_ETTY_PLAYER_HOUSE_2F" in
        block(eree, "Etty_EreeLab_SetHomeFemale") and
        "setrespawn HEAL_LOCATION_ETTY_PLAYER_HOUSE_2F" in
        block(eree, "Etty_EreeLab_SetHomeMale"),
        "Eree defeat must return either player home")
require("setflag FLAG_ETTY_EREE_DEFEATED" in
        block(eree, "Etty_EreeLab_EventScript_FleeDone"),
        "Eree victory must persist")
print("PASS: Eree battle callback and defeat respawn source checks")
# The boss's Fire Stone is collected from a visible object after victory.
# Preserve the approved pickup line, full-Bag retry and no-music rules.
stone = block(eree, "Etty_EreeLab_EventScript_FireStone")
stone_steps = (
    "additem ITEM_FIRE_STONE, 1",
    "goto_if_eq VAR_RESULT, FALSE, Etty_EreeLab_EventScript_BagFull",
    "setflag FLAG_ETTY_EREE_FIRE_STONE_TAKEN",
    "setflag FLAG_ETTY_EREE_REWARD_HIDDEN",
    "removeobject LOCALID_ETTY_EREE_REWARD",
    "playse SE_SUCCESS",
    "msgbox Etty_EreeFireStoneText, MSGBOX_DEFAULT",
)
require(all(command in stone for command in stone_steps) and
        all(stone.index(a) < stone.index(b)
            for a, b in zip(stone_steps, stone_steps[1:])),
        "Eree's Fire Stone must be awarded once, then hidden, with SFX")
require("giveitem " not in stone and "playfanfare" not in stone,
        "Eree's Fire Stone must not play musical item fanfare")
require("You got a Fire Stone!$" in
        block(etty_scripts, "Etty_EreeFireStoneText"),
        "Approved Eree Fire Stone pickup dialogue missing")
print("PASS: Eree Fire Stone pickup is one-time and SFX-only")
# Keep Mom's TOWN MAP and the Factory's WORLD MAP separate.
mom = source("data/maps/Etty_PlayerHouse_1F/scripts.inc")
mom_gift = block(mom, "Etty_PlayerHouse_1F_EventScript_MomGiveMap")
require("additem ITEM_TOWN_MAP, 1" in mom_gift and
        "goto_if_eq VAR_RESULT, FALSE, Etty_PlayerHouse_1F_EventScript_MomBagFull" in mom_gift and
        "playse SE_SUCCESS" in mom_gift and
        "msgbox Etty_PlayerHouse_1F_Text_MomReceivedMap" in mom_gift and
        mom_gift.index("additem ITEM_TOWN_MAP, 1") <
        mom_gift.index("setvar VAR_LITTLEROOT_INTRO_STATE, 8") and
        "giveitem " not in mom_gift and "playfanfare" not in mom_gift,
        "Mom must award TOWN MAP without music and advance only after successful bag add")
require("msgbox Etty_PlayerHouse_1F_Text_MomBagFull" in
        block(mom, "Etty_PlayerHouse_1F_EventScript_MomBagFull") and
        "setvar VAR_LITTLEROOT_INTRO_STATE" not in
        block(mom, "Etty_PlayerHouse_1F_EventScript_MomBagFull"),
        "Full bag must not consume Mom\'s one-time TOWN MAP gift")
bag_full_text = block(mom, "Etty_PlayerHouse_1F_Text_MomBagFull")
require(r'Come back\n"' in bag_full_text and r'Come back\\n"' not in bag_full_text,
        "Mom full-bag text must use one Emerald newline escape, not two")
require(mom.count("ROBOMON Trainer!$") >= 2,
        "Mom's complete ROBOMON Trainer! dialogue must remain for both players")
factory = json.loads(source("data/maps/Etty_Factory/map.json"))
require(factory["id"] == "MAP_ETTY_FACTORY" and
        factory["name"] == "Etty_Factory",
        "Factory checks must never target Eree's Lab")
require(any(e.get("script") == "Etty_Factory_Scientist"
            for e in factory["object_events"]) and
        any(e.get("script") == "Etty_Factory_MysteriousMan"
            for e in factory["object_events"]),
        "Factory healer or Mysterious Man NPC is missing")
# The private Factory tileset replaces the floor emblem while retaining the
# healing centre's geometry and tile behaviors.
layouts = {entry["id"]: entry for entry in
           json.loads(source("data/layouts/layouts.json"))["layouts"]}
require(factory["layout"] == "LAYOUT_ETTY_FACTORY",
        "Factory must use the approved map-free healing-centre interior")
for field in ("width", "height", "primary_tileset", "border_filepath"):
    require(layouts["LAYOUT_ETTY_FACTORY"][field] ==
            layouts["LAYOUT_POKEMON_CENTER_1F"][field],
            f"Factory healing-centre geometry/tileset changed: {field}")
require(layouts["LAYOUT_ETTY_FACTORY"]["secondary_tileset"] == "gTileset_EttyFactory",
        "Factory must use the private Roboboard floor tileset")
secondary = ROOT / "data/tilesets/secondary"
stock_tiles = list(struct.iter_unpack("<8H", (secondary / "pokemon_center/metatiles.bin").read_bytes()))
factory_tiles = list(struct.iter_unpack("<8H", (secondary / "etty_factory/metatiles.bin").read_bytes()))
emblem_tiles = {row + column for row in (0x30, 0x38, 0x40) for column in range(4)}
remnant_tiles = {0x6D, 0x6E, 0x6F}
require(len(stock_tiles) == len(factory_tiles) and
        {i for i, (stock, custom) in enumerate(zip(stock_tiles, factory_tiles)) if stock != custom} == emblem_tiles | remnant_tiles,
        "Factory tileset must only change the original floor emblem")
require(all(word >> 12 == 10 for i in emblem_tiles for word in factory_tiles[i][:4]),
        "Factory floor emblem uses the wrong palette")
require(all(factory_tiles[i][:2] == stock_tiles[i][:2] and
            factory_tiles[i][4:] == stock_tiles[i][4:] for i in remnant_tiles),
        "Factory tileset must preserve shading and overlays above the floor emblem")
factory_npcs = {e["script"]: e for e in factory["object_events"]}
require(set(factory_npcs) == {"Etty_Factory_Scientist",
                              "Etty_Factory_MysteriousMan"},
        "Factory must contain only the healer and WORLD MAP giver")
require((factory_npcs["Etty_Factory_Scientist"]["x"],
         factory_npcs["Etty_Factory_Scientist"]["y"]) == (7, 2) and
        factory_npcs["Etty_Factory_Scientist"]["graphics_id"] == "OBJ_EVENT_GFX_FACTORY_LADY",
        "Factory lady must use her dedicated artwork behind the healing desk")
require((factory_npcs["Etty_Factory_MysteriousMan"]["x"],
         factory_npcs["Etty_Factory_MysteriousMan"]["y"]) == (4, 4),
        "Mysterious Man must remain accessible inside Factory")
require({(e["x"], e["y"], e["dest_map"], e["dest_warp_id"])
         for e in factory["warp_events"]} ==
        {(6, 8, "MAP_ETTY", "3"), (7, 8, "MAP_ETTY", "3")},
        "Factory exits must return to the Etty Factory entrance")
require(factory["music"] == "MUS_DUMMY",
        "Factory must preserve ROBOMON's no-music rule")
factory_scripts = source("data/maps/Etty_Factory/scripts.inc")
require("special HealPlayerParty" in
        block(factory_scripts, "Etty_Factory_Scientist"),
        "Factory must actually heal the player's ROBOMON")
require("setrespawn HEAL_LOCATION_ETTY_FACTORY" in
        block(factory_scripts, "Etty_Factory_OnTransition"),
        "Factory respawn must remain configured")
giver = block(factory_scripts, "Etty_Factory_MysteriousMan")
require("additem ITEM_WORLD_MAP, 1" in giver and
        "goto_if_eq VAR_RESULT, FALSE, Etty_Factory_MysteriousManBagFull" in giver and
        "setflag FLAG_ROBOMON_WORLD_MAP_RECEIVED" in giver and
        giver.index("additem ITEM_WORLD_MAP, 1") <
        giver.index("setflag FLAG_ROBOMON_WORLD_MAP_RECEIVED"),
        "Factory WORLD MAP flag must follow a successful Bag add")
# Bag ownership, not a possibly stale gift flag, determines whether the
# player needs the WORLD MAP. This also repairs a flag-set / item-missing
# save without handing out duplicates when the item is already owned.
require("checkitem ITEM_WORLD_MAP" in giver and
        "goto_if_eq VAR_RESULT, TRUE, Etty_Factory_MysteriousManAlreadyHasMap" in giver and
        "goto_if_set FLAG_ROBOMON_WORLD_MAP_RECEIVED" not in giver and
        giver.index("checkitem ITEM_WORLD_MAP") <
        giver.index("goto_if_eq VAR_RESULT, TRUE, Etty_Factory_MysteriousManAlreadyHasMap") <
        giver.index("additem ITEM_WORLD_MAP, 1"),
        "Factory gift must trust Bag ownership and repair missing-map saves")
already_owned = block(factory_scripts, "Etty_Factory_MysteriousManAlreadyHasMap")
require("setflag FLAG_ROBOMON_WORLD_MAP_RECEIVED" in already_owned and
        "goto Etty_Factory_MysteriousManRepeat" in already_owned and
        "additem" not in already_owned,
        "Legacy saves must reconcile the flag without duplicating the key item")

require("Hey, kid, I got somethin'" in factory_scripts and
        "for ya.$" in factory_scripts,
        "Mysterious Man's approved greeting was changed")
# The ROBOMON soundtrack is SFX-only. Item fanfares are musical tracks,
# so the Factory WORLD MAP gift must use an existing sound effect instead.
require("playse SE_SUCCESS" in giver and
        "playfanfare" not in giver and "waitfanfare" not in giver and
        giver.index("setflag FLAG_ROBOMON_WORLD_MAP_RECEIVED") <
        giver.index("playse SE_SUCCESS"),
        "Factory WORLD MAP gift must use SFX, not musical item fanfare")
bedroom = json.loads(source("data/maps/Etty_PlayerHouse_2F/map.json"))
# The player requested removal of the bedroom's hanging wall map.
# The portable WORLD MAP is still obtained from the Factory.
require(not any(e.get("script") == "EventScript_RegionMap"
                for e in bedroom["bg_events"]),
        "Removed bedroom wall-map interaction must not return")
# Preserve the original framed picture and all furniture. The picture is
# decorative: its former region-map behavior is disabled in the tileset.
shared_room = (ROOT / "data/layouts/LittlerootTown_BrendansHouse_2F/map.bin").read_bytes()
private_room = (ROOT / "data/layouts/Etty_PlayerHouse_2F/map.bin").read_bytes()
require(bedroom["layout"] == "LAYOUT_ETTY_PLAYER_HOUSE_2F",
        "Etty upstairs must use its own private layout")
require(len(shared_room) == len(private_room) == 9 * 8 * 2,
        "Etty upstairs map.bin must contain exactly 9x8 two-byte metatiles")
require(private_room == shared_room,
        "Etty upstairs must preserve the original picture and furniture")
attrs = (ROOT / "data/tilesets/secondary/brendans_mays_house/metatile_attributes.bin").read_bytes()
for y in (0, 1):
    offset = (y * 9 + 2) * 2
    tile = int.from_bytes(private_room[offset:offset+2], "little") & 0x3FF
    if tile >= 512:
        require(attrs[(tile - 512) * 2] != 0x85,
                "Upstairs framed picture must not open the region map")
# The Rouse upstairs previously reused the unedited Littleroot layout and
# therefore still displayed the unwanted original hanging wall map.
layouts = json.loads(source("data/layouts/layouts.json"))
rouse_upstairs = next(x for x in layouts["layouts"]
                     if x["id"] == "LAYOUT_ETTY_ROUSE_2F")
require(rouse_upstairs["blockdata_filepath"] ==
        "data/layouts/Etty_PlayerHouse_2F/map.bin",
        "Rouse upstairs must use the wall-map-free layout")
print("PASS: Etty upstairs original artwork preserved; map interaction disabled")
world_map = source("src/field_region_map.c")
# The cactus location is named Eternal Desert on the approved portable map.
# Keep the original internal node ID so navigation and cursor positions stay intact.
require('static const u8 sNameInfernalDesert[] = _("ETERNAL DESERT");' in world_map and
        'sNameInfernalDesert, sNameCorruptedRealm' in world_map and
        '_("INFERNAL DESERT")' not in world_map,
        "Portable WORLD MAP must display ETERNAL DESERT at the cactus node")
# Nov 7: top-row map travel must work directly from MiningVille to Skylands.
# The Eternal Desert must also have intuitive neighbouring selector routes.
# Check approved directional routes, not obsolete direct ground links.
import re
import struct
navigation = world_map.split("static const s8 sNavigation[NODE_COUNT][4] = {", 1)[1].split("};", 1)[0]
rows = {label.strip(): tuple(value.strip() for value in row.split(","))
        for row, label in re.findall(r"\{([^}]+)\},?\s*//([^\n]+)", navigation)}
require(rows.get("Miningville") == ("-1", "NODE_KRITTY", "NODE_ETTY", "-1") and
        rows.get("Kritty") == ("NODE_MININGVILLE", "-1", "-1", "NODE_SKYLANDS") and
        rows.get("Skylands") == ("-1", "NODE_CHIBI_VERSE", "NODE_KRITTY", "-1") and
        rows.get("Eternal Desert") == ("-1", "NODE_CORRUPTED_REALM", "-1", "-1"),
        "WORLD MAP navigation lost approved MiningVille/Kritty/Skylands or Eternal Desert routes")
bag_use = source("src/item_use.c")
require("void FieldInitRegionMap(MainCallback callback)" in world_map and
        "FieldInitRegionMap(CB2_ReturnToBagMenuPocket)" in bag_use,
        "Portable WORLD MAP must continue opening the region map renderer")
# Nov 7 Delta playtest: item shelves and comics must be reachable, not just text.
robomart = json.loads(source("data/maps/Etty_RoboMart/map.json"))
robomart_scripts = source("data/maps/Etty_RoboMart/scripts.inc")
require("There's so many robot fixing\\n" in robomart_scripts and
        "parts here!$" in robomart_scripts and
        any(e.get("script") == "Etty_RoboMart_PartsDisplay"
            for e in robomart["bg_events"]),
        "RoboMart parts-display interaction or exact dialogue missing")
# Match the Factory and Etty sign convention: close the real sign textbox
# before returning to the field, rather than leaving a stale display window.
parts_display = block(robomart_scripts, "Etty_RoboMart_PartsDisplay")
require("MSGBOX_SIGN" in parts_display and "closemessage" in parts_display
        and parts_display.index("MSGBOX_SIGN") < parts_display.index("closemessage"),
        "RoboMart parts-display sign must explicitly dismiss its textbox")
require("The shelves are full of\\n" in factory_scripts and
        "Billy The Robot comics…" in factory_scripts and
        "Billy The Robot 3:" in factory_scripts and
        "A Cat’s Claw" in factory_scripts and
        "Billy The Robot 6:" in factory_scripts and
        "Welcome The Baddies" in factory_scripts and
        any(e.get("script") == "Etty_Factory_ComicsShelf"
            for e in factory["bg_events"]),
        "Factory Billy The Robot comics interaction or dialogue missing")
for label in ("Etty_Factory_ComicsShelf", "Etty_Factory_Machinery"):
    interaction = block(factory_scripts, label)
    require("MSGBOX_SIGN" in interaction and "closemessage" in interaction
            and interaction.index("MSGBOX_SIGN") < interaction.index("closemessage"),
            f"{label}: sign textbox must close after reading")
# Do not let inherited vanilla sign/background events pre-empt ROBOMON
# merchandise or comic shelf scripts. NPC object events remain higher priority.
field_avatar = source("src/field_control_avatar.c")
interaction = field_avatar.split(
    "static const u8 *GetInteractionScript(struct MapPosition *position, "
    "u8 metatileBehavior, u8 direction)\n{", 1)[1].split(
    "\nstatic const u8 *GetInteracted", 1)[0]
assert interaction.index("GetInteractedObjectEventScript(position") < interaction.index(
    "return Etty_RoboMart_PartsDisplay;") < interaction.index(
    "return Etty_Factory_ComicsShelf;") < interaction.index(
    "GetInteractedBackgroundEventScript(position"), (
    "ROBOMON shelves must override inherited vanilla background text "
    "without intercepting clerk/Factory NPC interactions")
assert "MetatileBehavior_IsShopShelf(metatileBehavior)" in interaction
for shelf_type in ("IsPictureBookShelf", "IsBookShelf", "IsPokeCenterBookShelf"):
    assert f"MetatileBehavior_{shelf_type}(metatileBehavior)" in interaction
print("PASS: RoboMart and Factory shelves override vanilla background "
      "scripts while NPCs retain priority")

print("PASS: RoboMart parts and Factory comics displays have linked scripts; "
      "Factory sign windows close")

print("PASS: Mom/Factory map distinction, healing, one-time gift, and no bedroom wall-map interaction")
print("NOTE: These are static regression checks, not emulator gameplay verification.")

# The live Factory/Bag mGBA probe previously used coordinates (6,11),
# (4,10), and (9,9) in a room that is only 14x9 tiles. Its BFS could
# never reach the Mysterious Man or the healing scientist. Guard the
# *actual probe inputs* against this regression before launching mGBA.
factory_layout = next(x for x in layouts["layouts"]
                      if x["id"] == factory["layout"])
require((factory_layout["width"], factory_layout["height"]) == (14, 9),
        "Factory room geometry changed; revisit live probe routing")
factory_probe = source("tools/probe_robomon_new_game.py")
for origin, target, script_name, facing in (
    ((7, 6), (4, 5), "Etty_Factory_MysteriousMan", "Up"),
    ((4, 5), (7, 3), "Etty_Factory_Scientist", "Up"),
):
    require(f'"Etty_Factory", {origin}, [({target}, "{facing}")]' in factory_probe,
            f"Live Factory probe route {origin}->{target} missing")
    require(all(0 <= p[0] < factory_layout["width"] and
                0 <= p[1] < factory_layout["height"] for p in (origin, target)),
            f"Live Factory probe route outside map: {origin}->{target}")
    npc = next(e for e in factory["object_events"] if e["script"] == script_name)
    require((npc["x"], npc["y"]) == (target[0], target[1] - 1),
            f"Live Factory probe {target} does not face {script_name}")
require("if not free(origin):" in factory_probe,
        "Live indoor route must reject impossible starting coordinates")
# Never blindly press A through the WORLD MAP gift and reopen the same NPC:
# an extra interaction can block the planned healer/Bag route.
giver_probe = factory_probe.split('previous = snapshot("factory_man_greeting"', 1)[1].split(
    '# Interact with the Factory scientist separately:', 1)[0]
require('if not wem_textbox_open(previous):' in giver_probe and
        'giver_dialogue_closed' in giver_probe and
        'if not man_closed:' in giver_probe and
        'for n in range(12):' not in giver_probe,
        "Factory mGBA probe must stop at first closed gift dialogue")
print("PASS: Factory live mGBA probe routes stay in-bounds, face actual NPCs "
      "and do not reopen the WORLD MAP giver")
