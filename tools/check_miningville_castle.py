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
