#!/usr/bin/env python3
"""Validate Etty map wiring and binary layout safety before a ROM build."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAPS = ROOT / "data/maps"
LAYOUTS = ROOT / "data/layouts/layouts.json"
errors = []
warnings = []

def load(path):
    with path.open(encoding="utf-8") as f:
        return json.load(f)

def check(cond, message):
    if not cond:
        errors.append(message)

def main():
    layout_data = load(LAYOUTS)
    layouts = {item["id"]: item for item in layout_data["layouts"]}
    fieldmap = (ROOT / "include/fieldmap.h").read_text(encoding="utf-8")
    capacity = int(re.search(r"^#define MAX_MAP_DATA_SIZE (\d+)", fieldmap, re.M)[1])
    check(capacity % 16 == 0, "Overworld map buffer must be 32-byte aligned in size")
    for layout in layouts.values():
        width, height = layout["width"], layout["height"]
        if layout["id"] == "LAYOUT_BATTLE_FRONTIER_BATTLE_PYRAMID_FLOOR":
            pyramid = (ROOT / "include/constants/battle_pyramid.h").read_text(encoding="utf-8")
            width *= int(re.search(r"^#define PYRAMID_FLOOR_SQUARES_WIDE (\d+)", pyramid, re.M)[1])
            height *= int(re.search(r"^#define PYRAMID_FLOOR_SQUARES_HIGH (\d+)", pyramid, re.M)[1])
        check((width + 15) * (height + 14) <= capacity,
              f'{layout["id"]}: padded layout exceeds the overworld map buffer')
    maps = {}
    for path in MAPS.glob("*/map.json"):
        m = load(path)
        maps[m["id"]] = (m, path)

    # Validate the Factory's private binary blockdata against the original
    # checked-in 252-byte layout. GitHub text decoding can misleadingly
    # inflate binary CP1252 bytes, but the Git blob itself is intact.
    # Never accept shifted floor rows or changed NPC approach tiles.
    factory_layout = layouts.get("LAYOUT_ETTY_FACTORY")
    if factory_layout:
        import struct
        fw, fh = factory_layout["width"], factory_layout["height"]
        factory_bin = ROOT / factory_layout["blockdata_filepath"]
        check(factory_bin.is_file(), "Factory private tile layout not generated")
        if factory_bin.is_file():
            raw = factory_bin.read_bytes()
            check(len(raw) == 2 * fw * fh,
                  f"Factory private tile layout has {len(raw)} bytes, expected {2 * fw * fh}")
            if len(raw) == 2 * fw * fh:
                cells = struct.unpack("<" + "H" * (fw * fh), raw)
                check((fw, fh) == (14, 9), "Factory dimensions changed")
                check(cells[4 * fw + 4] == 0x3260,
                      "Factory giver's standing tile corrupted")
                check(cells[5 * fw + 4] == 0x3202,
                      "Factory NPC approach floor differs from original binary layout")
                check(cells[7 * fw + 4] == 0x3202,
                      "Factory lower floor row differs from original binary layout")
                check(cells[11] == cells[12] == cells[9]
                      and cells[fw + 11] == cells[fw + 12] == 0x0613,
                      "Factory hanging WORLD MAP artwork was not fully removed")
                check(all(cells[y * fw] == 0x3220 and
                          cells[y * fw + 1] == 0x3202 for y in (5, 6, 7)),
                      "Factory unused staircase tiles were not removed safely")

    # Rouse now has private wall-map-free blockdata. Mom's working 1F layout
    # must remain untouched, and the custom upstairs map is shared safely.
    import struct
    rouse = layouts.get("LAYOUT_ETTY_ROUSE_1F")
    check(rouse is not None, "Rouse 1F layout missing")
    if rouse:
        check(rouse["blockdata_filepath"] == "data/layouts/Etty_Rouse_1F/map.bin",
              "Rouse private layout must not share Mom's working house")
        rouse_bin = ROOT / rouse["blockdata_filepath"]
        check(rouse_bin.is_file(), "Rouse wall-map-free blockdata not generated")
        if rouse_bin.is_file():
            original = ROOT / "data/layouts/LittlerootTown_BrendansHouse_1F/map.bin"
            old, new = original.read_bytes(), rouse_bin.read_bytes()
            check(len(old) == len(new) == 11 * 9 * 2, "Rouse blockdata size changed")
            if len(old) == len(new) == 11 * 9 * 2:
                old_cells = struct.unpack("<99H", old)
                new_cells = struct.unpack("<99H", new)
                check(all((a & 0xFC00) == (b & 0xFC00)
                          for a, b in zip(old_cells, new_cells)),
                      "Rouse collision/elevation changed when removing wall maps")

    house_attrs = ROOT / "data/tilesets/secondary/brendans_mays_house/metatile_attributes.bin"
    house_attr_bytes = house_attrs.read_bytes()
    for path, count in (("data/layouts/Etty_Rouse_1F/map.bin", 99),
                        ("data/layouts/Etty_PlayerHouse_2F/map.bin", 72)):
        block = ROOT / path
        if not block.is_file() or block.stat().st_size != count * 2:
            check(False, f"{path}: wall-map-free layout missing or wrong size")
            continue
        cells = struct.unpack("<" + "H" * count, block.read_bytes())
        hanging = [i for i, cell in enumerate(cells)
                   if (cell & 0x3FF) >= 512
                   and (cell & 0x3FF) - 512 < len(house_attr_bytes) // 2
                   and (struct.unpack_from("<H", house_attr_bytes,
                                           2 * ((cell & 0x3FF) - 512))[0] & 0xFF) == 0x85]
        check(not hanging, f"{path}: visible hanging WORLD MAP remains at {hanging}")

    for mid, (m, path) in maps.items():
        if mid not in {"MAP_ETTY", "MAP_ETTY_EREE_LAB", "MAP_ETTY_PLAYER_HOUSE_1F", "MAP_ETTY_PLAYER_HOUSE_2F", "MAP_ETTY_ROUSE_1F", "MAP_ETTY_ROUSE_2F", "MAP_ETTY_ROBO_MART", "MAP_ETTY_FACTORY", "MAP_LITTLEROOT_TOWN_PROFESSOR_BIRCHS_LAB"}:
            continue
        layout = layouts.get(m["layout"])
        if layout is None:
            errors.append(f"{mid}: missing layout {m['layout']}")
            continue
        width, height = layout["width"], layout["height"]
        for field in ("border_filepath", "blockdata_filepath"):
            fpath = ROOT / layout[field]
            check(fpath.is_file(), f"{mid}: missing {field}: {fpath}")
        block = ROOT / layout["blockdata_filepath"]
        if block.is_file():
            size = block.stat().st_size
            check(size == width * height * 2,
                  f"{mid}: tile data size {size} != {width}x{height}x2 ({width*height*2}); texture/collision corruption risk")
        for i, warp in enumerate(m.get("warp_events", [])):
            x, y = warp["x"], warp["y"]
            check(0 <= x < width and 0 <= y < height,
                  f"{mid} warp {i}: coordinate ({x},{y}) outside {width}x{height}")
            target = warp["dest_map"]
            if target not in maps and target != "MAP_DYNAMIC":
                errors.append(f"{mid} warp {i}: missing destination {target}")
                continue
            if target in maps:
                idx = int(warp["dest_warp_id"])
                count = len(maps[target][0].get("warp_events", []))
                check(0 <= idx < count,
                      f"{mid} warp {i}: {target} warp index {idx} invalid (count {count})")

    # Diagnostic-only: report the generated blockdata, rather than inferring
    # whether signs or doors are accessible from their JSON coordinates.
    # The Etty installer regenerates map.bin before this check runs.
    etty_layout = layouts.get("LAYOUT_ETTY")
    if etty_layout:
        import struct
        block_path = ROOT / etty_layout["blockdata_filepath"]
        w, h = etty_layout["width"], etty_layout["height"]
        if block_path.is_file() and block_path.stat().st_size == 2 * w * h:
            raw = block_path.read_bytes()
            cells = struct.unpack("<" + "H" * (w * h), raw)
            def blocked(x, y):
                return bool(cells[y * w + x] & 0x400)
            def inside(x, y):
                return 0 <= x < w and 0 <= y < h
            town_events = maps["MAP_ETTY"][0] if "MAP_ETTY" in maps else {}
            signs = town_events.get("bg_events", [])
            warps = town_events.get("warp_events", [])
            objects = town_events.get("object_events", [])
            print(f"ETTY GENERATED BLOCKDATA {w}x{h}: X=collision, .=free, S=sign, W=warp, N=NPC")
            overlay = {(e["x"], e["y"]): "S" for e in signs}
            overlay.update({(e["x"], e["y"]): "W" for e in warps})
            overlay.update({(e["x"], e["y"]): "N" for e in objects})
            for y in range(h):
                print(f"ETTY y={y:02d}: " + "".join(
                    overlay.get((x, y), "X" if blocked(x, y) else ".")
                    for x in range(w)))
            # The original 96-column layout ends at a blocked grass edge.
            # The eastern extension is open sea with collision for the player.
            land_width = 96
            check(all(cells[y * w + x] == 0x3001
                      for y in range(1, 4) for x in range(20, land_width - 1)),
                  "Etty: floating forest fragments in northeast expansion")
            check(all(cells[y * w + x] == 0x3001
                      for y in range(h - 3, h - 1) for x in range(land_width - 1)),
                  "Etty: floating forest fragments in southern expansion")
            check(all(cells[x] == 0x3401 for x in range(20, land_width)),
                  "Etty: expanded northern land boundary must be solid grass")
            check(all(cells[(h - 1) * w + x] == 0x3401 for x in range(land_width)),
                  "Etty: expanded southern land boundary must be solid grass")
            check(all(cells[y * w + x] == 0x34A1
                      for y in range(h) for x in range(land_width, w)),
                  "Etty: eastern sea extension must be unobstructed, collision-protected water")
            tree_bases_with_fringe = range(0x1DC, 0x1E0)
            lower_canopies = {0x1D4, 0x1D5, 0x1D6, 0x1D7, 0x1FC, 0x1FD}
            detached = [
                (i % w, i // w) for i, cell in enumerate(cells)
                if cell & 0x3FF in tree_bases_with_fringe
                and (i + w >= len(cells) or cells[i + w] & 0x3FF not in lower_canopies)
            ]
            check(not detached, f"Etty: detached tree-top fringes at {detached}")
            print("ETTY TILE IDS (hex, collision bit included):")
            for y in range(h):
                print(f"ETTY tiles y={y:02d}: " + " ".join(
                    f"{cells[y * w + x]:04x}" for x in range(w)))
            for e in signs:
                x, y = e["x"], e["y"]
                if not inside(x, y):
                    continue
                neighbors = [(nx, ny) for nx, ny in
                             ((x-1,y), (x+1,y), (x,y-1), (x,y+1))
                             if inside(nx, ny) and not blocked(nx, ny)]
                print(f"ETTY SIGN {e['script']} ({x},{y}) "
                      f"tile={cells[y*w+x]:04x} walkable_neighbors={neighbors}")
                if not neighbors:
                    warnings.append(f"Etty sign {e['script']} at ({x},{y}) "
                                    "has no adjacent non-collision tile")
            for e in objects:
                x, y = e["x"], e["y"]
                if inside(x, y):
                    # Object local_id is optional in map.json (the map
                    # generator assigns unnamed events automatically).
                    # The dock's two unnamed objects must not crash CI.
                    event_name = e.get("local_id", e.get("script", e.get("graphics_id", "unnamed")))
                    print(f"ETTY NPC {event_name} ({x},{y}) "
                          f"tile={cells[y*w+x]:04x} blocked={blocked(x,y)}")

    # Require a separate, reachable sign for each real exterior. A label
    # attached to somebody else's roof is not a valid building sign.
    if "MAP_ETTY" in maps and "LAYOUT_ETTY" in layouts:
        from collections import deque
        import struct
        town_map = maps["MAP_ETTY"][0]
        layout = layouts["LAYOUT_ETTY"]
        w, h = layout["width"], layout["height"]
        raw = (ROOT / layout["blockdata_filepath"]).read_bytes()
        if len(raw) == 2 * w * h:
            tiles = struct.unpack("<" + "H" * (w * h), raw)
            def free(x, y):
                return 0 <= x < w and 0 <= y < h and not (tiles[y*w+x] & 0x400)
            origin = (10, 11)
            seen = {origin}
            queue = deque([origin])
            while queue:
                x, y = queue.popleft()
                for xy in ((x-1,y), (x+1,y), (x,y-1), (x,y+1)):
                    if xy not in seen and free(*xy):
                        seen.add(xy)
                        queue.append(xy)
            signs_required = {
                "Etty_PlayersHouseSign": (7, 8),
                "Etty_RouseSign": (12, 8),
                "Etty_WemsLabSign": (6, 17),
                "Etty_EreesLairSign": (11, 17),
                "Etty_RandomPersonsHouseSign": (22, 9),
                "Etty_OldLadysHouseSign": (30, 9),
                "Etty_RoboMartSign": (22, 22),
                "Etty_FactorySign": (29, 22),
            }
            for label, position in signs_required.items():
                matching = [e for e in town_map["bg_events"]
                            if e.get("script") == label]
                check(len(matching) == 1, f"Etty needs exactly one {label}")
                if matching:
                    x, y = matching[0]["x"], matching[0]["y"]
                    check((x, y) == position,
                          f"{label} is misplaced at ({x},{y}), expected {position}")
                    # Reachability alone is insufficient: invisible sign
                    # events on grass do not look like actual signposts.
                    check((tiles[y*w+x] & 0x3ff) == 0x003
                          and bool(tiles[y*w+x] & 0x400),
                          f"{label} has no visible signpost metatile at ({x},{y})")
                    neighbors = ((x-1,y), (x+1,y), (x,y-1), (x,y+1))
                    check((x, y) in seen or any(p in seen for p in neighbors),
                          f"{label} cannot be read from the walkable town")
            # Keep long laboratory names readable on the small text box.
            town_text = (MAPS / "Etty" / "scripts.inc").read_text(encoding="utf-8")
            for label, first, second in (
                ("Etty_WemsLabText", "PROF. WEM's", "Laboratory"),
                ("Etty_EreesLairText", "Definitely NOT", "Eree's Lair"),
            ):
                block = town_text.split(label + ":", 1)
                check(len(block) == 2, f"{label}: missing readable sign text")
                if len(block) == 2:
                    body = block[1].split("\n\n", 1)[0]
                    check(f'.string "{first}\\n"' in body and
                          f'.string "{second}$"' in body,
                          f"{label}: sign must display its full name across two lines")
            for x, y in ((15,17), (24,9), (29,9), (25,22), (32,22)):
                check((x,y) in seen, f"Etty building approach ({x},{y}) is inaccessible")
            # The live mGBA probe reached the front of Mom's house but
            # initially stood two tiles west of the door. Verify that
            # its real warp (5,8) still exists and that the approach
            # path through (3,9), (4,9), (5,9) is connected. Door
            # metatiles may deliberately carry collision bits, so
            # check the *approach*, not the door's collision flag.
            house_warps = [warp for warp in town_map.get("warp_events", [])
                           if warp.get("dest_map") == "MAP_ETTY_PLAYER_HOUSE_1F"]
            check(len(house_warps) == 1 and
                  (house_warps[0]["x"], house_warps[0]["y"]) == (5, 8),
                  "Mom's house must have its original door warp at (5,8)")
            for approach in ((3, 9), (4, 9), (5, 9)):
                check(approach in seen,
                      f"Mom's house approach {approach} is blocked or isolated")

            # A walk-on exit inside The Rouse is not sufficient if its
            # outdoor warp lands on an inaccessible tile. Verify the actual
            # return destination used by Rouse_Exit is walkable and connected
            # to the same Etty streets as the player's starting position.
            rouse_exit_script = (MAPS / "Etty_Rouse_1F" / "scripts.inc").read_text(encoding="utf-8")
            check("warp MAP_ETTY, 14, 9" in rouse_exit_script,
                  "Rouse exit must warp to its tested Etty doorstep (14,9)")
            check((14, 9) in seen,
                  "Rouse outdoor exit landing (14,9) is blocked or isolated")
            print(f"ETTY REACHABILITY: {len(seen)} walkable tiles connected to central town")

    etty = maps.get("MAP_ETTY")
    if etty:
        town = etty[0]
        for dest in ("MAP_ETTY_PLAYER_HOUSE_1F", "MAP_LITTLEROOT_TOWN_PROFESSOR_BIRCHS_LAB", "MAP_ETTY_ROBO_MART", "MAP_ETTY_FACTORY"):
            check(any(w["dest_map"] == dest for w in town["warp_events"]),
                  f"Etty is missing an entrance to {dest}")
        for dest in ("MAP_ETTY_PLAYER_HOUSE_1F", "MAP_LITTLEROOT_TOWN_PROFESSOR_BIRCHS_LAB", "MAP_ETTY_ROBO_MART", "MAP_ETTY_FACTORY"):
            if dest in maps:
                check(any(w["dest_map"] == "MAP_ETTY" for w in maps[dest][0]["warp_events"]),
                      f"{dest} has no return exit to Etty")

    # The live mGBA run entered Mom's house, but its first interaction
    # attempt stopped on the east side of the table, three tiles away.
    # Guard the actual approach corridor from (5,5) to (2,5), one tile
    # north of Mom (2,6), against furniture/collision regressions.
    if "MAP_ETTY_PLAYER_HOUSE_1F" in maps:
        import struct
        home = maps["MAP_ETTY_PLAYER_HOUSE_1F"][0]
        home_layout = layouts[home["layout"]]
        w, h = home_layout["width"], home_layout["height"]
        raw = (ROOT / home_layout["blockdata_filepath"]).read_bytes()
        if len(raw) == 2 * w * h:
            cells = struct.unpack("<" + "H" * (w * h), raw)
            def home_free(x, y):
                return 0 <= x < w and 0 <= y < h and not (cells[y * w + x] & 0x400)
            check(any(e.get("local_id") == "LOCALID_ETTY_MOM"
                      and (e["x"], e["y"]) == (2, 6)
                      for e in home.get("object_events", [])),
                  "Mom's interactable NPC must remain at (2,6)")
            for xy in ((5, 5), (4, 5), (3, 5), (2, 5)):
                check(home_free(*xy),
                      f"Mom's northern interaction corridor blocked at {xy}")
            check(home_free(8, 8),
                  "Mom's house entrance landing (8,8) is blocked")

    # The two southern buildings must use real walk-on entrance/exit warps.
    if "MAP_ETTY" in maps:
        town_warps = maps["MAP_ETTY"][0]["warp_events"]
        for dest, xy, expected_index in (
            ("MAP_ETTY_ROBO_MART", (25, 21), 2),
            ("MAP_ETTY_FACTORY", (32, 21), 3),
        ):
            check(len(town_warps) > expected_index and
                  town_warps[expected_index]["dest_map"] == dest and
                  (town_warps[expected_index]["x"], town_warps[expected_index]["y"]) == xy,
                  f"{dest}: town entrance missing or misplaced")
            if dest in maps:
                inside = maps[dest][0]["warp_events"]
                check(len(inside) == 2 and all(
                    w["dest_map"] == "MAP_ETTY" and int(w["dest_warp_id"]) == expected_index
                    for w in inside), f"{dest}: both door exits must return to Etty")

    # A coord-event at the right coordinates is not enough: the player must
    # actually be able to STEP onto it. The Rouse previously trapped players
    # because its exit existed only as an A-button interaction. Check the
    # physical collision bits and a connected path from the entry landing.
    if "MAP_ETTY_ROUSE_1F" in maps:
        from collections import deque
        import struct
        lower = maps["MAP_ETTY_ROUSE_1F"][0]
        lay = layouts[lower["layout"]]
        w, h = lay["width"], lay["height"]
        raw = (ROOT / lay["blockdata_filepath"]).read_bytes()
        if len(raw) == w * h * 2:
            tiles = struct.unpack("<" + "H" * (w * h), raw)
            def rouse_free(x, y):
                return 0 <= x < w and 0 <= y < h and not (tiles[y*w+x] & 0x400)
            start = (8, 7)  # Etty_RouseDoor landing
            exits = {(8, 8), (9, 8)}
            check(rouse_free(*start),
                  "Rouse entry landing (8,7) has collision: player may spawn trapped")
            for xy in exits:
                check(rouse_free(*xy),
                      f"Rouse walk-on exit {xy} is blocked by tile collision")
            if rouse_free(*start):
                seen = {start}
                queue = deque([start])
                while queue:
                    x, y = queue.popleft()
                    for xy in ((x-1,y), (x+1,y), (x,y-1), (x,y+1)):
                        if xy not in seen and rouse_free(*xy):
                            seen.add(xy)
                            queue.append(xy)
                check(exits <= seen,
                      "Both Rouse ground-floor exit tiles must be walkable from the entry landing")
                check((8, 2) in seen or any((x,y) in seen for x,y in
                      ((7,2),(9,2),(8,3))),
                      "Rouse upstairs staircase cannot be reached from entry")
                print(f"ROUSE EXIT REACHABILITY: {len(seen)} connected floor tiles; "
                      f"exit tiles reachable: {sorted(seen & exits)}")

    # The Rouse uses the original upstairs house layout. The console's
    # background event can be correctly registered yet impossible to reach
    # if the stair arrival or a furniture tile blocks the only approach.
    # Check the real binary collision bits, not only map event coordinates.
    if "MAP_ETTY_ROUSE_2F" in maps:
        from collections import deque
        import struct
        upper = maps["MAP_ETTY_ROUSE_2F"][0]
        lay = layouts[upper["layout"]]
        w, h = lay["width"], lay["height"]
        raw = (ROOT / lay["blockdata_filepath"]).read_bytes()
        if len(raw) == w * h * 2:
            tiles = struct.unpack("<" + "H" * (w * h), raw)
            def upper_free(x, y):
                return 0 <= x < w and 0 <= y < h and not (tiles[y*w+x] & 0x400)
            stairs = (7, 1)
            console = (3, 1)
            check(upper_free(*stairs), "Rouse upstairs stair arrival is blocked")
            matching = [e for e in upper.get("bg_events", [])
                        if e.get("script") == "Rouse_GameConsole"]
            check(len(matching) == 1 and
                  (matching[0]["x"], matching[0]["y"]) == console,
                  "Rouse console interaction moved away from its gaming table")
            if upper_free(*stairs):
                seen = {stairs}
                pending = deque([stairs])
                while pending:
                    x, y = pending.popleft()
                    for xy in ((x-1,y), (x+1,y), (x,y-1), (x,y+1)):
                        if xy not in seen and upper_free(*xy):
                            seen.add(xy)
                            pending.append(xy)
                neighbors = ((console[0]-1,console[1]),
                             (console[0]+1,console[1]),
                             (console[0],console[1]-1),
                             (console[0],console[1]+1))
                check(any(xy in seen for xy in neighbors),
                      "Rouse gaming console cannot be interacted with from upstairs stairs")
                print(f"ROUSE CONSOLE REACHABILITY: {len(seen)} connected floor tiles; "
                      f"approach tiles: {sorted(set(neighbors) & seen)}")

    # Factory must not display the distorted physical WORLD MAP on its wall.
    # The Bag WORLD MAP is independent and must remain available.
    if "MAP_ETTY_FACTORY" in maps:
        import struct
        factory = maps["MAP_ETTY_FACTORY"][0]
        check(factory["layout"] == "LAYOUT_ETTY_FACTORY",
              "Factory must use a private layout, not the shared Pokemon Center map")
        factory_layout = layouts.get(factory["layout"])
        if factory_layout:
            block_path = ROOT / factory_layout["blockdata_filepath"]
            if block_path.exists():
                raw = block_path.read_bytes()
                check(len(raw) == 14 * 9 * 2, "Factory blockdata must be exactly 14x9")
                original = (ROOT / "data/layouts/PokemonCenter_1F/map.bin").read_bytes()
                attrs = (ROOT / "data/tilesets/secondary/pokemon_center"
                         / "metatile_attributes.bin").read_bytes()
                if len(raw) == 14 * 9 * 2 and len(original) >= len(raw):
                    current = struct.unpack("<126H", raw)
                    source_cells = struct.unpack_from("<126H", original)
                    def is_wall_map(cell):
                        tile_id = (cell & 0x3ff) - 512
                        return (0 <= tile_id < len(attrs) // 2 and
                                (struct.unpack_from("<H", attrs, tile_id * 2)[0] & 0xff) == 0x85)
                    changed = [i for i, (a, b) in enumerate(zip(source_cells, current))
                               if a != b]
                    panel_indices = [11, 12, 25, 26]
                    stair_indices = [70, 71, 84, 85, 98, 99]
                    check(changed == panel_indices + stair_indices,
                          f"Factory should change all four wall-map tiles and six staircase tiles: {changed}")
                    check(not any(is_wall_map(tile) for tile in current),
                          "Factory still contains physical WORLD MAP panels")
                    check(all(current[i] == source_cells[9] for i in (11, 12))
                          and all(current[i] == 0x0613 for i in (25, 26)),
                          "Factory wall-map replacements must use matching upper and lower wall")
                    check(all(current[i] == source_cells[i] for i in (10, 24, 38)),
                          "Factory real PC must keep its original cap, screen and base")
                    check(all(current[i] == current[56 + i % 14] for i in stair_indices),
                          "Factory unused staircase must match the existing left wall/floor tiles")
            else:
                check(False, "Factory private blockdata not generated")

    # Standard MSGBOX_DEFAULT leaves the text box open on standalone signs.
    town_source = (MAPS / "Etty" / "scripts.inc").read_text(encoding="utf-8")
    for label in ("Etty_PlayersHouseSign", "Etty_RouseSign", "Etty_WemsLabSign",
                  "Etty_EreesLairSign", "Etty_RandomPersonsHouseSign",
                  "Etty_OldLadysHouseSign", "Etty_RoboMartSign", "Etty_FactorySign"):
        match = re.search(rf"(?ms)^{label}::(.*?)(?=^\w+::|^\w+:|\Z)", town_source)
        check(match is not None and "MSGBOX_SIGN" in match.group(1),
              f"{label}: sign text must close normally using MSGBOX_SIGN")

    # Validate the dedicated Eree laboratory as a real two-way location,
    # not merely a town facade with a working entrance dialogue.
    if "MAP_ETTY_EREE_LAB" in maps and "MAP_ETTY" in maps:
        lab_map = maps["MAP_ETTY_EREE_LAB"][0]
        lab_source = (MAPS / "Etty_EreeLab" / "scripts.inc").read_text(encoding="utf-8")
        check("warp MAP_ETTY, 15, 17" in lab_source,
              "Eree lab exit must return outside its own door")
        check(any(e.get("script") == "Etty_EreeLab_EventScript_Exit"
                  for e in lab_map.get("coord_events", [])),
              "Eree lab must have a walk-on exit trigger")
        check(any(e.get("script") == "Etty_EreeLabDoor"
                  for e in maps["MAP_ETTY"][0].get("bg_events", [])),
              "Etty must have a gated A-button entrance to Eree's lab")

    # Rouse safety: verify two-way access and no overlapping interaction tiles.
    for mid in ("MAP_ETTY_ROUSE_1F", "MAP_ETTY_ROUSE_2F"):
        check(mid in maps, f"Missing Rouse map: {mid}")
    if all(mid in maps for mid in ("MAP_ETTY", "MAP_ETTY_ROUSE_1F", "MAP_ETTY_ROUSE_2F")):
        town = maps["MAP_ETTY"][0]
        lower = maps["MAP_ETTY_ROUSE_1F"][0]
        upper = maps["MAP_ETTY_ROUSE_2F"][0]
        # Use native walk-on stair warps, as in the original upstairs house.
        # The entrance remains an A-button party check; exits must trigger on
        # walking through either bottom doorway, not require A-button presses.
        stairs_up = [w for w in lower.get("warp_events", [])
                     if w["dest_map"] == "MAP_ETTY_ROUSE_2F"]
        stairs_down = [w for w in upper.get("warp_events", [])
                       if w["dest_map"] == "MAP_ETTY_ROUSE_1F"]
        check(len(stairs_up) == 1, "Rouse ground floor needs exactly one walk-on upstairs warp")
        check(len(stairs_down) == 1, "Rouse upper floor needs exactly one walk-on downstairs warp")
        check(not any(w["dest_map"] == "MAP_ETTY" for w in lower.get("warp_events", [])),
              "Rouse must exit via its scripted door to return to the correct Etty tile")
        exit_triggers = [e for e in lower.get("coord_events", []) if e.get("script") == "Rouse_Exit"]
        check({(e["x"], e["y"]) for e in exit_triggers} == {(8, 8), (9, 8)},
              "Rouse must have walk-on exit triggers at both bottom door tiles")
        check(all(e.get("type") == "trigger" and e.get("var") == "VAR_TEMP_0" and e.get("var_value") == "0"
                  for e in exit_triggers), "Rouse exits must be active walk-on triggers")
        # Keep automatic walk-on triggers, but also allow pressing A while
        # facing either doorway. This is a safe fallback for players whose
        # emulator/input path fails to activate a coordinate trigger.
        exit_interactions = [e for e in lower.get("bg_events", [])
                             if e.get("script") == "Rouse_Exit"]
        check({(e["x"], e["y"]) for e in exit_interactions} == {(8, 8), (9, 8)},
              "Rouse needs A-button fallback interactions at both exits")
        check(all(e.get("type") == "sign" for e in exit_interactions),
              "Rouse exit fallback must be a normal A-button interaction")
        if stairs_up and stairs_down:
            up_index = lower["warp_events"].index(stairs_up[0])
            down_index = upper["warp_events"].index(stairs_down[0])
            check(int(stairs_up[0]["dest_warp_id"]) == down_index,
                  "Rouse upstairs warp must target the downstairs stair warp index")
            check(int(stairs_down[0]["dest_warp_id"]) == up_index,
                  "Rouse downstairs warp must target the upstairs stair warp index")
        check(any(bg.get("script") == "Etty_RouseDoor" for bg in town.get("bg_events", [])),
              "Etty lacks a gated Rouse door interaction")
        check(not any(w["dest_map"] == "MAP_ETTY_ROUSE_1F" for w in town["warp_events"]),
              "Etty has an unguarded warp that bypasses the Rouse party check")
        etty_script = (MAPS / "Etty" / "scripts.inc").read_text(encoding="utf-8")
        gate = etty_script.split("Etty_RouseDoor::", 1)[-1].split("Etty_RouseDoor_NoRobomon:", 1)[0]
        check("getpartysize" in gate,
              "Rouse entrance must count all party Robomon (not require a specific starter)")
        check("goto_if_eq VAR_RESULT, 0, Etty_RouseDoor_NoRobomon" in gate,
              "Rouse entrance must reject an empty party")
        check("warp MAP_ETTY_ROUSE_1F" in gate,
              "Rouse entrance must permit entry with one or more Robomon")

        for m in (lower, upper):
            warp_tiles = {(w["x"], w["y"]) for w in m["warp_events"]}
            for bg in m.get("bg_events", []):
                check((bg["x"], bg["y"]) not in warp_tiles,
                      f"{m['id']}: furniture marker overlaps a doorway/stair")

    # Verify every custom map is included in the map-group registry.
    groups = load(MAPS / "map_groups.json")
    registered = {name for members in groups.values() if isinstance(members, list) for name in members}
    for name in ("Etty", "Etty_EreeLab", "Etty_PlayerHouse_1F", "Etty_PlayerHouse_2F",
                 "Etty_Rouse_1F", "Etty_Rouse_2F", "Etty_RoboMart", "Etty_Factory"):
        check(name in registered, f"{name}: not registered in map_groups.json")

    # The map generator emits references to event script labels. A script can
    # exist and pass label checks yet still cause undefined references at link
    # time if its .inc file was never assembled by data/event_scripts.s.
    event_scripts_path = ROOT / "data/event_scripts.s"
    event_scripts = event_scripts_path.read_text(encoding="utf-8") if event_scripts_path.is_file() else ""
    check(bool(event_scripts), "data/event_scripts.s is missing or empty")
    for name in ("Etty", "Etty_EreeLab", "Etty_PlayerHouse_1F", "Etty_PlayerHouse_2F",
                 "Etty_Rouse_1F", "Etty_Rouse_2F", "Etty_RoboMart", "Etty_Factory"):
        include = f'.include "data/maps/{name}/scripts.inc"'
        check(include in event_scripts,
              f"{name}: scripts.inc is not assembled by data/event_scripts.s (linker will report undefined references)")
        script_path = MAPS / name / "scripts.inc"
        if script_path.is_file():
            source = script_path.read_text(encoding="utf-8")
            check(re.search(rf"(?m)^{re.escape(name)}_MapScripts::\s*$", source) is not None,
                  f"{name}: missing global map-script header {name}_MapScripts::")

    # Guard against blocked map transitions and invalid interaction coordinates.
    for mid in ("MAP_ETTY", "MAP_ETTY_ROUSE_1F", "MAP_ETTY_ROUSE_2F"):
        if mid not in maps:
            continue
        m, _ = maps[mid]
        layout = layouts.get(m["layout"])
        if not layout:
            continue
        width, height = layout["width"], layout["height"]
        for i, bg in enumerate(m.get("bg_events", [])):
            check(0 <= bg["x"] < width and 0 <= bg["y"] < height,
                  f"{mid}: background event {i} outside {width}x{height}")
        for i, obj in enumerate(m.get("object_events", [])):
            check(0 <= obj["x"] < width and 0 <= obj["y"] < height,
                  f"{mid}: object event {i} outside {width}x{height}")

    # Scripted stair interactions must not land on the corresponding stair trigger.
    expected = {
        "Etty_RouseDoor": ("MAP_ETTY_ROUSE_1F", 8, 7),
        "Rouse_Exit": ("MAP_ETTY", 14, 9),
    }
    for label, (dest, x, y) in expected.items():
        script_name = "Etty" if label == "Etty_RouseDoor" else (
            "Etty_Rouse_2F" if label == "Rouse_StairsDown" else "Etty_Rouse_1F")
        script = (MAPS / script_name / "scripts.inc").read_text(encoding="utf-8")
        body = script.split(label + "::", 1)
        check(len(body) == 2, f"{script_name}: missing scripted transition {label}")
        if len(body) == 2:
            command = f"warp {dest}, {x}, {y}"
            check(command in body[1].split("\n\n", 1)[0],
                  f"{label}: expected safe transition {command}")
        if dest in maps:
            destination_signs = {(bg["x"], bg["y"]) for bg in maps[dest][0].get("bg_events", [])}
            check((x, y) not in destination_signs,
                  f"{label}: arrival tile ({x},{y}) overlaps a sign/trigger in {dest}")

    # Gated Rouse entry and the console use A-button; its exit is walk-on.
    required_events = {
        "MAP_ETTY": {"Etty_RouseDoor"},
        "MAP_ETTY_ROUSE_2F": {"Rouse_GameConsole"},
    }
    for mid, required in required_events.items():
        if mid not in maps:
            continue
        events = maps[mid][0].get("bg_events", [])
        for label in required:
            matching = [bg for bg in events if bg.get("script") == label]
            check(len(matching) >= 1, f"{mid}: missing required interaction {label}")
            for bg in matching:
                check(bg.get("type") == "sign",
                      f"{mid}: {label} must be an A-button sign interaction")

    # Catch duplicate interaction tiles and accidental reuse of a door position.
    for mid in required_events:
        if mid not in maps:
            continue
        seen = {}
        for bg in maps[mid][0].get("bg_events", []):
            tile = (bg["x"], bg["y"])
            if tile in seen:
                check(False, f"{mid}: {bg.get('script')} overlaps {seen[tile]} at {tile}")
            seen[tile] = bg.get("script")

    # Verify map interaction scripts actually exist, rather than just checking coordinates.
    for mid in ("MAP_ETTY", "MAP_ETTY_ROUSE_1F", "MAP_ETTY_ROUSE_2F"):
        if mid not in maps:
            continue
        m, path = maps[mid]
        script_file = path.parent / "scripts.inc"
        check(script_file.is_file(), f"{mid}: scripts.inc is missing")
        if not script_file.is_file():
            continue
        script_text = script_file.read_text(encoding="utf-8")
        for bg in m.get("bg_events", []):
            label = bg.get("script", "")
            if label and label != "0x0":
                check((label + "::") in script_text or (label + ":") in script_text,
                      f"{mid}: sign references missing script {label}")
        for obj in m.get("object_events", []):
            label = obj.get("script", "")
            if label and label != "0x0" and label.startswith(("Rouse_", "Etty_")):
                check((label + "::") in script_text or (label + ":") in script_text,
                      f"{mid}: object references missing script {label}")

    # Event-script labels are global assembler symbols, not map-local.
    # Eree's victory script intentionally references dialogue defined in
    # Etty/scripts.inc. Validate across assembled Etty scripts rather than
    # rejecting valid cross-file references.
    script_names = ("Etty", "Etty_EreeLab", "Etty_Rouse_1F", "Etty_Rouse_2F")
    script_sources = {}
    global_labels = set()
    for name in script_names:
        script_file = MAPS / name / "scripts.inc"
        if script_file.is_file():
            source = script_file.read_text(encoding="utf-8")
            script_sources[name] = source
            global_labels.update(re.findall(
                r"(?m)^([A-Za-z_][A-Za-z_0-9]*):{1,2}[ \\t]*$", source))
    for name, source in script_sources.items():
        for number, line in enumerate(source.splitlines(), 1):
            match = re.search(r"\\bmsgbox[ \\t]+((?:Etty_|Rouse_)[A-Za-z_0-9]+)[ \\t]*,", line)
            if match:
                check(match.group(1) in global_labels,
                      f"{name}:{number}: undefined text label {match.group(1)}")

    # Validate local branches and ensure each scripted Rouse transition is reachable.
    for name in ("Etty", "Etty_EreeLab", "Etty_Rouse_1F", "Etty_Rouse_2F", "Etty_RoboMart", "Etty_Factory"):
        script_file = MAPS / name / "scripts.inc"
        if not script_file.is_file():
            continue
        source = script_file.read_text(encoding="utf-8")
        labels = set(re.findall(r"(?m)^([A-Za-z_][A-Za-z_0-9]*):{1,2}[ \t]*$", source))
        for number, line in enumerate(source.splitlines(), 1):
            stripped = line.strip()
            if stripped.startswith("goto "):
                target = stripped[5:].strip()
            elif stripped.startswith(("goto_if_eq ", "goto_if_ne ")):
                target = stripped.rsplit(",", 1)[-1].strip()
            else:
                continue
            if target.startswith(("Etty_", "Rouse_")):
                check(target in labels,
                      f"{name}:{number}: undefined branch destination {target}")

    # The console must provide a player choice and handle both outcomes.
    console_path = MAPS / "Etty_Rouse_2F" / "scripts.inc"
    if console_path.is_file():
        console = console_path.read_text(encoding="utf-8")
        check("msgbox Rouse_GameConsole_Text, MSGBOX_YESNO" in console,
              "Controller console must offer an investigate/leave choice")
        check("goto_if_eq VAR_RESULT, NO, Rouse_GameConsole_Leave" in console,
              "Controller console must handle the NO choice")
        check("Rouse_GameConsole_ApproachText" in console and "Rouse_GameConsole_LeaveText" in console,
              "Controller console must define both dialogue outcomes")

    # Validate scripted warp destinations as well as JSON warp events.
    for name in ("Etty", "Etty_EreeLab", "Etty_Rouse_1F", "Etty_Rouse_2F", "Etty_RoboMart", "Etty_Factory"):
        script_file = MAPS / name / "scripts.inc"
        if not script_file.is_file():
            continue
        for number, line in enumerate(script_file.read_text(encoding="utf-8").splitlines(), 1):
            match = re.match(r"\s*warp\s+(MAP_[A-Z0-9_]+)\s*,\s*(\d+)\s*,\s*(\d+)", line)
            if not match:
                continue
            dest, x, y = match.group(1), int(match.group(2)), int(match.group(3))
            check(dest in maps, f"{name}:{number}: scripted warp target {dest} missing")
            if dest in maps:
                target_layout = layouts.get(maps[dest][0]["layout"])
                if target_layout:
                    check(0 <= x < target_layout["width"] and 0 <= y < target_layout["height"],
                          f"{name}:{number}: scripted warp ({x},{y}) outside {dest} layout")

    for name in ("Etty", "Etty_PlayerHouse_1F", "LittlerootTown_ProfessorBirchsLab", "Etty_Rouse_1F", "Etty_Rouse_2F", "Etty_RoboMart", "Etty_Factory"):
        script = MAPS / name / "scripts.inc"
        if script.is_file():
            content = script.read_text(encoding="utf-8")
            for line_no, line in enumerate(content.splitlines(), 1):
                if ".string" in line and ("\\\\n" in line or "\\\\p" in line):
                    errors.append(f"{script.relative_to(ROOT)}:{line_no}: doubled text escape")

    # Both walk-on exits must keep controls locked until the map changes.
    # Releasing first can allow another frame of input on the same trigger.
    for map_name, label, target in (
        ("Etty_Rouse_1F", "Rouse_Exit", "warp MAP_ETTY, 14, 9"),
        ("Etty_EreeLab", "Etty_EreeLab_EventScript_Exit", "warp MAP_ETTY, 15, 17"),
    ):
        source = (MAPS / map_name / "scripts.inc").read_text(encoding="utf-8")
        section = source.split(label + "::", 1)
        check(len(section) == 2, f"{map_name}: missing {label}")
        if len(section) == 2:
            body = section[1].split("\n\n", 1)[0]
            check("lockall" in body and target in body and "waitstate" in body,
                  f"{label}: missing locked walk-on warp sequence")
            check("releaseall" not in body.split(target, 1)[0],
                  f"{label}: controls released before warp")

    # Gated A-button entrances also need to retain the lock until the warp.
    # A premature releaseall can allow movement on the doorway during the
    # transition, despite a successful compilation and valid destination.
    town_source = (MAPS / "Etty" / "scripts.inc").read_text(encoding="utf-8")
    for label, target in (
        ("Etty_RouseDoor", "warp MAP_ETTY_ROUSE_1F, 8, 7"),
        ("Etty_EreeLabDoor_Enter", "warp MAP_ETTY_EREE_LAB, 6, 11"),
    ):
        match = re.search(rf"(?ms)^{label}::(.*?)(?=^[A-Za-z_][A-Za-z_0-9]*::|\\Z)", town_source)
        check(match is not None, f"Etty: missing gated entrance {label}")
        if match:
            body = match.group(1)
            check(target in body and "waitstate" in body,
                  f"{label}: missing warp/waitstate sequence")
            if target in body:
                check("releaseall" not in body.split(target, 1)[0],
                      f"{label}: releases controls before the entrance warp")

    # Dock-road milestone: actual generated terrain and existing boat sprites,
    # not a promise of completed Civillian selection or playable boat travel.
    if "MAP_ETTY" in maps:
        etty = maps["MAP_ETTY"][0]
        layout = layouts["LAYOUT_ETTY"]
        check((layout["width"], layout["height"]) == (120, 28),
              "Etty long dock ROAD layout must be 120x28")
        road_file = ROOT / layout["blockdata_filepath"]
        if road_file.is_file() and road_file.stat().st_size == 120 * 28 * 2:
            import struct
            cells = struct.unpack("<" + "H" * (120 * 28), road_file.read_bytes())
            check(all(bool(cells[y * 120 + x] & 0x400) == ((x, y) == (89, 20))
                      for y in range(19, 24) for x in range(35, 90)),
                  "Dock ROAD must be walkable except the upper boat overhang (89,20)")
            check(not cells[21 * 120 + 89] & 0x400 and not cells[22 * 120 + 89] & 0x400,
                  "Boat interaction tile and southern approach must remain walkable")
            # This must be a visibly paved road, not an invisible collision
            # corridor through the same grass metatile used outside it.
            # Use original entrance paving, not the rejected gym sign tile.
            original_town = struct.unpack("<400H", (ROOT / "data/layouts/LittlerootTown/map.bin").read_bytes())
            road_tile = original_town[9 * 20 + 5] & 0x3FF
            check(road_tile not in (0x001, 0x131), "Road reference must not be grass or gym signage")
            check(all((cells[y * 120 + x] & 0x3FF) == road_tile
                      for y in range(19, 24) for x in range(35, 90)),
                  "Dock ROAD must use the existing paved path tiles")
            check(all(cells[y * 120 + x] & 0x400
                      for y in range(17, 25) for x in range(90, 95)),
                  "Boat must sit on collision-protected existing water tiles")
            check(not cells[23 * 120 + 34] & 0x400,
                  "Road approach behind Etty Factory must remain walkable")
        events = etty["object_events"]
        repairmen = [e for e in events if e.get("script") == "Etty_Dock_BoatRepairman"]
        boats = [e for e in events if e.get("graphics_id") == "OBJ_EVENT_GFX_MR_BRINEYS_BOAT"]
        check(len(repairmen) == 1 and (repairmen[0]["x"], repairmen[0]["y"]) == (88, 21)
              if repairmen else False, "Dock repairman missing/misplaced")
        # The boat must be reachable by pressing A from the last road tile
        # (89,21), rather than being stranded three tiles into the water.
        check(len(boats) == 1 and (boats[0]["x"], boats[0]["y"]) == (90, 21)
              and boats[0].get("script") == "Etty_Dock_Boat"
              if boats else False, "Dock boat must be interactive from the road shore")
        dock_scripts = (MAPS / "Etty" / "scripts.inc").read_text()
        # GBA text uses one backslash for page/line control codes. Two
        # backslashes print the wrong control sequence or fail assembly.
        dock_dialogue = dock_scripts.split("Etty_Dock_BoatRepairmanIntro:", 1)[1]
        double_slash = chr(92) * 2
        check(double_slash + "n" not in dock_dialogue and
              double_slash + "p" not in dock_dialogue,
              "Dock dialogue contains double-escaped GBA line/page breaks")
        check(chr(92) + "n" in dock_dialogue and chr(92) + "p" in dock_dialogue,
              "Dock dialogue missing actual GBA line/page breaks")
        check("Etty_Dock_Boat::" in dock_scripts and
              "msgbox Etty_Dock_BoatRepairmanIntro, MSGBOX_DEFAULT" in dock_scripts and
              "Etty_Dock_BoatRepairman::" in dock_scripts and
              "If only I had a Civilian" in dock_scripts and
              "Civilian ROBOMON lying" in dock_scripts,
              "Approved dock opening dialogue or Civilian spelling changed")
        # The initial interactive choice must be reachable from both the
        # repairman and boat. No fake selection or premature warp is allowed.
        menu_constants = (ROOT / "include/constants/script_menu.h").read_text()
        menu_lists = (ROOT / "src/data/script_menu.h").read_text()
        check("#define MULTI_ETTY_DOCK_CHOOSE              114" in menu_constants and
              "[MULTI_ETTY_DOCK_CHOOSE]" in menu_lists and
              'sEttyDockChooseRobomon[] = _("Choose ROBOMON")' in menu_lists,
              "Dock Choose ROBOMON menu not registered")
        dock_choice = dock_scripts.split("Etty_Dock_OfferChoice:", 1)
        check(len(dock_choice) == 2 and
              "multichoice 2, 6, MULTI_ETTY_DOCK_CHOOSE, FALSE" in dock_scripts and
              "call Etty_Dock_OfferChoice" in dock_scripts and
              "msgbox Etty_Dock_NoCivillianText, MSGBOX_DEFAULT" in dock_scripts and
              "msgbox Etty_Dock_NoSpareText, MSGBOX_DEFAULT" in dock_scripts and
              "goto_if_eq VAR_RESULT, MULTI_B_PRESSED, Etty_Dock_OfferChoiceLater" in dock_scripts and
              "goto_if_eq VAR_RESULT, 1, Etty_Dock_OfferChoiceLater" in dock_scripts and
              "Etty_Dock_OfferChoiceLater:\n    msgbox Etty_Dock_ComeBackText, MSGBOX_DEFAULT\n    return" in dock_scripts,
              "Dock first-choice or no-Civillian branch not wired")
        if len(dock_choice) == 2:
            first_step = dock_choice[1].split("Etty_Dock_BoatRepairmanIntro:", 1)[0]
            handover = first_step.split("Etty_Dock_ConfirmHandover:", 1)[1].split("Etty_Dock_TravelOffer:", 1)[0]
            travel = first_step.split("Etty_Dock_Travel:", 1)[1].split("Etty_Dock_BoatDepart:", 1)[0]
            check("special ChoosePartyMon" in first_step
                  and "goto_if_ne VAR_RESULT, SPECIES_CIVILLIAN, Etty_Dock_WrongSpecies" in first_step
                  and "goto_if_set FLAG_ETTY_BOAT_REPAIRED, Etty_Dock_TravelOffer" in first_step
                  and "specialvar VAR_RESULT, EttyGiveSpareCivillian" in handover
                  and "goto_if_eq VAR_RESULT, FALSE, Etty_Dock_OnlyOneMon" in handover
                  and handover.index("EttyGiveSpareCivillian") < handover.index("setflag FLAG_ETTY_BOAT_REPAIRED")
                  and "setflag FLAG_MININGVILLE_ARRIVED_BY_BOAT" in travel
                  and "warp MAP_MINING_VILLE_ARRIVAL, 16, 14" in travel
                  and first_step.count("warp ") == 1,
                  "Dock travel must follow successful Civillian handover or saved repair")
            check("specialvar VAR_RESULT, EttySelectedCivillianIsShiny" in first_step
                  and "goto_if_ne VAR_RESULT, 0, Etty_Dock_OfferChoiceLater" in first_step
                  and "applymovement 4, Etty_Dock_BoatDepart" in travel
                  and "waitmovement 4" in travel
                  and "special SpawnCameraObject" in travel
                  and "applymovement LOCALID_CAMERA, Etty_Dock_BoatDepart" in travel
                  and "waitmovement LOCALID_CAMERA" in travel
                  and "special RemoveCameraObject" in travel
                  and travel.index("special RemoveCameraObject") < travel.index("warp MAP_MINING_VILLE_ARRIVAL, 16, 14"),
                  "Dock shiny cancellation and boat departure must remain wired")

    for message in warnings:
        print("WARNING:", message)
    for message in errors:
        print("ERROR:", message)
    if errors:
        print(f"FAILED: {len(errors)} error(s)")
        return 1
    print(f"PASS: {len(maps)} maps checked; layout dimensions, warp targets and dialogue escapes verified")
    return 0

if __name__ == "__main__":
    sys.exit(main())
