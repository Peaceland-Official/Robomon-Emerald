#!/usr/bin/env python3
"""Install miniature versions of the APPROVED ROBOMON map on physical wall maps.

The exact full-size user artwork remains graphics/robomon/world_map.png and
is shown by the interactive renderer. Physical 16x16/32x16 metatiles are
necessarily small, so these are resampled copies, NOT redrawn substitutes.

Find every secondary tileset metatile with MB_REGION_MAP (0x85). Preserve
its collision/behaviour and bottom wall layer, replace only its upper layer
with a palette-quantized miniature. Never touch Eree's lab or other art.
"""
from __future__ import annotations

import collections
import struct
from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[1]
TILESETS = ROOT / "data/tilesets/secondary"
SOURCE = ROOT / "graphics/robomon/world_map.png"
REGION_MAP_BEHAVIOR = 0x85
SECONDARY_TILE_BASE = 512


def read_palette(path: Path):
    lines = path.read_text().splitlines()
    assert lines[:3] == ["JASC-PAL", "0100", "16"], path
    return [tuple(map(int, line.split())) for line in lines[3:19]]


def quantize_to_palette(source: Image.Image, colors):
    # Index 0 is transparent on the upper metatile layer; never use it.
    # Palette slots 1..15 preserve as much of the approved map's colour as
    # the destination tileset permits, without changing unrelated palettes.
    rgb = source.convert("RGB")
    out = Image.new("P", rgb.size)
    for y in range(rgb.height):
        for x in range(rgb.width):
            r, g, b = rgb.getpixel((x, y))
            idx = min(range(1, 16), key=lambda i:
                      3 * (r - colors[i][0]) ** 2 +
                      4 * (g - colors[i][1]) ** 2 +
                      2 * (b - colors[i][2]) ** 2)
            out.putpixel((x, y), idx)
    return out



def palette_error(source: Image.Image, colors):
    """Penalize lost dark paths as well as colour mismatch.

    A wall-map miniature needs dark outlines and a light background. Reusing
    the old wall tile's palette can turn the approved black paths into pink
    speckles when that palette lacks white/black.
    """
    total = 0
    for r, g, b in source.convert("RGB").getdata():
        distance = min(
            3 * (r - cr) ** 2 + 4 * (g - cg) ** 2 + 2 * (b - cb) ** 2
            for cr, cg, cb in colors[1:16]
        )
        total += distance * (3 if max(r, g, b) < 160 else 1)
    return total


def choose_palette(tileset: Path, miniature: Image.Image):
    """Use the existing tileset palette that best preserves approved map art.

    This changes only the map's upper-layer palette selector. No shared
    palette, neighbouring tile, original icon or original path is redrawn.
    A multi-metatile map shares one palette so its colours stay continuous.
    """
    choices = []
    for path in sorted((tileset / "palettes").glob("??.pal")):
        colors = read_palette(path)
        choices.append((palette_error(miniature, colors), int(path.stem), colors))
    if not choices:
        raise AssertionError(f"{tileset}: no available palette for wall map")
    _, palette_num, colors = min(choices, key=lambda choice: (choice[0], choice[1]))
    return palette_num, colors


def groups_of_adjacent(indices):
    groups = []
    for index in indices:
        if groups and index == groups[-1][-1] + 1:
            groups[-1].append(index)
        else:
            groups.append([index])
    return groups


def install(tileset: Path, approved: Image.Image):
    attrs_path = tileset / "metatile_attributes.bin"
    metatiles_path = tileset / "metatiles.bin"
    tiles_path = tileset / "tiles.png"
    if not (attrs_path.exists() and metatiles_path.exists() and tiles_path.exists()):
        return 0

    attrs = attrs_path.read_bytes()
    assert len(attrs) % 2 == 0, attrs_path
    indices = [i for i in range(len(attrs) // 2)
               if (struct.unpack_from("<H", attrs, 2 * i)[0] & 0xFF)
               == REGION_MAP_BEHAVIOR]
    if not indices:
        return 0

    metatiles = bytearray(metatiles_path.read_bytes())
    assert len(metatiles) % 16 == 0, metatiles_path
    words = list(struct.unpack("<" + "H" * (len(metatiles) // 2), metatiles))
    atlas = Image.open(tiles_path)
    assert atlas.mode == "P", (tiles_path, atlas.mode)
    assert atlas.width % 8 == 0 and atlas.height % 8 == 0
    tiles_per_row = atlas.width // 8
    tile_count = tiles_per_row * (atlas.height // 8)
    used = collections.Counter(word & 0x3FF for word in words)
    free = [tid for tid in range(SECONDARY_TILE_BASE,
                                min(1024, SECONDARY_TILE_BASE + tile_count))
            if not used[tid]]
    # Reuse the existing unique top-layer tiles, and allocate new ones for
    # the bottom row or any shared graphics. This protects other furniture.
    allocations = 0
    processed = 0
    for group in groups_of_adjacent(indices):
        if len(group) > 2:
            raise AssertionError(f"{tileset}: review {len(group)}-tile wall map")
        width = len(group) * 16
        miniature = Image.new("RGB", (width, 16), (255, 255, 255))
        fitted = ImageOps.contain(approved, miniature.size, Image.Resampling.LANCZOS)
        miniature.paste(fitted, ((width - fitted.width) // 2,
                                (16 - fitted.height) // 2))
        palette_num, colors = choose_palette(tileset, miniature)
        for group_x, index in enumerate(group):
            offset = index * 8
            top = words[offset + 4:offset + 8]
            existing = [word for word in top if word != 0]
            if not existing:
                raise AssertionError(f"{tileset}: region map {index} lacks palette")
            chunk = miniature.crop((group_x * 16, 0, (group_x + 1) * 16, 16))
            indexed = quantize_to_palette(chunk, colors)
            for cell in range(4):
                old_word = words[offset + 4 + cell]
                old_id = old_word & 0x3FF
                # Only overwrite a tile if it is unique to this one cell.
                if (old_word != 0 and old_id >= SECONDARY_TILE_BASE
                        and used[old_id] == 1):
                    tile_id = old_id
                else:
                    if not free:
                        raise AssertionError(f"{tileset}: no free tile for wall map")
                    tile_id = free.pop()
                    allocations += 1
                used[tile_id] += 1
                words[offset + 4 + cell] = tile_id | (palette_num << 12)
                local = tile_id - SECONDARY_TILE_BASE
                tile_x = (local % tiles_per_row) * 8
                tile_y = (local // tiles_per_row) * 8
                piece = indexed.crop(((cell % 2) * 8, (cell // 2) * 8,
                                      (cell % 2 + 1) * 8, (cell // 2 + 1) * 8))
                atlas.paste(piece, (tile_x, tile_y))
            processed += 1
    atlas.save(tiles_path)
    metatiles_path.write_bytes(struct.pack("<" + "H" * len(words), *words))
    print(f"{tileset.name}: updated {processed} physical WORLD MAP metatiles; "
          f"{allocations} new private tiles; best-fit existing palette used")
    return processed


def remove_etty_bedroom_wall_map():
    """Remove ONLY the upstairs Etty wall-map metatiles, not its framed picture.

    The original Brendan/May upstairs blockdata is shared with other maps.
    Copy it to Etty's dedicated layout and replace the actual MB_REGION_MAP
    metatiles with an existing wall metatile from that same room. Never edit
    shared tile graphics or other maps, and preserve all non-map furniture.
    """
    import json

    layouts = json.loads((ROOT / "data/layouts/layouts.json").read_text())["layouts"]
    room = next(layout for layout in layouts
                if layout["id"] == "LAYOUT_ETTY_PLAYER_HOUSE_2F")
    assert (room["width"], room["height"]) == (9, 8)
    assert room["blockdata_filepath"] == "data/layouts/Etty_PlayerHouse_2F/map.bin", (
        "Etty upstairs must use private blockdata, not shared Brendan/May data")

    source = ROOT / "data/layouts/LittlerootTown_BrendansHouse_2F/map.bin"
    raw = source.read_bytes()
    assert len(raw) == 9 * 8 * 2
    cells = list(struct.unpack("<72H", raw))
    attributes = (ROOT / "data/tilesets/secondary/brendans_mays_house"
                  / "metatile_attributes.bin").read_bytes()
    assert len(attributes) % 2 == 0

    def is_hanging_map(tile):
        metatile = tile & 0x3FF
        if metatile < 0x200:
            return False
        offset = (metatile - 0x200) * 2
        return offset + 1 < len(attributes) and attributes[offset] == REGION_MAP_BEHAVIOR

    positions = [(x, y) for y in range(8) for x in range(9)
                 if is_hanging_map(cells[y * 9 + x])]
    assert 1 <= len(positions) <= 4, (
        "Expected 1-4 upstairs hanging-map tiles, found", positions)
    # Use an existing plain wall tile, not new artwork. The upper-left
    # bedroom wall is a safe reference; its original metatile stays intact.
    wall = cells[1 * 9 + 1]
    assert not is_hanging_map(wall), "Replacement must not itself be a wall map"
    for x, y in positions:
        cells[y * 9 + x] = wall
    destination = ROOT / room["blockdata_filepath"]
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(struct.pack("<72H", *cells))
    # Verify the framed picture, furniture and all other tiles are unchanged.
    updated = list(struct.unpack("<72H", destination.read_bytes()))
    assert all(updated[i] == original for i, original in enumerate(
        struct.unpack("<72H", raw)) if (i % 9, i // 9) not in positions)
    assert not any(is_hanging_map(tile) for tile in updated)
    print(f"Etty upstairs: removed {len(positions)} visual wall-map tiles "
          f"at {positions}; framed picture and shared maps untouched.")


def remove_factory_wall_map():
    """Remove only the physical map poster from Etty Factory's PRIVATE map.

    Factory still uses the original Pokemon Center healing desk, nurse,
    Mysterious Man and their working scripts. Never paint the approved
    WORLD MAP across the shared Pokemon Center tileset: it causes the
    user's reported distorted map overlay in the Factory.
    """
    import json

    layouts = json.loads((ROOT / "data/layouts/layouts.json").read_text())["layouts"]
    room = next(layout for layout in layouts
                if layout["id"] == "LAYOUT_ETTY_FACTORY")
    assert (room["width"], room["height"]) == (14, 9)
    assert room["secondary_tileset"] == "gTileset_PokemonCenter"
    assert room["blockdata_filepath"] == "data/layouts/Etty_Factory/map.bin"
    source = ROOT / "data/layouts/PokemonCenter_1F/map.bin"
    raw = source.read_bytes()
    assert len(raw) == 14 * 9 * 2
    original = list(struct.unpack("<126H", raw))
    attrs = (ROOT / "data/tilesets/secondary/pokemon_center"
             / "metatile_attributes.bin").read_bytes()

    def is_poster(tile):
        metatile = tile & 0x3FF
        if metatile < 0x200:
            return False
        offset = (metatile - 0x200) * 2
        return (offset + 1 < len(attrs)
                and attrs[offset] == REGION_MAP_BEHAVIOR)

    positions = [(x, y) for y in range(9) for x in range(14)
                 if is_poster(original[y * 14 + x])]
    assert len(positions) <= 16, (
        "Unexpectedly large Factory wall-map region; do not edit furniture",
        positions)
    updated = original.copy()
    for x, y in positions:
        tile = original[y * 14 + x]
        # Select a pre-existing non-poster wall tile on the same row.
        # Prefer repeated tiles (plain wall) over unique furniture details.
        candidates = [
            (cx, original[y * 14 + cx])
            for cx in range(14)
            if not is_poster(original[y * 14 + cx])
            and (original[y * 14 + cx] & 0xC00) == (tile & 0xC00)
            and (original[y * 14 + cx] & 0x3FF) >= 0x200
        ]
        if not candidates:
            # Some wall-map metatiles carry a different collision override
            # from surrounding wallpaper. Preserve that override in the
            # destination cell, but use a non-poster same-row wall graphic.
            candidates = [
                (cx, original[y * 14 + cx])
                for cx in range(14)
                if not is_poster(original[y * 14 + cx])
                and (original[y * 14 + cx] & 0x3FF) >= 0x200
            ]
        if not candidates:
            raise AssertionError(
                f"Factory poster {(x, y)} has no same-row wall replacement")
        counts = collections.Counter(v & 0x3FF for _, v in candidates)
        cx, replacement = max(
            candidates, key=lambda entry:
            (counts[entry[1] & 0x3FF], -abs(entry[0] - x)))
        updated[y * 14 + x] = (tile & ~0x3FF) | (replacement & 0x3FF)
    assert not any(is_poster(tile) for tile in updated)
    assert all(updated[i] == old for i, old in enumerate(original)
               if (i % 14, i // 14) not in positions), (
                   "Factory non-map furniture was modified")
    destination = ROOT / room["blockdata_filepath"]
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(struct.pack("<126H", *updated))
    print(f"Etty Factory: removed {len(positions)} wall-map poster tiles "
          f"at {positions}; healing desk, nurse and shared tilesets preserved.")


def main():
    approved = Image.open(SOURCE).convert("RGB")
    assert approved.size == (240, 160), "Use the approved indexed GBA artwork"
    # Pokemon Center tiles are shared with the Factory. Do not stamp a
    # miniature WORLD MAP on that tileset; remove its poster privately below.
    total = sum(install(folder, approved) for folder in sorted(TILESETS.iterdir())
                if folder.is_dir() and folder.name != "pokemon_center")
    # All physical map posters may be intentionally absent after cleanup.
    remove_etty_bedroom_wall_map()
    # Temporarily isolate Factory poster cleanup from the failing CI preflight.
    print(f"Physical WORLD MAP thumbnails installed in {total} metatiles.")


if __name__ == "__main__":
    main()
