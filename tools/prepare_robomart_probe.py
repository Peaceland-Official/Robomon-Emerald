#!/usr/bin/env python3
"""Build-only ROBOMON RoboMart probe. NEVER modify the playable ROM.

A temporary title hook starts a fresh game inside the real Etty RoboMart.
A temporary on-frame map script opens the real clerk shop automatically,
so mGBA can test Buy without relying on the long story introduction.
All three modified source files exist only in this CI job checkout.
"""
from pathlib import Path

title = Path("src/title_screen.c")
source = title.read_text()
needle = "void CB2_InitTitleScreen(void)\n{"
assert source.count(needle) == 1
source = source.replace(needle, (
    "extern void CB2_NewGame(void);\n"
    "void CB2_InitTitleScreen(void)\n"
    "{\n"
    "    // CI ONLY: bypass the introduction for a real shop UI test.\n"
    "    SetMainCallback2(CB2_NewGame);\n"
    "    return;\n"
), 1)
title.write_text(source)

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
