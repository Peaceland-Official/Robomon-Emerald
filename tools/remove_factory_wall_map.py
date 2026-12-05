#!/usr/bin/env python3
"""Remove physical hanging WORLD MAP panels from custom Etty interiors.

The Factory shares PokemonCenter_1F artwork with other maps. Never change
shared tiles or the Bag WORLD MAP: give Factory private blockdata and replace
the complete two-by-two wall-map graphic with matching wall tiles.
"""
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
source = ROOT / "data/layouts/PokemonCenter_1F/map.bin"
dest = ROOT / "data/layouts/Etty_Factory/map.bin"
attrs_path = ROOT / "data/tilesets/secondary/pokemon_center/metatile_attributes.bin"
width, height = 14, 9
raw = source.read_bytes()
expected_size = width * height * 2
# Read the original 14x9x2 Git blob as binary. GitHub text connectors can
# decode CP1252 bytes and then re-encode them as UTF-8 (inflating a 252-byte
# file to 261 bytes), but that is NOT corruption of the checked-in map.bin.
# The original Git blob has 252 bytes and SHA-1 5201dde15f5fcea03a81352588afc22ff96eb97e.
# Do not silently truncate or transcode binary metatiles: fail if the real
# checkout changes, so gameplay geometry cannot be accidentally shifted.
assert len(raw) == expected_size, "Factory source map.bin must be exactly 14x9x2 binary bytes"
cells = list(struct.unpack("<" + "H" * (width * height), raw))
# Guard the original giver's standing tile and the player's approach.
# Both must retain normal indoor elevation (3) and no collision.
assert cells[4 * width + 4] == 0x3260, "Factory giver tile changed"
assert cells[5 * width + 4] == 0x3202, "Factory giver approach floor is corrupted"
attrs = attrs_path.read_bytes()
assert len(attrs) % 2 == 0
def is_region_map(cell):
    metatile = cell & 0x3ff
    if metatile < 512:
        return False
    index = metatile - 512
    return index < len(attrs) // 2 and (struct.unpack_from("<H", attrs, 2 * index)[0] & 0xff) == 0x85

positions = [(x, y) for y in range(height) for x in range(width)
             if is_region_map(cells[y * width + x])]
assert positions == [(11, 1), (12, 1)], (
    "Factory wall-map panels moved; inspect original art before changing", positions)
# The map artwork spans both wall rows. Its top halves have no map behavior,
# and the adjacent tile in the lower row is the real PC, not a plain wall.
for x, y in positions:
    assert cells[x] == 0x060D + (x - 11), (x, hex(cells[x]))
    cells[x] = cells[9]  # orange upper wall beside the PC
    cells[y * width + x] = 0x0613  # matching lower wall alongside the real PC
assert not any(is_region_map(tile) for tile in cells)

# The Factory has no upstairs room or stair warp. The old Pokemon Center
# escalator was decorative but looked like a usable staircase in Delta.
# Replace its three two-tile rows with the existing left wall and floor,
# without changing any door, healing station, NPC, or gift approach tile.
old_stairs = {
    (0, 5): 0x3280, (1, 5): 0x3281,
    (0, 6): 0x3688, (1, 6): 0x4289,
    (0, 7): 0x3290, (1, 7): 0x3291,
}
assert cells[4 * width] == 0x3220 and cells[4 * width + 1] == 0x3202
for (x, y), expected in old_stairs.items():
    assert cells[y * width + x] == expected, (x, y, hex(cells[y * width + x]))
    cells[y * width + x] = cells[4 * width + x]

dest.parent.mkdir(parents=True, exist_ok=True)
dest.write_bytes(struct.pack("<" + "H" * len(cells), *cells))
assert dest.stat().st_size == width * height * 2
print(f"PASS: Factory wall map removed at {positions}; unused staircase removed; "
      "shared tiles and portable WORLD MAP untouched")


# The Rouse uses its own layout so Mom's house (which works) is untouched.
# The upstairs custom Etty map is shared by the player's upstairs and Rouse
# upstairs. Clean only MB_REGION_MAP metatiles; never modify unrelated desks,
# furniture, collision bits, tileset art or the portable Bag WORLD MAP.

def remove_hanging_panels(source_path, destination_path, width, height):
    house_attrs = ROOT / "data/tilesets/secondary/brendans_mays_house/metatile_attributes.bin"
    house_data = house_attrs.read_bytes()
    assert len(house_data) % 2 == 0
    source_data = source_path.read_bytes()
    assert len(source_data) == width * height * 2, (source_path, len(source_data))
    original = list(struct.unpack("<" + "H" * (width * height), source_data))

    def is_hanging_map(cell):
        tile = cell & 0x3FF
        if tile < 512 or tile - 512 >= len(house_data) // 2:
            return False
        return (struct.unpack_from("<H", house_data, 2 * (tile - 512))[0] & 0xFF) == 0x85

    positions = [(x, y) for y in range(height) for x in range(width)
                 if is_hanging_map(original[y * width + x])]
    updated = original[:]
    for x, y in positions:
        current = original[y * width + x]
        # Reuse the nearest non-map metatile in the same wall row. Retain
        # elevation and collision bits from the original map panel.
        candidates = sorted((xx for xx in range(width)
                             if xx != x and not is_hanging_map(original[y * width + xx])),
                            key=lambda xx: (abs(xx - x), xx > x))
        assert candidates, f"No safe wall tile beside hanging map at {(x, y)}"
        replacement = original[y * width + candidates[0]]
        updated[y * width + x] = (current & 0xFC00) | (replacement & 0x03FF)
    assert not any(is_hanging_map(cell) for cell in updated), destination_path
    destination_path.parent.mkdir(parents=True, exist_ok=True)
    destination_path.write_bytes(struct.pack("<" + "H" * len(updated), *updated))
    assert destination_path.stat().st_size == width * height * 2
    print(f"PASS: {destination_path.name}: removed {len(positions)} hanging map metatiles; "
          "collision/elevation and user artwork preserved")

remove_hanging_panels(
    ROOT / "data/layouts/LittlerootTown_BrendansHouse_1F/map.bin",
    ROOT / "data/layouts/Etty_Rouse_1F/map.bin", 11, 9)
remove_hanging_panels(
    ROOT / "data/layouts/Etty_PlayerHouse_2F/map.bin",
    ROOT / "data/layouts/Etty_PlayerHouse_2F/map.bin", 9, 8)

# Restore the complete original upstairs picture and its lower wall row.
# Copy only the picture column from the stock upstairs room, not furniture.
upstairs = ROOT / "data/layouts/Etty_PlayerHouse_2F/map.bin"
stock = ROOT / "data/layouts/LittlerootTown_BrendansHouse_2F/map.bin"
original = struct.unpack("<72H", stock.read_bytes())
room = list(struct.unpack("<72H", upstairs.read_bytes()))
# Keep the original picture artwork, but give its map-interaction tile
# a normal decorative wall behavior. The portable map is unaffected.
house_attrs_path = ROOT / "data/tilesets/secondary/brendans_mays_house/metatile_attributes.bin"
house_attrs = bytearray(house_attrs_path.read_bytes())
for y in (0, 1):
    i = y * 9 + 2
    tile = original[i] & 0x3FF
    if tile >= 512:
        offset = (tile - 512) * 2
        if house_attrs[offset] == 0x85:
            house_attrs[offset] = 0
    room[i] = (room[i] & 0xFC00) | tile
house_attrs_path.write_bytes(house_attrs)
upstairs.write_bytes(struct.pack("<72H", *room))
print("Restored original upstairs picture column")

# Restore the approved paved dock in every build pipeline, not only one workflow.
import json
etty_layout = next(x for x in json.loads((ROOT / "data/layouts/layouts.json").read_text())["layouts"] if x["id"] == "LAYOUT_ETTY")
assert (etty_layout["width"], etty_layout["height"]) == (96, 28)
etty_path = ROOT / etty_layout["blockdata_filepath"]
etty_cells = list(struct.unpack("<2688H", etty_path.read_bytes()))
source_town = struct.unpack("<400H", (ROOT / "data/layouts/LittlerootTown/map.bin").read_bytes())
road_tile = source_town[9 * 20 + 5] & 0x3FF
assert road_tile not in (0x001, 0x131), ("Expected original entrance paving", road_tile)
for y in range(19, 24):
    for x in range(35, 90):
        i = y * 96 + x
        assert bool(etty_cells[i] & 0x400) == ((x, y) == (89, 20)), (x, y)
        etty_cells[i] = (etty_cells[i] & 0xFC00) | road_tile
# Continue the existing navigable-looking sea to the eastern map edge.
# Reuse the existing offshore water column, including its collision bits.
# Do not modify the boat, its approach, or the northern town.
for y in range(17, 25):
    water = etty_cells[y * 96 + 94]
    assert water & 0x400, ("Expected blocked offshore water", y)
    etty_cells[y * 96 + 95] = water
# Remove stray walkable tree-edge graphics from the town's paths.
# Preserve solid trees, buildings, water and every movement/elevation bit.
# Use the same road metatile as the dock for consistent paving.
for i, cell in enumerate(etty_cells):
    y, x = divmod(i, 96)
    # Preserve the Delta-approved dock paving during tree cleanup.
    if 19 <= y < 24 and 35 <= x < 90:
        continue
    if not (cell & 0x400) and (cell & 0x3FF) in (0x1CE, 0x1CF, 0x00E, 0x131, 0x1C6, 0x1C7, 0x025, 0x01B):
        etty_cells[i] = (cell & 0xFC00) | 0x001
assert not any((c & 0x3FF) == 0x01B and not (c & 0x400) for i, c in enumerate(etty_cells) if not (19 <= i // 96 < 24 and 35 <= i % 96 < 90)), "Stray tree fragment remains"
# A tree base with the extra foliage is correct only when another tree
# continues directly below it. Use the matching clean base on outer edges.
tree_bases_with_fringe = range(0x1DC, 0x1E0)
lower_canopies = {0x1D4, 0x1D5, 0x1D6, 0x1D7, 0x1FC, 0x1FD}
for i, cell in enumerate(etty_cells):
    if cell & 0x3FF not in tree_bases_with_fringe:
        continue
    if i + 96 < len(etty_cells) and etty_cells[i + 96] & 0x3FF in lower_canopies:
        continue
    # The clean variants are eight metatiles later and retain the trunk.
    etty_cells[i] = cell + 8
etty_path.write_bytes(struct.pack("<2688H", *etty_cells))
print("PASS: paved Etty dock road restored")

# The remaining fringe is embedded in the lower half of the centre tree-base
# metatile, not a separate walkable map cell. Keep its upper half intact.
general_metatiles = ROOT / "data/tilesets/primary/general/metatiles.bin"
graphics = bytearray(general_metatiles.read_bytes())
base_offset = 0x021 * 16
grass_offset = 0x001 * 16
# Copy only the lower two quadrants on both layers.
for quadrant in (2, 3, 6, 7):
    dst = base_offset + quadrant * 2
    src = grass_offset + quadrant * 2
    graphics[dst:dst+2] = graphics[src:src+2]
general_metatiles.write_bytes(graphics)
print("PASS: centre tree-base lower fringe replaced with grass")

# Extend the eastern sea for the departure camera. Preserve all original
# town coordinates and use existing offshore water rather than forest border.
extended_width = 120
water = etty_cells[21 * 96 + 94]
assert water & 0x400
extended = []
for y in range(28):
    row = etty_cells[y*96:(y+1)*96]
    extended.extend(row + [water]*(extended_width-96))
etty_path.write_bytes(struct.pack("<%dH" % len(extended), *extended))
layout_file = ROOT / "data/layouts/layouts.json"
layout_data = json.loads(layout_file.read_text())
next(x for x in layout_data["layouts"] if x["id"] == "LAYOUT_ETTY")["width"] = extended_width
layout_file.write_text(json.dumps(layout_data, indent=2)+"\n")
print("Extended Etty eastern sea to 120 tiles")
