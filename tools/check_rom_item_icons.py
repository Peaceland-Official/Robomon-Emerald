#!/usr/bin/env python3
"""Check the six approved ROBOMON item icons in the COMPILED GBA ROM.

The Bag and RoboMart Buy screen share gItemIconTable and the icon decoder.
PNG-only tests miss stale builds, wrong item-table pointers, or malformed LZ77
payloads. This check validates both image AND palette pointers at their real
species-independent item indices. It does not claim an in-game Buy test.
"""
import re
import struct
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
ICONS = {
    "ITEM_POKE_BALL": "roboboard",
    "ITEM_POTION": "normal_oil",
    "ITEM_SUPER_POTION": "good_oil",
    "ITEM_HYPER_POTION": "delicious_oil",
    "ITEM_REVIVE": "de_ruster",
    "ITEM_RARE_CANDY": "gear",
}


def item_ids():
    source = (ROOT / "include/constants/items.h").read_text()
    enum = source.split("enum {", 1)[1].split("ITEMS_COUNT", 1)[0]
    enum = re.sub(r"//[^\n]*", "", enum)
    names = [name.strip() for name in enum.split(",") if name.strip()]
    assert len(names) == len(set(names)), "Duplicate item IDs"
    return {name: index for index, name in enumerate(names)}


def gba_tiles(path):
    with Image.open(path) as im:
        assert im.mode == "P" and im.size == (32, 32), path
        pixels = list(im.getdata())
    assert max(pixels) < 16, path
    out = bytearray()
    for ty in range(0, 32, 8):
        for tx in range(0, 32, 8):
            for y in range(8):
                for x in range(0, 8, 2):
                    i = (ty + y) * 32 + tx + x
                    out.append(pixels[i] | (pixels[i + 1] << 4))
    assert len(out) == 0x200
    return bytes(out)


def gba_palette(path):
    lines = path.read_text().splitlines()
    assert lines[:3] == ["JASC-PAL", "0100", "16"], path
    assert len(lines[3:]) == 16, path
    colors = []
    for line in lines[3:]:
        r, g, b = map(int, line.split())
        assert all(0 <= channel <= 255 for channel in (r, g, b))
        colors.append((r >> 3) | ((g >> 3) << 5) | ((b >> 3) << 10))
    return struct.pack("<16H", *colors)


def decode_lz10(rom, offset, expected_size):
    if rom[offset:offset + 4] != bytes((0x10, expected_size & 255,
                                       (expected_size >> 8) & 255, 0)):
        return None
    pos = offset + 4
    out = bytearray()
    try:
        while len(out) < expected_size:
            flags = rom[pos]
            pos += 1
            for bit in range(7, -1, -1):
                if len(out) == expected_size:
                    break
                if flags & (1 << bit):
                    a, b = rom[pos], rom[pos + 1]
                    pos += 2
                    count = (a >> 4) + 3
                    distance = ((a & 15) << 8 | b) + 1
                    if distance > len(out) or len(out) + count > expected_size:
                        return None
                    for _ in range(count):
                        out.append(out[-distance])
                else:
                    out.append(rom[pos])
                    pos += 1
    except IndexError:
        return None
    return bytes(out)


def find_payloads(rom, expected, size):
    header = bytes((0x10, size & 255, (size >> 8) & 255, 0))
    wanted = set(expected.values())
    found = {payload: [] for payload in wanted}
    start = 0
    while True:
        offset = rom.find(header, start)
        if offset == -1:
            break
        start = offset + 1
        decoded = decode_lz10(rom, offset, size)
        if decoded in wanted:
            found[decoded].append(offset)
    return found


def all_positions(haystack, needle):
    start = 0
    while True:
        pos = haystack.find(needle, start)
        if pos == -1:
            break
        yield pos
        start = pos + 1


def main(rom_path):
    rom = Path(rom_path).read_bytes()
    ids = item_ids()
    assert all(name in ids for name in ICONS)
    graphics = {}
    palettes = {}
    for item, name in ICONS.items():
        folder = ROOT / "graphics/robomon/item_icons"
        graphics[item] = gba_tiles(folder / (name + ".png"))
        palettes[item] = gba_palette(folder / (name + ".pal"))
    gfx_offsets = find_payloads(rom, graphics, 0x200)
    pal_offsets = find_payloads(rom, palettes, 0x20)
    table_bases = None
    for item in ICONS:
        graphic_matches = gfx_offsets[graphics[item]]
        palette_matches = pal_offsets[palettes[item]]
        assert graphic_matches, f"{item}: compiled 32x32 image missing or corrupt"
        assert palette_matches, f"{item}: compiled 16-colour palette missing or corrupt"
        candidates = set()
        for gfx_offset in graphic_matches:
            for pal_offset in palette_matches:
                pair = struct.pack("<II", 0x08000000 + gfx_offset,
                                   0x08000000 + pal_offset)
                for pointer_at in all_positions(rom, pair):
                    base = pointer_at - ids[item] * 8
                    if 0 <= base and base + (len(ids) + 1) * 8 <= len(rom):
                        candidates.add(base)
        assert candidates, f"{item}: image/palette not linked in gItemIconTable"
        table_bases = candidates if table_bases is None else table_bases & candidates
        assert table_bases, f"{item}: item-table index is incorrect"
        print(f"PASS {item}: 512-byte icon, 32-byte palette, item-table pointers")
    print(f"PASS: all six approved icons share compiled gItemIconTable at "
          f"{[hex(x) for x in sorted(table_bases)]}")
    print("NOTE: actual RoboMart Buy/Bag UI must still be verified in mGBA.")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: check_rom_item_icons.py compiled.gba")
    main(sys.argv[1])
