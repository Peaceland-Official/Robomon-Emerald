#!/usr/bin/env python3
"""Regression-check Mom's actual walk to the user-approved kitchen tile.

Reads the shipped map binary (not a drawn mockup), map object coordinates,
and the actual movement sequence in Etty_PlayerHouse_1F/scripts.inc.
This is a static collision check, NOT a substitute for mGBA playback.
"""
import json
import re
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
map_path = ROOT / "data/maps/Etty_PlayerHouse_1F/map.json"
layout_path = ROOT / "data/layouts/LittlerootTown_BrendansHouse_1F/map.bin"
script_path = ROOT / "data/maps/Etty_PlayerHouse_1F/scripts.inc"
map_data = json.loads(map_path.read_text())
script = script_path.read_text()
width, height = 11, 9
raw = layout_path.read_bytes()
assert len(raw) == width * height * 2, "Unexpected house layout dimensions"

def tile(x, y):
    assert 0 <= x < width and 0 <= y < height, (x, y)
    return struct.unpack_from("<H", raw, 2 * (y * width + x))[0]

mom = next(obj for obj in map_data["object_events"]
           if obj.get("local_id") == "LOCALID_ETTY_MOM")
start = (mom["x"], mom["y"])
target = (2, 3)
assert start == (2, 6), f"Mom spawn changed: {start}"
assert tile(2, 4) & 0xC00, "Expected the TV/furniture at (2,4) to block movement"
offsets = {"walk_up": (0, -1), "walk_down": (0, 1),
           "walk_left": (-1, 0), "walk_right": (1, 0)}
# Mom can be approached from three accessible sides. The original left-first
# path is blocked by the PLAYER when they stand at (1,6) to speak to her.
# That approach must use the north-first alternative.
routes = {
    "Etty_PlayerHouse_1F_MomWalkToKitchen": (
        ["walk_left", "walk_up", "walk_up", "walk_up", "walk_right"],
        {(2, 5), (2, 7)}),
    "Etty_PlayerHouse_1F_MomWalkToKitchenNorthFirst": (
        ["walk_up", "walk_left", "walk_up", "walk_up", "walk_right"],
        {(1, 6)}),
}
for label, (expected_steps, player_positions) in routes.items():
    marker = label + ":"
    assert marker in script, f"Missing {label}"
    movement = script.split(marker, 1)[1].split("step_end", 1)[0]
    steps = re.findall(r"^\\s*(walk_(?:up|down|left|right))\\s*$", movement, re.M)
    assert steps == expected_steps, (label, steps)
    for player_pos in player_positions:
        x, y = start
        for step in steps:
            dx, dy = offsets[step]
            x, y = x + dx, y + dy
            assert tile(x, y) & 0xC00 == 0, (
                f"{label}: {step} hits blocked tile at {(x, y)}")
            assert (x, y) != player_pos, (
                f"{label}: {step} walks into player at {player_pos}")
        assert (x, y) == target, (label, x, y)
assert "specialvar VAR_RESULT, GetPlayerFacingDirection" in script
assert "goto_if_eq VAR_RESULT, DIR_EAST, Etty_PlayerHouse_1F_MomWalkNorthFirst" in script
assert "applymovement LOCALID_ETTY_MOM, Etty_PlayerHouse_1F_MomWalkToKitchenNorthFirst" in script
assert "applymovement LOCALID_ETTY_MOM, Etty_PlayerHouse_1F_MomWalkToKitchen" in script
assert "waitmovement 0" in script
assert script.count("setobjectxyperm LOCALID_ETTY_MOM, 2, 3") == 2
assert script.count("setobjectmovementtype LOCALID_ETTY_MOM, MOVEMENT_TYPE_FACE_UP") == 2
assert "goto_if_ge VAR_LITTLEROOT_INTRO_STATE, 8, Etty_PlayerHouse_1F_MomAtKitchen" in script
assert "This chicken I'm cooking?" in script
assert "It smells sooooo good!" in script
print(f"PASS: Mom walks from {start} to {target} without crossing the TV or "
      "the player on any accessible interaction side; kitchen pose persists.")
