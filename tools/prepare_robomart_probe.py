#!/usr/bin/env python3
"""Build-only ROBOMON RoboMart probe. NEVER modify the playable ROM.

A temporary title hook starts a fresh game inside the real Etty RoboMart.
A temporary on-frame map script opens the real clerk shop automatically,
so mGBA can test Buy without relying on the long story introduction.
All three modified source files exist only in this CI job checkout.
"""
from pathlib import Path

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
needle = "SetWarpDestination(MAP_GROUP(MAP_INSIDE_OF_TRUCK), MAP_NUM(MAP_INSIDE_OF_TRUCK), WARP_ID_NONE, -1, -1);"
assert source.count(needle) == 1
source = source.replace(needle, (
    "SetWarpDestination(MAP_GROUP(MAP_ETTY_ROBO_MART), "
    "MAP_NUM(MAP_ETTY_ROBO_MART), WARP_ID_NONE, 3, 4);"
), 1)
newgame.write_text(source)

mart = Path("data/maps/Etty_RoboMart/scripts.inc")
source = mart.read_text()
needle = "Etty_RoboMart_MapScripts::\n\t.byte 0"
assert source.count(needle) == 1
source = source.replace(needle, """Etty_RoboMart_MapScripts::
\tmap_script MAP_SCRIPT_ON_FRAME_TABLE, Etty_RoboMart_ProbeOnFrame
\t.byte 0

Etty_RoboMart_ProbeOnFrame:
\tmap_script_2 VAR_TEMP_1, 0, Etty_RoboMart_ProbeOpenShop
\t.2byte 0

Etty_RoboMart_ProbeOpenShop::
\tlockall
\tsetvar VAR_TEMP_1, 1
\tpokemart Etty_RoboMart_Stock
\treleaseall
\tend""", 1)
mart.write_text(source)
print("Prepared isolated RoboMart probe (real Etty map, real shop and real item icons).")
