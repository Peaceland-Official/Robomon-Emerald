#!/usr/bin/env python3
"""Prepare a disposable direct-entry Factory ROM for real mGBA NPC testing.

Only the CI checkout is modified. The normal playable ROM and approved
Factory map, NPC artwork, dialogue and WORLD MAP item are not changed.
"""
import argparse
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("--auto", action="store_true", help="CI-only: invoke the original gift body from a map script")
args = parser.parse_args()

# CI-only entry after the normal boot/save initialization, BEFORE the long
# copyright/intro movie. Hooking CB2_InitTitleScreen was too late: the intro
# runs for over 2,000 frames before scene 3, while the CI probes start after
# only 22 seconds. They could measure the intro instead of the Factory/Mart.
# Never patch the published ROM; this file is changed in disposable CI jobs.
intro = Path("src/intro.c")
source = intro.read_text()
entry = "void CB2_InitCopyrightScreenAfterBootup(void)\n{"
assert source.count(entry) == 1
source = source.replace(entry, "extern void CB2_NewGame(void);\n" + entry, 1)
needle = ("        InitHeap(gHeap, HEAP_SIZE);\n"
          "    }\n" 
          "}\n\n"
          "void CB2_InitCopyrightScreenAfterTitleScreen")
assert source.count(needle) == 1
source = source.replace(needle, (
    "        InitHeap(gHeap, HEAP_SIZE);\n"
    "        // CI ONLY: save blocks are now ready; enter the actual map.\n"
    "        SetMainCallback2(CB2_NewGame);\n"
    "    }\n" 
    "}\n\n"
    "void CB2_InitCopyrightScreenAfterTitleScreen"
), 1)
intro.write_text(source)

newgame = Path("src/new_game.c")
source = newgame.read_text()
needle = ("SetWarpDestination(MAP_GROUP(MAP_INSIDE_OF_TRUCK), "
          "MAP_NUM(MAP_INSIDE_OF_TRUCK), WARP_ID_NONE, -1, -1);")
assert source.count(needle) == 1
source = source.replace(needle, (
    "SetWarpDestination(MAP_GROUP(MAP_ETTY_FACTORY), "
    "MAP_NUM(MAP_ETTY_FACTORY), WARP_ID_NONE, 4, 5);"
), 1)
newgame.write_text(source)
if not args.auto:
    # CI-ONLY: the giver stands north of the direct-entry spawn (4,5).
    # A normal New Game resets facing to SOUTH. Facing NORTH at map load
    # removes the timing-sensitive Up input as a prerequisite for the
    # real NPC gift test; the playable game is never patched.
    overworld = Path("src/overworld.c")
    facing = overworld.read_text()
    south = "sInitialPlayerAvatarState.direction = DIR_SOUTH;"
    assert facing.count(south) == 1
    facing = facing.replace(south, "sInitialPlayerAvatarState.direction = DIR_NORTH;", 1)
    overworld.write_text(facing)
if args.auto:
    # Disposable CI checkout only. A second probe invokes the SAME real
    # WORLD MAP gift body without requiring an A-button NPC collision.
    # Comparing this result with the normal NPC probe isolates input/approach
    # failures from item/script failures; neither replaces the playable ROM.
    factory = Path("data/maps/Etty_Factory/scripts.inc")
    scripts = factory.read_text()
    transition = "\tmap_script MAP_SCRIPT_ON_TRANSITION, Etty_Factory_OnTransition\n"
    assert scripts.count(transition) == 1
    # The auto-gift frame table is gated by VAR_TEMP_1 == 0. Make its
    # initial state explicit instead of inheriting whatever a direct-entry
    # new game / map transition left in the temporary script variable.
    on_transition = "Etty_Factory_OnTransition:\n"
    assert scripts.count(on_transition) == 1
    scripts = scripts.replace(
        on_transition, on_transition + "\tsetvar VAR_TEMP_1, 0\n", 1
    )
    scripts = scripts.replace(
        transition,
        transition + "\tmap_script MAP_SCRIPT_ON_FRAME_TABLE, Etty_Factory_ProbeOnFrame\n",
        1,
    )
    entry = "Etty_Factory_MysteriousMan::\n\tlock\n\tfaceplayer\n"
    assert scripts.count(entry) == 1
    scripts = scripts.replace(
        entry,
        entry + "\tgoto Etty_Factory_ProbeGiftCore\n\n"
        "Etty_Factory_ProbeGiftCore::\n",
        1,
    )
    # The auto-trigger enters with lockall (no selected NPC), whereas the
    # ordinary giver enters with lock and exits with release. In this
    # disposable probe ONLY, every exit from the original gift flow must
    # match lockall with releaseall. Otherwise the script may finish but
    # leave player controls locked, falsely failing the Start-menu check.
    # Keep all gift/item/flag/dialogue commands exactly as in the game.
    gift_start = scripts.index("Etty_Factory_ProbeGiftCore::")
    gift_end = scripts.index("@ Bookshelves in the Factory", gift_start)
    gift_body = scripts[gift_start:gift_end]
    assert gift_body.count("\trelease\n") == 3, "Unexpected Factory gift exit structure"
    gift_body = gift_body.replace("\trelease\n", "\treleaseall\n")
    scripts = scripts[:gift_start] + gift_body + scripts[gift_end:]
    scripts += """
@ CI-ONLY: no change to the published Factory map or player-facing script.
Etty_Factory_ProbeOnFrame:
\tmap_script_2 VAR_TEMP_1, 0, Etty_Factory_ProbeGift
\t.2byte 0

Etty_Factory_ProbeGift::
\tsetvar VAR_TEMP_1, 1
\t@ CI map-script entry has no selected NPC: lockall only waits for the player.
\t@ Ordinary NPC interactions still use the original lock/faceplayer path.
\tlockall
\tgoto Etty_Factory_ProbeGiftCore
"""
    factory.write_text(scripts)
    print("Prepared CI-only Factory auto-gift core probe (no NPC interaction required).")
else:
    print("Prepared isolated real-Factory NPC gift probe at (4,5).")
