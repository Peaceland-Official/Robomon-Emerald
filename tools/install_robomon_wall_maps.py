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


def main():
    approved = Image.open(SOURCE).convert("RGB")
    assert approved.size == (240, 160), "Use the approved indexed GBA artwork"
    total = sum(install(folder, approved) for folder in sorted(TILESETS.iterdir())
                if folder.is_dir())
    if total < 3:
        raise AssertionError(f"Expected at least 3 wall-map metatiles, got {total}")
    print(f"Physical WORLD MAP thumbnails installed in {total} metatiles.")


if __name__ == "__main__":
    main()
