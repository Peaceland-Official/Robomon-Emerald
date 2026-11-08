#!/usr/bin/env python3
"""Prepare a disposable direct-entry Factory ROM for real mGBA NPC testing.

Only the CI checkout is modified. The normal playable ROM and approved
Factory map, NPC artwork, dialogue and WORLD MAP item are not changed.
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
    "    // CI ONLY: enter the actual Etty Factory from a fresh save.\n"
    "    SetMainCallback2(CB2_NewGame);\n"
    "    return;\n"
), 1)
title.write_text(source)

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
print("Prepared isolated real-Factory NPC gift probe at (4,5).")
