#!/usr/bin/env python3
"""Exhaustively validate the REAL ROBOMON WORLD MAP D-pad navigation table.

This parses src/field_region_map.c, the code compiled into the ROM. It checks
every starting location, every direction, expected key routes, artwork cursor
geometry, and traps/wraps. Static check only; live mGBA still required.
"""
import json
import re
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
src = (ROOT / "src/field_region_map.c").read_text()
nodes = json.loads((ROOT / "data/robomon_world_map.json").read_text())["nodes"]
assert len(nodes) == len({n["id"] for n in nodes}) == 10

match = re.search(r"enum\s*\{\s*(NODE_ETTY.*?)\};", src, re.S)
assert match, "Missing WORLD MAP node enum"
names = re.findall(r"\bNODE_[A-Z_]+\b", match.group(1))
names = [n for n in names if n != "NODE_COUNT"]
assert len(names) == len(nodes), (names, nodes)
assert names[0] == "NODE_ETTY", "Map should open with Etty selected"

def table_rows(declaration):
    assert declaration in src, f"Missing compiled table {declaration}"
    block = src.split(declaration, 1)[1].split("};", 1)[0]
    rows = re.findall(r"^\s*\{([^}]+)\}\s*,?\s*//.*$", block, re.M)
    assert len(rows) == len(names), (declaration, len(rows), len(names))
    return rows

nav_rows = table_rows("static const s8 sNavigation[NODE_COUNT][4] = {")
pos_rows = table_rows("static const u8 sCursorPos[NODE_COUNT][2] = {")
positions = {}
nav = {}
directions = ("UP", "DOWN", "LEFT", "RIGHT")
for name, row in zip(names, pos_rows):
    xy = [int(s.strip()) for s in row.split(",")]
    assert len(xy) == 2 and 0 <= xy[0] < 30 and 0 <= xy[1] < 20, (name, xy)
    positions[name] = tuple(xy)
assert len(set(positions.values())) == len(names), "Two locations share a cursor tile"

for name, row in zip(names, nav_rows):
    values = [s.strip() for s in row.split(",")]
    assert len(values) == 4, (name, values)
    assert all(v == "-1" or v in names for v in values), (name, values)
    nav[name] = dict(zip(directions, (None if v == "-1" else v for v in values)))
    assert name not in nav[name].values(), f"Self-loop at {name}"
    assert any(v is not None for v in nav[name].values()), f"Trapped node {name}"

# Important user-confirmed paths must not regress. These are D-pad directions,
# NOT teleportation; teleporting is a separate post-All-Forces unlock.
required = {
    ("NODE_ETTY", "RIGHT"): "NODE_MININGVILLE",
    ("NODE_MININGVILLE", "LEFT"): "NODE_ETTY",
    ("NODE_MININGVILLE", "DOWN"): "NODE_KRITTY",
    ("NODE_KRITTY", "RIGHT"): "NODE_SKYLANDS",
    ("NODE_SKYLANDS", "LEFT"): "NODE_KRITTY",
    ("NODE_MININGVILLE", "DOWN"): "NODE_KRITTY",
    ("NODE_KRITTY", "UP"): "NODE_MININGVILLE",
    ("NODE_SKYLANDS", "DOWN"): "NODE_CHIBI_VERSE",
    ("NODE_CHIBI_VERSE", "UP"): "NODE_SKYLANDS",
    ("NODE_RUSTY_REALM", "DOWN"): "NODE_UNDERWORLD",
    ("NODE_UNDERWORLD", "UP"): "NODE_RUSTY_REALM",
    ("NODE_FOOD_REALM", "RIGHT"): "NODE_CHIBI_VERSE",
    ("NODE_CHIBI_VERSE", "LEFT"): "NODE_FOOD_REALM",

    ("NODE_INFERNAL_DESERT", "DOWN"): "NODE_CORRUPTED_REALM",
    ("NODE_CORRUPTED_REALM", "UP"): "NODE_INFERNAL_DESERT",
    ("NODE_CORRUPTED_REALM", "LEFT"): "NODE_UNDERWORLD",
}
for (origin, direction), target in required.items():
    assert nav[origin][direction] == target, (origin, direction, target)

# Exhaustive 10x4 specification: a route to the wrong *reachable* region
# is still a bug, even if the graph is strongly connected. These are the
# current approved on-screen directional neighbors, including blocked keys.
# Teleportation is a separate All-Forces progression mechanic.
expected_neighbors = {
    "NODE_ETTY":              (None, None, None, "NODE_MININGVILLE"),
    "NODE_MININGVILLE":       (None, "NODE_KRITTY", "NODE_ETTY", None),
    "NODE_SKYLANDS":          (None, "NODE_CHIBI_VERSE", "NODE_KRITTY", None),
    "NODE_KRITTY":            ("NODE_MININGVILLE", None, None, "NODE_SKYLANDS"),
    "NODE_RUSTY_REALM":       (None, "NODE_UNDERWORLD", None, None),
    "NODE_FOOD_REALM":        (None, None, "NODE_UNDERWORLD", "NODE_CHIBI_VERSE"),
    "NODE_CHIBI_VERSE":       ("NODE_SKYLANDS", None, "NODE_FOOD_REALM", None),
    "NODE_UNDERWORLD":        ("NODE_RUSTY_REALM", "NODE_CORRUPTED_REALM", None, "NODE_FOOD_REALM"),
    "NODE_INFERNAL_DESERT":   (None, "NODE_CORRUPTED_REALM", None, None),
    "NODE_CORRUPTED_REALM":   ("NODE_INFERNAL_DESERT", None, "NODE_UNDERWORLD", None),
}
assert set(expected_neighbors) == set(names)
for origin, neighbors in expected_neighbors.items():
    assert tuple(nav[origin][direction] for direction in directions) == neighbors, (
        f"Unexpected or blocked WORLD MAP direction at {origin}: "
        f"{nav[origin]} != {neighbors}")
assert sum(target is not None for neighbors in expected_neighbors.values()
           for target in neighbors) == 18
print("PASS: all 40 WORLD MAP direction slots match the approved adjacency table.")

# The artwork manifest is the source of truth for D-pad adjacency.
# In particular, do not invent a MiningVille -> SkyLands ground road.
manifest_ids = {node["id"]: node for node in nodes}
enum_to_id = {name: name.removeprefix("NODE_").lower() for name in names}
enum_to_id["NODE_INFERNAL_DESERT"] = "eternal_desert"
assert set(enum_to_id.values()) == set(manifest_ids)
for origin, options in nav.items():
    actual = {enum_to_id[target] for target in options.values() if target is not None}
    expected = set(manifest_ids[enum_to_id[origin]]["connections"])
    assert actual == expected, (origin, actual, expected)
assert nav["NODE_MININGVILLE"]["RIGHT"] is None, (
    "MiningVille cannot connect directly to SkyLands; aerial travel must be separate")
print("PASS: compiled selector follows all ten user-approved manifest connections.")

# Cursor directions should agree with the actual approved artwork geometry.
# The approved Underworld->Corrupted Realm route follows a lower U-shaped
# path, so pressing DOWN intentionally ends at the same y coordinate.
u_turn = ("NODE_UNDERWORLD", "DOWN", "NODE_CORRUPTED_REALM")
for origin in names:
    x, y = positions[origin]
    for direction, target in nav[origin].items():
        if target is None:
            continue
        tx, ty = positions[target]
        if (origin, direction, target) == u_turn:
            assert tx > x and ty == y
        elif direction == "UP":
            assert ty < y, (origin, direction, target)
        elif direction == "DOWN":
            assert ty > y, (origin, direction, target)
        elif direction == "LEFT":
            assert tx < x, (origin, direction, target)
        elif direction == "RIGHT":
            assert tx > x, (origin, direction, target)

for start in names:
    seen = {start}
    queue = deque([start])
    while queue:
        origin = queue.popleft()
        for target in nav[origin].values():
            if target is not None and target not in seen:
                seen.add(target)
                queue.append(target)
    assert seen == set(names), (
        f"Cannot reach {sorted(set(names) - seen)} starting at {start}")
    print(f"{start}: all {len(names)} locations reachable")

# The approved WORLD MAP uses BG0 for artwork and BG1 for cursor/text.
# A prior DISPCNT reset after ShowBg hid both layers in real gameplay.
reset = "SetGpuReg(REG_OFFSET_DISPCNT, 0);"
assert src.count(reset) == 1, "WORLD MAP display reset more than once"
assert src.index(reset) < src.index("ShowBg(0);") < src.index("ShowBg(1);"), (
    "WORLD MAP backgrounds must remain visible after initialization")
print("PASS: WORLD MAP BG0/BG1 are not disabled after ShowBg.")

# If the WORLD MAP cannot allocate its handler, keep the field's existing
# VBlank callback alive. Disabling it before allocation can strand the player
# on a black/unchanging field screen when opening the key-item map.
init = src.split("void FieldInitRegionMap(MainCallback callback)\\n{", 1)[1].split("\\n}", 1)[0]
assert init.index("sMapHandler = AllocZeroed(sizeof(*sMapHandler));") < init.index("SetVBlankCallback(NULL);"), (
    "WORLD MAP allocation failure must not disable the overworld VBlank")
assert init.index("if (sMapHandler == NULL)") < init.index("SetVBlankCallback(NULL);")
print("PASS: failed WORLD MAP allocation preserves the overworld VBlank callback.")



print("PASS: all ten map locations have directional, collision-free selector "
      "graph routes from every start; no trapped nodes, self-loops or wraps.")

# The red location pin is separate from the movable yellow selector. Confirm
# that opening the map uses the player's real saved map ID and that every
# implemented ROBOMON location resolves to the appropriate node.
assert "#define LOCATION_PIN_TILE 0x1F1" in src
assert "static void DrawCurrentLocationPin(void)" in src
assert "DrawCurrentLocationPin();" in src
assert "sCursorPos[node][1] - 1" in src, "Pin must not be erased by cursor movement"
assert "LoadPalette(sLocationPinPal, BG_PLTT_ID(13)" in src
assert "RGB(31, 0, 0)" in src, "Current-location pin must be visibly red"
assert "sMapHandler->currentNode = GetCurrentWorldMapNode();" in src
assert "sMapHandler->selected = sMapHandler->currentNode >= 0" in src
assert "case MAP_ETTY:" in src and "return NODE_ETTY;" in src
# The reused Emerald Professor Birch laboratory is Professor Wem's Etty lab;
# it must not lose the current-location pin simply because its map ID is old.
etty_cases = src.split("static s8 GetCurrentWorldMapNode(void)\n{", 1)[1].split("return NODE_ETTY;", 1)[0]
assert "case MAP_LITTLEROOT_TOWN_PROFESSOR_BIRCHS_LAB:" in etty_cases, (
    "Professor Wem's lab must display Etty as the current WORLD MAP location")
assert "case MAP_MINING_VILLE_CASTLE_HALL:" in src and "return NODE_MININGVILLE;" in src
assert "default:\n        return -1;" in src, "Unknown locations must not show a false Etty pin"
assert 0x1F1 * 32 + 32 <= 0x4000, "Pin tile overflows BG1 character memory"
print("PASS: persistent red current-location pin and Etty/MiningVille saved-map routing.")


# The standard region-map renderer (used by Fly/Pokenav) also has a player
# location icon. CreateSprite retains a pointer to SpriteTemplate: a stack
# template becomes invalid once the constructor returns. Keep persistent
# templates for BOTH cursor and player icon, and guard MAX_SPRITES before
# indexing gSprites. This protects map navigation without changing artwork.
legacy = (ROOT / "src/region_map.c").read_text()
assert "static EWRAM_DATA struct SpriteTemplate sRegionMapCursorLiveTemplate;" in legacy
assert "static EWRAM_DATA struct SpriteTemplate sRegionMapPlayerIconLiveTemplate;" in legacy
assert "CreateSprite(&sRegionMapCursorLiveTemplate, 56, 72, 0)" in legacy
assert "CreateSprite(&sRegionMapPlayerIconLiveTemplate, 0, 0, 1)" in legacy
assert "CreateSprite(&template, 56, 72, 0)" not in legacy
assert "CreateSprite(&template, 0, 0, 1)" not in legacy
assert legacy.count("if (spriteId == MAX_SPRITES)") >= 2
assert legacy.count("if (GetSpriteTileStartByTag(tileTag) == 0xFFFF)") >= 2
assert legacy.count("if (IndexOfSpritePaletteTag(paletteTag) == 0xFF)") >= 2
print("PASS: standard region-map cursor and location sprites retain live templates and handle allocation failures.")
