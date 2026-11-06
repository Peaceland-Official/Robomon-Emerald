#!/usr/bin/env python3
"""Validate MiningVille Castle map wiring and guest-room placement before building."""
import json
import struct
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAPS = ROOT / "data/maps"
def load(name):
    return json.loads((MAPS / name / "map.json").read_text())

names = ["MiningVille_Castle_Hall"] + [f"MiningVille_Castle_GuestRoom{i}" for i in range(1, 5)] + [
    "MiningVille_Castle_ThroneRoom", "MiningVille_Castle_KingsBedroom", "MiningVille_Castle_Cafeteria"]
groups = json.loads((MAPS / "map_groups.json").read_text())
for name in names:
    assert name in groups["gMapGroup_IndoorLittleroot"], f"Unregistered map: {name}"
    assert (MAPS / name / "scripts.inc").is_file(), f"Missing scripts: {name}"
rooms = [load(f"MiningVille_Castle_GuestRoom{i}") for i in range(1, 5)]
assert [len(r["object_events"]) for r in rooms] == [4, 0, 2, 1]
guest_scripts = (MAPS / "MiningVille_Castle_Guests" / "scripts.inc").read_text()
for i, room in enumerate(rooms, 1):
    for j, npc in enumerate(room["object_events"], 1):
        label = f"MiningVille_GuestRoom{i}_Npc{j}"
        assert npc["script"] == label and f"{label}::" in guest_scripts
        assert npc["flag"] == "0" and npc["trainer_type"] == "TRAINER_TYPE_NONE"
assert guest_scripts.count("MSGBOX_NPC") == 7
for fragment in ["I feel like something is up", "Something about King Prower",
                 "Have you noticed how strangely", "I don't know why, but I don't",
                 "The King gives me a really", "Everyone acts like everything's",
                 "I wonder what the King is"]:
    assert fragment in guest_scripts, fragment

hall = load("MiningVille_Castle_Hall")
assert len(hall["coord_events"]) == 9
width, height = 40, 30
raw = (ROOT / "data/layouts/MiningVille_Castle_Hall/map.bin").read_bytes()
assert len(raw) == width * height * 2
tiles = struct.unpack("<" + "H" * (width * height), raw)
def open_tile(x, y):
    return 0 <= x < width and 0 <= y < height and tiles[y * width + x] == 0x3201
start = (32, 26)
assert open_tile(*start)
reachable = {start}
queue = deque([start])
while queue:
    x, y = queue.popleft()
    for point in ((x+1, y), (x-1, y), (x, y+1), (x, y-1)):
        if point not in reachable and open_tile(*point):
            reachable.add(point)
            queue.append(point)
for event in hall["coord_events"]:
    p = (event["x"], event["y"])
    assert p in reachable, f"Hallway door unreachable: {p}"

factory = load("Etty_Factory")
assert any(o["script"] == "MiningVille_Castle_PreviewGuide" for o in factory["object_events"])
script_index = (ROOT / "data/event_scripts.s").read_text()
for name in names + ["MiningVille_Castle_Guests"]:
    assert f'data/maps/{name}/scripts.inc' in script_index
print("MiningVille Castle: eight maps, connected hall, seven NPCs, and Factory preview entry verified.")


# Validate every castle event against its map bounds and script labels.
# This catches exits placed inside the northern wall of a reused room layout.
import re

layouts = {layout["id"]: layout for layout in json.loads(
    (ROOT / "data/layouts/layouts.json").read_text())["layouts"]}

def layout_tiles(map_data):
    layout = layouts[map_data["layout"]]
    width, height = layout["width"], layout["height"]
    data = (ROOT / layout["blockdata_filepath"]).read_bytes()
    assert len(data) == width * height * 2, map_data["name"]
    return width, height, struct.unpack("<" + "H" * (width * height), data)

def tile_at(map_data, x, y):
    width, height, values = layout_tiles(map_data)
    assert 0 <= x < width and 0 <= y < height, (map_data["name"], x, y)
    return values[y * width + x]

for name in names:
    map_data = load(name)
    scripts = (MAPS / name / "scripts.inc").read_text()
    for event in map_data["coord_events"]:
        assert f'{event["script"]}::' in scripts, (name, event["script"])
        assert not tile_at(map_data, event["x"], event["y"]) & 0x400, (
            name, "collision-blocked trigger", event["x"], event["y"])
    for npc in map_data["object_events"]:
        assert f'{npc["script"]}::' in scripts or f'{npc["script"]}::' in guest_scripts
        assert not tile_at(map_data, npc["x"], npc["y"]) & 0x400, (
            name, "collision-blocked NPC", npc["x"], npc["y"])

# The temporary King's Bedroom reuses the Rouse upstairs layout. Its
# original (7, 1) exit was on the upper wall rather than the walkable
# southern floor. Keep the hall landing and south exit connected.
king = load("MiningVille_Castle_KingsBedroom")
assert {(e["x"], e["y"]) for e in king["coord_events"]} == {(3, 7)}
# Different valid walkable floor metatiles may be used by this reused
# layout. Check collision rather than hard-coding one decorative tile ID.
# Exact metatile appearance is not a requirement for the doorway.
assert not tile_at(king, 3, 7) & 0x400  # Walkable south exit
assert not tile_at(king, 3, 6) & 0x400  # Walkable entry landing
hall_scripts = (MAPS / "MiningVille_Castle_Hall" / "scripts.inc").read_text()
# Regression guard for the reported guest-room re-entry loop: after leaving
# a guest room, the player must land south of the northern doorway trigger.
# Continuing to hold Down must move away from the doorway, not re-enter it.
for room_number in range(1, 5):
    exit_script = (MAPS / f"MiningVille_Castle_GuestRoom{room_number}" /
                   "scripts.inc").read_text()
    door_x = room_number * 8
    door_events = [event for event in hall["coord_events"]
                   if event["x"] == door_x and event["y"] == 6]
    assert len(door_events) == 1, ("missing hall guest door", room_number)
    assert (f"warp MAP_MINING_VILLE_CASTLE_HALL, {door_x}, 8"
            in exit_script), ("unsafe guest-room exit landing", room_number)
    assert open_tile(door_x, 8), ("blocked guest-room exit landing", room_number)
assert "warp MAP_MINING_VILLE_CASTLE_KINGS_BEDROOM, 3, 6" in hall_scripts

# Check guest accessibility from the actual entry tile while treating
# guests as obstacles. The collision-bit walkability model is a static
# approximation; mGBA must still verify metatile behaviors and dialogue.
for room in rooms:
    width, height, values = layout_tiles(room)
    blocked = {(npc["x"], npc["y"]) for npc in room["object_events"]}
    start = (8, 7)
    assert start not in blocked and not tile_at(room, *start) & 0x400
    seen = {start}
    queue = deque([start])
    while queue:
        x, y = queue.popleft()
        for point in ((x+1, y), (x-1, y), (x, y+1), (x, y-1)):
            a, b = point
            if (0 <= a < width and 0 <= b < height and point not in seen
                    and point not in blocked and not values[b * width + a] & 0x400):
                seen.add(point)
                queue.append(point)
    for npc in room["object_events"]:
        x, y = npc["x"], npc["y"]
        assert any(point in seen for point in (
            (x+1, y), (x-1, y), (x, y+1), (x, y-1))), (
                room["name"], "guest cannot be approached", x, y)

# Match the seven approved guest lines exactly, not merely by fragments.
approved = {
    "MiningVille_GuestRoom1_Text1": "I feel like something is up with the King...",
    "MiningVille_GuestRoom1_Text2": "Something about King Prower doesn't seem right.",
    "MiningVille_GuestRoom1_Text3": "Have you noticed how strangely the King behaves?",
    "MiningVille_GuestRoom1_Text4": "I don't know why, but I don't trust that King.",
    "MiningVille_GuestRoom3_Text1": "The King gives me a really bad feeling...",
    "MiningVille_GuestRoom3_Text2": "Everyone acts like everything's normal around here. Weird...",
    "MiningVille_GuestRoom4_Text1": "I wonder what the King is really like...",
}
for label, expected in approved.items():
    match = re.search(r"(?m)^" + re.escape(label)
                      + r":\n((?:[ \t]+\.string [^\n]+\n?)+)", guest_scripts)
    assert match, f"Missing guest dialogue: {label}"
    pieces = re.findall(r'\.string "([^"]*)"', match.group(1))
    actual = "".join(pieces).replace("\\n", " ").replace("\\p", " ").rstrip("$")
    assert actual == expected, (label, actual, expected)
assert not re.search(r"\b(giveitem|setflag|trainerbattle|wildbattle|setvar)\b",
                     guest_scripts), "Guests must remain ambient dialogue only"
print("MiningVille Castle: walkable King's Bedroom exit, NPC approach routes, event coordinates and exact approved guest text checked.")
