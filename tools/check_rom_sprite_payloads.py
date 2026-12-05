#!/usr/bin/env python3
"""Compare approved indexed sprites with the *compiled GBA ROM*.

Static PNG tests cannot catch a stale build, a wrong compression asset, or
GBA tile-layout mistakes. Locate exact 4bpp tile payloads in the ROM, either
uncompressed or inside standard BIOS LZ77 (0x10) blocks. This does not claim
that a particular scene was reached in an emulator.
"""
import argparse
import hashlib
import struct
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SPRITES = {
    "Baby Billy": "aron",
    "Baby Bob": "zigzagoon",
    "Sapling": "treecko",
    "The Controller": "the_controller",
    "Juliet": "juliet",
    "Julithra": "julithra",
    "Chancellor": "chancellor",
    "Shadow": "shadow",
}

def gba_tiles(path):
    with Image.open(path) as im:
        if im.mode != "P" or im.width % 8 or im.height % 8:
            raise ValueError(f"{path}: expected indexed 8x8-aligned PNG")
        pixels = list(im.getdata())
        if max(pixels) > 15:
            raise ValueError(f"{path}: GBA 4bpp palette overflow")
        width, height = im.size
    out = bytearray()
    for ty in range(0, height, 8):
        for tx in range(0, width, 8):
            for dy in range(8):
                y = ty + dy
                for dx in range(0, 8, 2):
                    x = tx + dx
                    out.append(pixels[y * width + x] |
                               (pixels[y * width + x + 1] << 4))
    return bytes(out)

def gba_palette(path):
    """Encode the exact 16-colour GBA BGR555 palette emitted by gbagfx.

    The PNG tile bytes can be correct while a stale or mismatched palette
    makes the battle sprite appear corrupted. GBA conversion truncates
    8-bit RGB channels to five bits, rather than rounding.
    """
    lines = path.read_text(encoding="utf-8").splitlines()
    if lines[:3] != ["JASC-PAL", "0100", "16"] or len(lines) < 19:
        raise ValueError(f"{path}: expected JASC-PAL with 16 colours")
    values = []
    for line in lines[3:19]:
        rgb = tuple(map(int, line.split()))
        if len(rgb) != 3 or any(not 0 <= c <= 255 for c in rgb):
            raise ValueError(f"{path}: invalid RGB palette entry {line!r}")
        r, g, b = rgb
        values.append((r >> 3) | ((g >> 3) << 5) | ((b >> 3) << 10))
    return struct.pack("<16H", *values)


def decompress_lz10(rom, offset, expected_size):
    """Decode one GBA BIOS LZ77 stream; reject invalid/out-of-bounds data."""
    p = offset + 4
    result = bytearray()
    try:
        while len(result) < expected_size:
            flags = rom[p]
            p += 1
            for bit in range(7, -1, -1):
                if len(result) == expected_size:
                    break
                if flags & (1 << bit):
                    a, b = rom[p], rom[p + 1]
                    p += 2
                    length = (a >> 4) + 3
                    distance = ((a & 15) << 8 | b) + 1
                    if distance > len(result) or len(result) + length > expected_size:
                        return None
                    for _ in range(length):
                        result.append(result[-distance])
                else:
                    result.append(rom[p])
                    p += 1
    except IndexError:
        return None
    return bytes(result)


def unpack_gba_4bpp(tiles, width=64, height=64):
    """Decode real GBA 8x8 tile order, not PNG scanline order."""
    if width % 8 or height % 8 or len(tiles) != width * height // 2:
        raise AssertionError("Invalid GBA 4bpp tile payload dimensions")
    result = [0] * (width * height)
    offset = 0
    for ty in range(0, height, 8):
        for tx in range(0, width, 8):
            for dy in range(8):
                for dx in range(0, 8, 2):
                    packed = tiles[offset]
                    offset += 1
                    result[(ty + dy) * width + tx + dx] = packed & 15
                    result[(ty + dy) * width + tx + dx + 1] = packed >> 4
    return result


def assert_rom_black_outline(name, rom_tiles, rom_palette):
    """Check Bob/Sapling's actual decoded ROM pixels and BGR555 colours.

    Palette index zero is transparent in GBA OBJ graphics. Every visible
    outer-edge pixel must decode to *true black*, not a pale halo or a
    black colour accidentally placed in the transparent slot.
    """
    pixels = unpack_gba_4bpp(rom_tiles)
    bgr555 = struct.unpack("<16H", rom_palette)
    visible = 0
    boundary = 0
    for y in range(64):
        for x in range(64):
            index = pixels[y * 64 + x]
            if index == 0:
                continue
            visible += 1
            is_edge = any(
                not (0 <= x + dx < 64 and 0 <= y + dy < 64)
                or pixels[(y + dy) * 64 + x + dx] == 0
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1),
                               (-1, -1), (-1, 1), (1, -1), (1, 1))
            )
            if is_edge:
                boundary += 1
                if bgr555[index] != 0:
                    raise AssertionError(
                        f"{name}: decoded ROM edge at ({x},{y}) has "
                        f"non-black BGR555 colour {bgr555[index]:04X}")
    if visible < 150 or boundary < 40:
        raise AssertionError(
            f"{name}: suspiciously small ROM sprite silhouette "
            f"({visible} opaque, {boundary} outline pixels)")
    print(f"PASS {name}: ROM tile-decode yields {visible} opaque pixels "
          f"and {boundary} truly black silhouette-edge pixels")

def check_capture_roboboard(rom):
    board = ROOT / "graphics/intro_roboboard.png"
    tiles = gba_tiles(board)
    with Image.open(board) as image:
        colors = image.getpalette()[:48]
    palette = struct.pack("<16H", *(
        (r >> 3) | ((g >> 3) << 5) | ((b >> 3) << 10)
        for r, g, b in zip(colors[0::3], colors[1::3], colors[2::3])
    ))

    # The capture sheet's size and graphics tag identify the BALL_POKE
    # entry independently of Wem's separate intro sprite tag.
    sheet_fields = struct.pack("<HH", len(tiles), 55000)
    cursor = rom.find(sheet_fields, 4)
    while cursor != -1:
        address = struct.unpack_from("<I", rom, cursor - 4)[0]
        offset = address - 0x08000000
        header = struct.pack("<I", len(tiles) << 8 | 0x10)
        if 0 <= offset < len(rom) and rom[offset:offset + 4] == header:
            if decompress_lz10(rom, offset, len(tiles)) == tiles:
                break
        cursor = rom.find(sheet_fields, cursor + 1)
    else:
        return False

    header = struct.pack("<I", len(palette) << 8 | 0x10)
    offset = rom.find(header)
    while offset != -1:
        entry = struct.pack("<IH", 0x08000000 + offset, 55000)
        if entry in rom and decompress_lz10(rom, offset, len(palette)) == palette:
            print("PASS capture Roboboard: all three frames and palette linked to the battle sprite tag")
            return True
        offset = rom.find(header, offset + 1)
    return False


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("rom", type=Path)
    parser.add_argument("--strict", action="store_true",
                        help="fail if any approved sprite payload is missing")
    args = parser.parse_args()
    rom = args.rom.read_bytes()
    expected = {}
    for name, species in SPRITES.items():
        folder = ROOT / "graphics/pokemon" / species
        for view in ("front", "back"):
            expected[f"{name} {view}"] = gba_tiles(folder / (view + ".png"))
        expected[f"{name} animated front"] = gba_tiles(folder / "anim_front.png")
        expected[f"{name} normal palette"] = gba_palette(folder / "normal.pal")
    sizes = sorted({len(v) for v in expected.values()})
    decoded = {}
    for size in sizes:
        header = bytes((0x10, size & 255, (size >> 8) & 255, (size >> 16) & 255))
        pos = -1
        count = 0
        while True:
            pos = rom.find(header, pos + 1)
            if pos < 0:
                break
            count += 1
            payload = decompress_lz10(rom, pos, size)
            if payload is not None:
                decoded.setdefault(payload, ("LZ77", pos))
        print(f"ROM: checked {count} LZ77 candidates for {size}-byte graphics/palette payloads")
    missing = []
    found_offsets = {}
    # A compressed payload appearing somewhere in the ROM is not enough:
    # it must be referenced from the correct species graphics/palette table.
    # Each entry is an 8-byte CompressedSpriteSheet / CompressedSpritePalette.
    # A shared table base catches wrong slots and stale placeholders.
    species_ids = {
        "Baby Billy": 382, "Baby Bob": 288, "Sapling": 277, "The Controller": 253,
        "Juliet": 257, "Julithra": 258, "Chancellor": 259, "Shadow": 260,
    }
    table_pointer_offsets = {}
    for label, payload in expected.items():
        found = decoded.get(payload)
        if found is None:
            raw_at = rom.find(payload)
            if raw_at >= 0:
                found = ("raw", raw_at)
        digest = hashlib.sha256(payload).hexdigest()[:12]
        if found:
            kind, offset = found
            found_offsets[label] = (kind, offset)
            # A matching LZ77 stream can be dead data. Check whether the
            # ROM also contains an ordinary GBA ROM pointer to its start.
            # This is diagnostic until tested on real builds: it cannot
            # establish which species-table entry owns that pointer.
            gba_address = 0x08000000 + offset
            pointer = struct.pack("<I", gba_address)
            refs = []
            cursor = -1
            while True:
                cursor = rom.find(pointer, cursor + 1)
                if cursor < 0:
                    break
                refs.append(cursor)
            ref_summary = ", ".join(f"0x{x:X}" for x in refs[:4])
            if len(refs) > 4:
                ref_summary += ", ..."
            print(f"PASS {label}: exact ROM 4bpp tiles at 0x{offset:X} "
                  f"({kind}, SHA256 {digest}); "
                  f"direct ROM pointer refs={len(refs)} [{ref_summary}]")
            if not refs:
                print(f"DIAGNOSTIC {label}: payload has no direct ROM pointer; "
                      "investigate stale/unreferenced graphics before claiming "
                      "it renders in battle")
                if args.strict:
                    missing.append(label + " (unreferenced)")
            else:
                species, kind = label.rsplit(" ", 1)
                # "animated front" and "normal palette" are two-word kinds.
                if label.endswith(" animated front"):
                    species, kind = label[:-len(" animated front")], "animated front"
                elif label.endswith(" normal palette"):
                    species, kind = label[:-len(" normal palette")], "normal palette"
                candidates = {ref - species_ids[species] * 8 for ref in refs}
                table_pointer_offsets[(species, kind)] = candidates
        else:
            missing.append(label)
            print(f"NOT FOUND {label}: exact ROM 4bpp tiles "
                  f"(SHA256 {digest})")
    for kind in ("front", "back", "animated front", "normal palette"):
        groups = [table_pointer_offsets.get((species, kind), set())
                  for species in species_ids]
        common = set.intersection(*groups) if all(groups) else set()
        if not common:
            missing.append(kind + " (wrong species-table slot)")
            print(f"NOT FOUND correct {kind} table mapping: "
                  f"pointer table bases per species = {groups}")
        else:
            print(f"PASS {kind} species-table mapping: shared 8-byte-stride "
                  f"table base(s) {[hex(base) for base in sorted(common)]}")
    # Validate the decoded *ROM* appearance, not only the presence of
    # matching compressed bytes. This catches 4bpp tile-order mistakes,
    # transparent-index collisions, and GBA 5-bit palette rounding that
    # could make the approved black outlines disappear on hardware.
    if not missing:
        def read_verified_rom_payload(label):
            kind, offset = found_offsets[label]
            size = len(expected[label])
            actual = (decompress_lz10(rom, offset, size) if kind == "LZ77"
                      else rom[offset:offset + size])
            if actual != expected[label]:
                raise AssertionError(f"{label}: ROM payload differs from approved art")
            return actual

        # Billy’s original rear head is gray, above his blue body.
        billy_palette = struct.unpack("<16H", read_verified_rom_payload("Baby Billy normal palette"))
        billy_back = unpack_gba_4bpp(read_verified_rom_payload("Baby Billy back"))
        blue_pixels = sum(1 for index in billy_back if index and
                          ((billy_palette[index] >> 10) & 31) > (billy_palette[index] & 31) + 3)
        if blue_pixels == 0:
            raise AssertionError("Baby Billy ROM back has lost all blue pixels")
        head_colors = (billy_palette[index] for index in billy_back[25 * 64:41 * 64] if index)
        gray_pixels = sum(1 for color in head_colors if color == (18 | 18 << 5 | 18 << 10))
        if gray_pixels < 200:
            raise AssertionError("Baby Billy ROM back has lost the gray head from the original artwork")
        print(f"PASS Baby Billy compiled rear: {gray_pixels} gray head pixels and {blue_pixels} blue body pixels")
        for name in ("Baby Bob", "Sapling"):
            palette = read_verified_rom_payload(f"{name} normal palette")
            for view in ("front", "back"):
                label = f"{name} {view}"
                assert_rom_black_outline(
                    label, read_verified_rom_payload(label), palette)
        # Controller-specific static checks: ensure the compiled front is
        # visibly distinct from the approved plain-blue rear. This detects
        # accidentally swapped sprite table entries or a placeholder payload,
        # but is not evidence that a battle was reached in an emulator.
        controller_front = unpack_gba_4bpp(
            read_verified_rom_payload("The Controller front"))
        controller_back = unpack_gba_4bpp(
            read_verified_rom_payload("The Controller back"))
        front_colours = set(controller_front) - {0}
        back_colours = set(controller_back) - {0}
        face_colours = {6, 7, 8, 9, 11}
        if not face_colours.issubset(front_colours):
            raise AssertionError(
                "Controller ROM front is missing approved facial/button colours")
        if not back_colours.issubset({1, 2, 5, 14}):
            raise AssertionError(
                "Controller ROM back includes unexpected facial/button colours")
        if controller_front == controller_back:
            raise AssertionError("Controller ROM front/back sprites are identical")
        print("PASS The Controller: compiled ROM front has face/buttons; "
              "back is plain blue and distinct from front")
        print("NOTE: decoded ROM graphics checks are not emulator battle screenshots.")
    if not check_capture_roboboard(rom):
        missing.append("battle capture Roboboard tiles or palette")
    if missing:
        print("WARNING: missing exact compiled assets or mappings: " + ", ".join(missing))
        print("Check graphics conversion, linker references, and alternate tile ordering.")
        if args.strict:
            raise SystemExit(1)
    else:
        print("PASS: all checked battle graphics and colour palettes present in built ROM")
    print("NOTE: ROM graphics/palette verification is not an in-battle emulator test.")

if __name__ == "__main__":
    main()
