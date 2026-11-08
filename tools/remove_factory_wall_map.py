#!/usr/bin/env python3
"""Remove the hanging WORLD MAP from the Etty Factory only.

The Factory shares PokemonCenter_1F artwork with other maps. Never change
shared tiles or the Bag WORLD MAP: give Factory private blockdata and replace
only the two physical map panels with an existing plain wall metatile.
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
# These two metatiles were previously displaced by the UTF-8 expansion.
# Both the giver's standing tile and the player's approach must have
# normal indoor elevation (3) and no collision.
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
plain_wall = cells[1 * width + 10]
assert not is_region_map(plain_wall), "Factory replacement is another wall map"
for x, y in positions:
    cells[y * width + x] = plain_wall
assert not any(is_region_map(tile) for tile in cells)
dest.parent.mkdir(parents=True, exist_ok=True)
dest.write_bytes(struct.pack("<" + "H" * len(cells), *cells))
assert dest.stat().st_size == width * height * 2
print(f"PASS: Factory wall map removed at {positions}; shared tiles and portable WORLD MAP untouched")
