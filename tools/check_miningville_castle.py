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
assert len(hall["warp_events"]) == 6
assert [event["script"] for event in hall["coord_events"]] == ["MiningVille_Castle_ExitToFactory"]
hall_width, hall_height = 40, 30
raw = (ROOT / "data/layouts/MiningVille_Castle_Hall/map.bin").read_bytes()
assert len(raw) == hall_width * hall_height * 2
tiles = struct.unpack("<" + "H" * (hall_width * hall_height), raw)
def open_tile(x, y):
    return 0 <= x < hall_width and 0 <= y < hall_height and not tiles[y * hall_width + x] & 0x400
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
for event in hall["warp_events"]:
    p = (event["x"], event["y"])
    assert p in reachable, f"Hallway door unreachable: {p}"
    assert tiles[p[1] * hall_width + p[0]] == 0x32C7, (p, "missing door threshold")
    assert tiles[(p[1] - 1) * hall_width + p[0]] == 0x06C6, (p, "missing door surround")
door_tiles = {(door["x"], door["y"]) for door in hall["warp_events"]}
for y, columns in ((6, range(40)), (15, (*range(10, 20), *range(23, 31)))):
    for x in columns:
        if (x, y) not in door_tiles:
            assert tiles[y * hall_width + x] == 0x06C5, (x, y, "gap in wall face")
        else:
            assert open_tile(x, y + 1), (x, y, "blocked approach in front of door")
assert (17, 15) not in door_tiles
assert tiles[14 * hall_width + 17] == 0x06C4
assert tiles[15 * hall_width + 17] == 0x06C5
assert tiles[23 * hall_width + 8] == 0x36C7
assert (8, 24) in reachable, "The basement door must be approachable from below"
assert any(event["script"] == "MiningVille_Castle_BasementLocked"
           and (event["x"], event["y"]) == (8, 23) for event in hall["bg_events"])

factory = load("Etty_Factory")
# The temporary preview guide has been removed from the Factory by request.
# Never require or restore it: the Factory must remain a healing centre
# with the Mysterious Man's one-time WORLD MAP gift.
factory_scripts = {obj["script"] for obj in factory["object_events"]}
assert "MiningVille_Castle_PreviewGuide" not in factory_scripts, (
    "Removed castle preview NPC unexpectedly returned to Etty Factory")
assert {"Etty_Factory_Scientist", "Etty_Factory_MysteriousMan"} <= factory_scripts, (
    "Factory healer or WORLD MAP giver is missing")
script_index = (ROOT / "data/event_scripts.s").read_text()
for name in names + ["MiningVille_Castle_Guests"]:
    assert f'data/maps/{name}/scripts.inc' in script_index
print("MiningVille Castle: eight maps, connected hall, seven NPCs, and Factory healer/WORLD MAP NPCs preserved; preview guide absent.")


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
        assert (npc["script"] == "0x0" or f'{npc["script"]}::' in scripts
                or f'{npc["script"]}::' in guest_scripts)
        assert not tile_at(map_data, npc["x"], npc["y"]) & 0x400, (
            name, "collision-blocked NPC", npc["x"], npc["y"])

# The royal suite has its own layout. Old save positions are safe floor.
king = load("MiningVille_Castle_KingsBedroom")
assert king["layout"] == "LAYOUT_MININGVILLE_CASTLE_KINGS_BEDROOM"
assert {(e["x"], e["y"]) for e in king["coord_events"]} == {(7, 10), (8, 10)}
assert not tile_at(king, 3, 6) & 0x400
assert not tile_at(king, 3, 7) & 0x400
assert all(tile_at(king, x, y) & 0x400 for y in (0, 1) for x in range(15))
hall_scripts = (MAPS / "MiningVille_Castle_Hall" / "scripts.inc").read_text()
# The one-off castle preview/tour guide was removed by request. Keep its
# obsolete yes/no warp script out of the playable story as well as the map.
assert "MiningVille_Castle_PreviewGuide" not in hall_scripts
assert "MiningVille_Castle_PreviewText" not in hall_scripts
assert all(event.get("script") != "MiningVille_Castle_PreviewGuide"
           for event in hall["object_events"]), "Removed castle tour guide returned"
# Castle's return portal must land on a real, accessible Factory floor tile.
# The previous (7,9) destination was outside the 14x9 healing centre.
# Keep the return away from the Factory's walk-on door warps at y=8.
factory_width, factory_height, _ = layout_tiles(factory)
assert 0 <= 7 < factory_width and 0 <= 7 < factory_height
assert not tile_at(factory, 7, 7) & 0x400, "Castle return blocked in Factory"
assert (7, 7) not in {(w["x"], w["y"]) for w in factory["warp_events"]}, (
    "Castle return must not immediately trigger Factory's outdoor exit")
castle_return = re.search(
    r"(?ms)^MiningVille_Castle_ExitToFactory::\s*\n(.*?)(?=^[A-Za-z_][A-Za-z_0-9]*::|\Z)",
    hall_scripts)
assert castle_return is not None, "Castle return script missing"
gate = castle_return.group(1)
assert "MiningVille_Castle_ExitDenied:\n    end" in gate
exit_guard = next(npc for npc in hall["object_events"] if npc["script"] == "MiningVille_Castle_ExitGuard")
exit_threshold = hall["coord_events"][0]
assert (exit_guard["x"], exit_guard["y"]) == (exit_threshold["x"], exit_threshold["y"])
assert (exit_guard["x"], exit_guard["y"]) not in {(warp["x"], warp["y"]) for warp in hall["warp_events"]}
assert exit_guard["flag"] == "FLAG_HIDE_MININGVILLE_EXIT_GUARD"
guard_visibility = hall_scripts.split("MiningVille_Castle_UpdateExitGuard:", 1)[1].split("MiningVille_Castle_GuardEscort:", 1)[0]
assert "goto_if_unset FLAG_MININGVILLE_ARRIVED_BY_BOAT, MiningVille_Castle_HideExitGuard" in guard_visibility
assert "goto_if_set FLAG_MININGVILLE_PEOPLE_FREED, MiningVille_Castle_HideExitGuard" in guard_visibility
assert "clearflag FLAG_HIDE_MININGVILLE_EXIT_GUARD" in guard_visibility
assert "setflag FLAG_HIDE_MININGVILLE_EXIT_GUARD" in guard_visibility
assert '    .string "Stay for longer, will ya!$"' in hall_scripts
assert "msgbox" not in gate
assert "warp " not in gate, "Boat arrivals must not escape before freeing MiningVille"
return_warp = re.search(
    r"(?ms)^MiningVille_Castle_ExitToFactory_DoWarp::\s*\n(.*?)(?=^[A-Za-z_][A-Za-z_0-9]*::|\Z)",
    hall_scripts)
assert return_warp is not None, "Conditional castle return destination missing"
assert re.search(r"(?m)^\s*warp MAP_ETTY_FACTORY, 7, 7\s*$",
                 return_warp.group(1)), "Legacy preview return must land at (7,7)"
liberation_gate = gate.index("goto_if_unset FLAG_MININGVILLE_PEOPLE_FREED, MiningVille_Castle_ExitDenied")
for flag in ("FLAG_MININGVILLE_JADEN_BOARDS_GIVEN", "FLAG_MININGVILLE_JADEN_GIFT_DEFERRED"):
    assert liberation_gate < gate.index(f"goto_if_set {flag}, MiningVille_Castle_ReturnToEttyDock")
assert "MiningVille_Castle_ReturnToEttyDock::\n    lockall\n    warp MAP_ETTY, 89, 21" in hall_scripts
assert not tile_at(load("Etty"), 89, 21) & 0x400, "Etty dock return landing is blocked"
flags = (ROOT / "include/constants/flags.h").read_text()
assert "#define FLAG_MININGVILLE_ARRIVED_BY_BOAT      0x1DF" in flags
assert "#define FLAG_MININGVILLE_PEOPLE_FREED         0x1E0" in flags
# Only the future, approved dock/boat arrival may set the first flag, and
# only a completed rescue may set the second. Neither is granted on castle entry.
assert "setflag FLAG_MININGVILLE_ARRIVED_BY_BOAT" not in hall_scripts
assert "setflag FLAG_MININGVILLE_PEOPLE_FREED" not in hall_scripts
print("PASS: boat arrivals cannot leave MiningVille Castle before a real rescue; legacy preview exit remains available.")
# Regression guard for the reported guest-room re-entry loop: after leaving
# a guest room, the player must land south of the northern doorway trigger.
# Continuing to hold Down must move away from the doorway, not re-enter it.
for room_number in range(1, 5):
    exit_script = (MAPS / f"MiningVille_Castle_GuestRoom{room_number}" /
                   "scripts.inc").read_text()
    door_x = room_number * 8
    door_events = [event for event in hall["warp_events"]
                   if event["x"] == door_x and event["y"] == 6]
    assert len(door_events) == 1, ("missing hall guest door", room_number)
    assert (f"warp MAP_MINING_VILLE_CASTLE_HALL, {door_x}, 8"
            in exit_script), ("unsafe guest-room exit landing", room_number)
    assert open_tile(door_x, 8), ("blocked guest-room exit landing", room_number)
assert "warp MAP_MINING_VILLE_CASTLE_GUEST_ROOM2, 8, 7" in hall_scripts
guard = next(npc for npc in hall["object_events"] if npc.get("local_id") == "LOCALID_MININGVILLE_GUARD")
assert (guard["x"], guard["y"]) == (32, 25)
assert guard["flag"] == "FLAG_MININGVILLE_GUARD_ESCORTED"
for label, origin, destination in (
    ("GuardLead", (guard["x"], guard["y"]), (16, 6)),
    ("FollowGuard", (32, 26), (16, 7)),
):
    movement = hall_scripts.split(f"MiningVille_Castle_{label}:\n", 1)[1].split("    step_end", 1)[0]
    assert movement.strip()
    x, y = origin
    for command in movement.split():
        dx, dy = {"walk_up": (0, -1), "walk_left": (-1, 0)}[command]
        x, y = x + dx, y + dy
        assert open_tile(x, y), (label, "escort crosses a blocked tile", x, y)
    assert (x, y) == destination
assert "goto_if_set FLAG_MININGVILLE_GUARD_ESCORTED" in hall_scripts
escort = hall_scripts.split("MiningVille_Castle_GuardEscort:", 1)[1].split(
    "MiningVille_Castle_GuardEscortEnd:", 1)[0]
assert escort.index("MiningVille_Castle_FollowGuard") < escort.index(
    "waitmovement LOCALID_PLAYER", escort.index("MiningVille_Castle_FollowGuard")) < escort.index(
    "setflag FLAG_MININGVILLE_GUARD_ESCORTED")
assert "applymovement LOCALID_PLAYER, MiningVille_Castle_EnterGuestRoom" in escort
assert "MiningVille_Castle_EnterGuestRoom:\n    walk_up\n    step_end" in hall_scripts
assert hall_scripts.index("setflag FLAG_MININGVILLE_GUARD_ESCORTED") < hall_scripts.index(
    "warp MAP_MINING_VILLE_CASTLE_GUEST_ROOM2, 8, 7")


# Check guest accessibility from the actual entry tile while treating
# guests as obstacles. The collision-bit walkability model is a static
# approximation; mGBA must still verify metatile behaviors and dialogue.
for room_number, room in enumerate(rooms, 1):
    width, height, values = layout_tiles(room)
    assert room["layout"] == f"LAYOUT_MININGVILLE_CASTLE_GUEST_ROOM{room_number}"
    assert layouts[room["layout"]]["secondary_tileset"] == "gTileset_MiningVilleGuest"
    assert len(room["warp_events"]) == 1 and room["warp_events"][0]["dest_map"] == hall["id"]
    assert all(event["y"] == height - 1 for event in room["coord_events"])
    assert tile_at(room, 8, 2) == 0x3201, "Former upstairs threshold must be ordinary floor"
    assert all(tile_at(room, x, y) & 0x400 for y in (0, 1) for x in range(width))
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


# Verify reciprocal travel for EVERY accessible room, not just the four
# guest-room return warps. This is source/layout evidence only; real mGBA
# still needs to exercise each door and confirm the engine's metatile rules.
castle_routes = {
    "MiningVille_Castle_GuestRoom1": ((8, 7), (8, 8), (8, 8)),
    "MiningVille_Castle_GuestRoom2": ((8, 7), (8, 8), (16, 8)),
    "MiningVille_Castle_GuestRoom3": ((8, 7), (8, 8), (24, 8)),
    "MiningVille_Castle_GuestRoom4": ((8, 7), (8, 8), (32, 8)),
    "MiningVille_Castle_ThroneRoom": ((6, 11), (6, 12), (12, 16)),
    "MiningVille_Castle_Cafeteria": ((5, 7), (5, 8), (26, 16)),
}
hall_triggers = {(e["x"], e["y"]) for e in hall["coord_events"] + hall["warp_events"]}
for name, (entry, exit_tile, hall_landing) in castle_routes.items():
    room = load(name)
    hall_index, door = next((i, door) for i, door in enumerate(hall["warp_events"])
                            if door["dest_map"] == room["id"])
    arrival = room["warp_events"][int(door["dest_warp_id"])]
    assert (arrival["x"], arrival["y"]) == entry, (name, "wrong arrival tile")
    assert arrival["dest_map"] == hall["id"] and int(arrival["dest_warp_id"]) == hall_index
    width, height, cells = layout_tiles(room)
    occupied = {(npc["x"], npc["y"]) for npc in room["object_events"]}

    def passable(point):
        x, y = point
        return (0 <= x < width and 0 <= y < height
                and not cells[y * width + x] & 0x400
                and point not in occupied)

    assert passable(entry), (name, "entry blocked", entry)
    visited = {entry}
    pending = deque([entry])
    while pending:
        x, y = pending.popleft()
        for point in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if point not in visited and passable(point):
                visited.add(point)
                pending.append(point)
    exits = {(e["x"], e["y"]) for e in room["coord_events"]}
    assert exit_tile in exits, (name, "expected exit trigger missing", exit_tile)
    assert exits <= visited, (name, "exit unreachable from entry", exits - visited)
    scripts = (MAPS / name / "scripts.inc").read_text()
    expected_warp = (f"warp MAP_MINING_VILLE_CASTLE_HALL, "
                     f"{hall_landing[0]}, {hall_landing[1]}")
    assert expected_warp in scripts, (name, "return destination changed")
    assert hall_landing not in hall_triggers, (
        name, "return lands on another door trigger", hall_landing)
    assert open_tile(*hall_landing), (
        name, "return lands on blocked hall tile", hall_landing)

# King Prower must be reachable from the carpet in front of the throne.
throne = load("MiningVille_Castle_ThroneRoom")
assert len(throne["object_events"]) == 1
assert not king["warp_events"]
[bedroom_entrance] = [event for event in throne["coord_events"]
                      if event["script"] == "MiningVille_Castle_ThroneEnterBedroom"]
assert (bedroom_entrance["x"], bedroom_entrance["y"]) == (12, 8)
assert all(not tile_at(throne, x, 8) & 0x400 for x in range(6, 13))
assert not tile_at(king, 7, 9) & 0x400
assert "warp MAP_MINING_VILLE_CASTLE_KINGS_BEDROOM, 7, 9" in (
    MAPS / "MiningVille_Castle_ThroneRoom/scripts.inc").read_text()
assert "warp MAP_MINING_VILLE_CASTLE_THRONE_ROOM, 11, 8" in (
    MAPS / "MiningVille_Castle_KingsBedroom/scripts.inc").read_text()
prower = throne["object_events"][0]
assert prower["script"] == "MiningVille_Castle_Prower"
throne_scripts = (MAPS / "MiningVille_Castle_ThroneRoom/scripts.inc").read_text()
assert "goto_if_set FLAG_MININGVILLE_PROWER_GREETED, MiningVille_Castle_ProwerRepeat" in throne_scripts
assert throne_scripts.index("msgbox MiningVille_Castle_ProwerText") < throne_scripts.index("setflag FLAG_MININGVILLE_PROWER_GREETED")
assert '    .string "Enjoying your stay?$"' in throne_scripts
assert prower["graphics_id"] == "OBJ_EVENT_GFX_PROWER_SEATED"
assert throne["layout"] == "LAYOUT_MININGVILLE_CASTLE_THRONE_ROOM"
assert layouts[throne["layout"]]["secondary_tileset"] == "gTileset_MiningVilleThrone"
for y in range(5, 12):
    assert [tile_at(throne, x, y) for x in range(5, 8)] == [0x3205, 0x3204, 0x3206]
prower_tile = (prower["x"], prower["y"])
# Recompute from the throne entrance while treating Prower as an obstacle.
width, height, cells = layout_tiles(throne)
def throne_passable(point):
    x, y = point
    return (0 <= x < width and 0 <= y < height
            and not cells[y * width + x] & 0x400
            and point != prower_tile)
visited = {(6, 11)}
pending = deque(visited)
while pending:
    x, y = pending.popleft()
    for point in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
        if point not in visited and throne_passable(point):
            visited.add(point)
            pending.append(point)
assert any((prower_tile[0] + dx, prower_tile[1] + dy) in visited
           for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))), (
               "King Prower cannot be approached for dialogue")
throne_scripts = (MAPS / "MiningVille_Castle_ThroneRoom" / "scripts.inc").read_text()
assert "Just.. not the basement :)$" in throne_scripts
# The door unlocks only after reading the anonymous note.
basement_gate, basement_entry = hall_scripts.split("MiningVille_Castle_BasementLocked::", 1)[1].split(
    "MiningVille_Castle_BasementEnter:", 1)
assert "goto_if_set FLAG_MININGVILLE_CAFETERIA_NOTE_READ, MiningVille_Castle_BasementEnter" in basement_gate
assert "msgbox MiningVille_Castle_BasementLockedText, MSGBOX_SIGN" in basement_gate
assert "closemessage" in basement_gate and "warp " not in basement_gate
assert "warp MAP_MINING_VILLE_CASTLE_BASEMENT, 6, 8" in basement_entry
cafeteria = load("MiningVille_Castle_Cafeteria")
assert cafeteria["layout"] == "LAYOUT_MININGVILLE_CASTLE_CAFETERIA"
assert all(tile_at(cafeteria, x, y) == wall
           for y, wall in ((0, 0x0615), (1, 0x061D)) for x in range(1, 4)), (
    "The former staircase and its frame must be solid wall")
assert len(cafeteria["warp_events"]) == 1 and cafeteria["warp_events"][0]["dest_map"] == hall["id"]
[note] = cafeteria["bg_events"]
assert (note["x"], note["y"], note["elevation"]) == (8, 4, 0)
assert note["script"] == "MiningVille_Castle_SecretNote"
assert tile_at(cafeteria, 8, 4) & 0x400, "The note should be on the table"
# Walk from the entrance up the central aisle, then right to face the note.
assert all(not tile_at(cafeteria, x, y) & 0x400
           for x, y in [(5, y) for y in range(3, 8)] + [(x, 3) for x in range(6, 9)])
cafeteria_scripts = (MAPS / "MiningVille_Castle_Cafeteria/scripts.inc").read_text()
assert '    .string "THE BASEMENT. THE DOOR.\\n"\n    .string "HELP US.$"' in cafeteria_scripts
assert cafeteria_scripts.index("msgbox MiningVille_Castle_SecretNoteText") < cafeteria_scripts.index(
    "setflag FLAG_MININGVILLE_CAFETERIA_NOTE_READ")

arrival = load("MiningVille_Arrival")
basement = load("MiningVille_Castle_Basement")
dungeon = load("MiningVille_Dungeon")
for name, map_data in (("Arrival", arrival), ("Castle_Basement", basement), ("Dungeon", dungeon)):
    assert f'data/maps/MiningVille_{name}/scripts.inc' in script_index
    for event in map_data["coord_events"] + map_data["warp_events"] + map_data["object_events"]:
        assert not tile_at(map_data, event["x"], event["y"]) & 0x400

# The basement has one door into the dungeon. The walkable return landing
# below it is a warp destination on an ordinary floor tile.
assert len(basement["warp_events"]) == 2
door, landing = basement["warp_events"]
assert door["dest_map"] == dungeon["id"]
assert tile_at(basement, door["x"], door["y"]) == 0x32C7
assert tile_at(basement, landing["x"], landing["y"]) == 0x3201
assert len(basement["coord_events"]) == 1
assert basement["coord_events"][0]["script"] == "MiningVille_Basement_StairsUp"
assert [event["dest_map"] for event in dungeon["warp_events"]] == [basement["id"]] * 2
assert all(event["dest_warp_id"] == "1" for event in dungeon["warp_events"])
assert tile_at(dungeon, 7, 11) == 0x323F
arrival_scripts = (MAPS / "MiningVille_Arrival/scripts.inc").read_text()
assert arrival["object_events"][0]["graphics_id"] == "OBJ_EVENT_GFX_MAN_4"
assert "Oh hey! A guest!" in arrival_scripts
assert "(Whispers) We need your help!" in arrival_scripts
assert "Come inside! Enjoy your stay!" in arrival_scripts
movement = arrival_scripts.split("MiningVille_Arrival_JuswerRuns:", 1)[1].split("step_end", 1)[0]
x, y = arrival["object_events"][0]["x"], arrival["object_events"][0]["y"]
for action in movement.split():
    if action == "walk_faster_up":
        y -= 1
    elif action == "walk_faster_right":
        x += 1
    else:
        continue
    assert not tile_at(arrival, x, y) & 0x400, (x, y, "Juswer's run crosses a wall")
entrance = arrival["coord_events"][0]
assert (x, y) == (entrance["x"], entrance["y"])
assert tile_at(arrival, x, y) == 0x32C7
escort = (MAPS / "MiningVille_Castle_Hall/scripts.inc").read_text().split("MiningVille_Castle_GuardEscort:", 1)[1]
assert escort.index("msgbox MiningVille_Castle_GuardWelcome") < escort.index("applymovement LOCALID_MININGVILLE_GUARD")
assert "warp MAP_MINING_VILLE_CASTLE_HALL, 32, 26" in arrival_scripts
print("PASS: Juswer's arrival route, anonymous note, and single basement door into the dungeon.")

# Jaden's approved post-rescue gift is 2 Normal Oil + 40 Roboboards.
# The two independent flags prevent duplicating the first item when
# the Bag is full for the second; no new character artwork is created.
jaden_npcs = [npc for npc in hall["object_events"]
              if npc["script"] == "MiningVille_Castle_Jaden"]
assert len(jaden_npcs) == 1, "Jaden must have exactly one post-rescue NPC"
jaden = jaden_npcs[0]
assert (jaden["x"], jaden["y"]) == (exit_threshold["x"], exit_threshold["y"])
assert open_tile(jaden["x"], jaden["y"]) and open_tile(31, 26)
assert "setobjectxyperm LOCALID_MININGVILLE_JADEN, 31, 26" in hall_scripts
assert jaden["flag"] == "FLAG_HIDE_MININGVILLE_JADEN"
assert "goto_if_unset FLAG_MININGVILLE_PEOPLE_FREED, MiningVille_Castle_HideJaden" in hall_scripts
assert "clearflag FLAG_HIDE_MININGVILLE_JADEN" in hall_scripts
jaden_script = hall_scripts.split("MiningVille_Castle_Jaden::", 1)[1].split(
    "MiningVille_Castle_JadenOffer:", 1)[0]
assert "additem ITEM_POTION, 2" in jaden_script
assert "additem ITEM_POKE_BALL, 40" in jaden_script
assert jaden_script.index("setflag FLAG_MININGVILLE_JADEN_OIL_GIVEN") < jaden_script.index(
    "additem ITEM_POKE_BALL, 40")
assert jaden_script.index("goto_if_set FLAG_MININGVILLE_JADEN_OIL_GIVEN") < jaden_script.index(
    "additem ITEM_POTION, 2")
assert jaden_script.count("goto_if_eq VAR_RESULT, FALSE, MiningVille_Castle_JadenBagFull") == 2
assert "setflag FLAG_MININGVILLE_JADEN_BOARDS_GIVEN" in jaden_script
leave_script = jaden_script.split("MiningVille_Castle_JadenLeave:", 1)[1].split(
    "MiningVille_Castle_JadenBagFull:", 1)[0]
assert leave_script.index("fadescreen FADE_TO_BLACK") < leave_script.index(
    "removeobject LOCALID_MININGVILLE_JADEN") < leave_script.index("fadescreen FADE_FROM_BLACK")
assert "setflag FLAG_HIDE_MININGVILLE_JADEN" in leave_script
assert "goto_if_set FLAG_MININGVILLE_JADEN_BOARDS_GIVEN, MiningVille_Castle_HideJaden" in hall_scripts
assert "setflag FLAG_MININGVILLE_PEOPLE_FREED" not in hall_scripts, (
    "Jaden must not fake completion of the rescue")
assert "#define FLAG_MININGVILLE_JADEN_OIL_GIVEN     0x1E1" in flags
assert "#define FLAG_HIDE_MININGVILLE_JADEN          0x1E2" in flags
assert "#define FLAG_MININGVILLE_JADEN_BOARDS_GIVEN  0x1E3" in flags
print("PASS: Jaden is hidden until rescue and awards each supply only once, even with a full Bag.")

# Boat repairman returns after liberation, independent of Jaden’s gift.
# Reuse Emerald's existing sailor graphic; no new character artwork.
boat_npcs = [npc for npc in hall["object_events"]
             if npc["script"] == "MiningVille_Castle_BoatManHero"]
assert len(boat_npcs) == 1
boat = boat_npcs[0]
assert (boat["x"], boat["y"]) == (29, 26) and open_tile(29, 26)
# Keep both NPCs at distinct, independently approachable positions.
jaden_approaches = {
    (jaden["x"] - 1, jaden["y"]),
    (jaden["x"] + 1, jaden["y"]),
    (jaden["x"], jaden["y"] - 1),
    (jaden["x"], jaden["y"] + 1),
}
assert (boat["x"], boat["y"]) not in jaden_approaches, (
    "Boat man spawns on player's possible Jaden-interaction tile")
assert (boat["x"], boat["y"]) != (jaden["x"], jaden["y"])
# With both NPCs present, the repairman must still be approachable from
# the castle entry without crossing an occupied tile.
occupied = {(boat["x"], boat["y"]), (jaden["x"], jaden["y"])}
seen = {(32, 26)}
pending = deque([(32, 26)])
while pending:
    x, y = pending.popleft()
    for point in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
        if point not in seen and point not in occupied and open_tile(*point):
            seen.add(point)
            pending.append(point)
assert any(point in seen for point in (
    (boat["x"] + 1, boat["y"]), (boat["x"] - 1, boat["y"]),
    (boat["x"], boat["y"] + 1), (boat["x"], boat["y"] - 1)
)), "Returning boat man cannot be approached after liberation"
assert boat["local_id"] == "LOCALID_MININGVILLE_BOAT_MAN"
assert boat["graphics_id"] == "OBJ_EVENT_GFX_SAILOR"
assert boat["flag"] == "FLAG_HIDE_MININGVILLE_BOAT_MAN"
assert "#define FLAG_HIDE_MININGVILLE_BOAT_MAN        0x1DA" in flags
assert "goto_if_unset FLAG_MININGVILLE_PEOPLE_FREED, MiningVille_Castle_HideBoatMan" in hall_scripts
assert "setflag FLAG_HIDE_MININGVILLE_BOAT_MAN" in hall_scripts
assert "clearflag FLAG_HIDE_MININGVILLE_BOAT_MAN" in hall_scripts
assert "FLAG_HIDE_MININGVILLE_BOAT_MAN" not in jaden_script
assert '    .string "Boatman: YOU’RE SUCH A HERO!$"' in hall_scripts
boat_routes = hall_scripts.split("MiningVille_Castle_BoatManHero::", 1)[1].split(
    "MiningVille_Castle_KrittyOffer:", 1)[0]
assert "MULTI_MININGVILLE_BOAT, FALSE" in boat_routes
assert "goto_if_eq VAR_RESULT, 0, MiningVille_Castle_BoatToEtty" in boat_routes
assert "goto_if_ne VAR_RESULT, 1, MiningVille_Castle_BoatManDone" in boat_routes
assert "warp MAP_KRITTY_DOCKS, 10, 14" in boat_routes
assert "warp MAP_ETTY, 88, 22" in boat_routes
assert "setflag FLAG_MININGVILLE_PEOPLE_FREED" not in hall_scripts
print("PASS: returning boat man appears after liberation, says exact approved hero line; rescue not faked.")

dungeon_scripts = (MAPS / "MiningVille_Dungeon/scripts.inc").read_text()
assert not dungeon["coord_events"], "The old walk-on confrontation must be gone"
trigger = dungeon_scripts.split("MiningVille_Dungeon_CheckPrisoners:", 1)[1].split(
    "MiningVille_Dungeon_ReleasePrisoner:", 1)[0]
for prisoner, suffix in zip(("West", "East", "LowerWest", "LowerEast"),
                            ("WEST", "EAST", "LOWER_WEST", "LOWER_EAST")):
    label = f"MiningVille_Dungeon_Prisoner{prisoner}"
    flag = f"FLAG_MININGVILLE_PRISONER_{suffix}_SPOKEN"
    assert any(obj["script"] == label for obj in dungeon["object_events"])
    body = dungeon_scripts.split(label + "::", 1)[1].split("\n\n", 1)[0]
    assert body.index(f"msgbox {label}Text") < body.index(f"setflag {flag}")
    assert "goto MiningVille_Dungeon_CheckPrisoners" in body
    assert trigger.index(f"goto_if_unset {flag}") < trigger.index("goto MiningVille_Dungeon_ProwerArrival")

assert all(obj["flag"] == "FLAG_HIDE_MININGVILLE_DUNGEON_GUARDS"
           for obj in dungeon["object_events"] if "GUARD_" in obj["local_id"])
assert next(obj["flag"] for obj in dungeon["object_events"]
            if obj["local_id"] == "LOCALID_DUNGEON_PROWER") == "FLAG_HIDE_MININGVILLE_DUNGEON_PROWER"
for suffix, movement in (("PROWER", "ProwerRuns"), ("GUARD_WEST", "GuardWestRuns"),
                         ("GUARD_EAST", "GuardEastRuns")):
    local_id = f"LOCALID_DUNGEON_{suffix}"
    obj = next(obj for obj in dungeon["object_events"] if obj["local_id"] == local_id)
    start = re.search(rf"setobjectxy {local_id}, (\d+), (\d+)", dungeon_scripts)
    assert start
    x, y = map(int, start.groups())
    route = dungeon_scripts.split(f"MiningVille_Dungeon_{movement}:", 1)[1].split("step_end", 1)[0]
    for action in route.split():
        if action == "walk_faster_up":
            y -= 1
        elif action == "walk_faster_left":
            x -= 1
        elif action == "walk_faster_right":
            x += 1
        assert not tile_at(dungeon, x, y) & 0x400
    assert (x, y) == (obj["x"], obj["y"]), "Running entrance must end at the saved rematch positions"
assert "OBJ_EVENT_GFX_PROWER_ANGRY" in dungeon_scripts
assert r'    .string "{PLAYER}! We’ll handle the guards!\n"' in dungeon_scripts
assert dungeon_scripts.index("setflag FLAG_MININGVILLE_GUARDS_HANDLED") < dungeon_scripts.index(
    "trainerbattle_single TRAINER_MININGVILLE_PROWER")
assert "goto_if_eq VAR_RESULT, B_OUTCOME_WON, MiningVille_Dungeon_Liberate" in dungeon_scripts
assert dungeon_scripts.index("special HealPlayerParty") < dungeon_scripts.index(
    "msgbox MiningVille_Dungeon_PartyRestored")
assert dungeon_scripts.count("setflag FLAG_MININGVILLE_PEOPLE_FREED") == 1
liberation = dungeon_scripts.split("MiningVille_Dungeon_Liberate:", 1)[1].split(
    "MiningVille_Dungeon_CatchPrower:", 1)[0]
assert liberation.index("msgbox MiningVille_Dungeon_ProwerDefeated") < liberation.index(
    "fadescreen FADE_TO_BLACK") < liberation.index("setflag FLAG_MININGVILLE_PEOPLE_FREED")
assert "fadescreen FADE_FROM_BLACK" in liberation
assert "setwildbattle SPECIES_PROWER, 30" in dungeon_scripts
assert dungeon_scripts.index("goto_if_ne VAR_RESULT, B_OUTCOME_CAUGHT") < dungeon_scripts.index(
    "setflag FLAG_MININGVILLE_PROWER_CAUGHT")
party = (ROOT / "src/data/trainer_parties.h").read_text().split("sParty_MiningVillePrower[]", 1)[1]
assert ".lvl = 30" in party and ".species = SPECIES_BEAST_PROWER" in party
assert "MOVE_ROYAL_SMASH, MOVE_CRUNCH, MOVE_METAL_CLAW, MOVE_HEADBUTT" in party
assert "[SPECIES_PROWER] = {{EVO_LEVEL, 40, SPECIES_BEAST_PROWER}}" in (
    ROOT / "src/data/pokemon/evolution.h").read_text()
print("PASS: Beast Prower’s boss party, loss recovery, victory gate, and subsequent Prower capture.")
