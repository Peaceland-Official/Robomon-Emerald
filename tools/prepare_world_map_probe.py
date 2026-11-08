#!/usr/bin/env python3
"""Temporarily hook title screen into existing WORLD MAP for isolated CI probe."""
from pathlib import Path

path = Path("src/title_screen.c")
source = path.read_text()
needle = "void CB2_InitTitleScreen(void)\n{"
assert source.count(needle) == 1, "Title screen entry point changed"
replacement = (
    "extern void FieldInitRegionMap(MainCallback callback);\n"
    "static bool8 sCIWorldMapShown = FALSE;\n"
    "void CB2_InitTitleScreen(void)\n"
    "{\n"
    "    if (!sCIWorldMapShown)\n"
    "    {\n"
    "        sCIWorldMapShown = TRUE;\\n"
    "        // Simulate the saved Etty location for the current-position pin.\\n"
    "        gSaveBlock1Ptr->location.mapGroup = MAP_GROUP(MAP_ETTY);\\n"
    "        gSaveBlock1Ptr->location.mapNum = MAP_NUM(MAP_ETTY);\\n"
    "        FieldInitRegionMap(CB2_InitTitleScreen);\\n"
    "        return;\n"
    "    }\n"
)
path.write_text(source.replace(needle, replacement, 1))
