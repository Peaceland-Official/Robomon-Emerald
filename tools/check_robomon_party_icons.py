#!/usr/bin/env python3
"""Check real 32x64 ROBOMON party icons, runtime palette and compiled ROM.

Uses the existing approved character drawings only. A 64x64 battle sprite
is NOT a valid 32x32 party icon; both 32x32 animation frames must be
present and must use the icon palette selected by src/pokemon_icon.c.
"""
import argparse
import struct
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
ICONS = (
    ("Baby Billy", "aron", 382, 2),
    ("Baby Bob", "zigzagoon", 288, 2),
    ("Sapling", "treecko", 277, 1),
    ("Civilian", "civillian", 254, 3),
    ("Baby Civillian", "baby_civillian", 270, 3),
    ("Baby Tricky", "baby_tricky", 271, 3),
    ("Tricky", "tricky", 272, 3),
    ("Prower", "prower", 255, 2),
    ("Juliet", "juliet", 257, 1),
    ("Julithra", "julithra", 258, 2),
    ("Chancellor", "chancellor", 259, 0),
    ("Shadow", "shadow", 260, 2),
)


def gba_tiles(im):
    pixels = list(im.getdata())
    width, height = im.size
    result = bytearray()
    for ty in range(0, height, 8):
        for tx in range(0, width, 8):
            for dy in range(8):
                for dx in range(0, 8, 2):
                    i = (ty + dy) * width + tx + dx
                    result.append(pixels[i] | (pixels[i + 1] << 4))
    return bytes(result)


def all_offsets(haystack, needle):
    result, offset = [], -1
    while True:
        offset = haystack.find(needle, offset + 1)
        if offset == -1:
            return result
        result.append(offset)


def check_icon_sprite_lifetime():
    # Source guard for a real party/box corruption bug: CreateSprite retains
    # the template pointer and uses the image size when releasing OBJ tiles.
    # A stack template or unchecked MAX_SPRITES can corrupt sprite memory.
    source = (ROOT / "src/pokemon_icon.c").read_text()
    body = source.split(
        "static u8 CreateMonIconSprite(struct MonIconSpriteTemplate *iconTemplate, s16 x, s16 y, u8 subpriority)\n{",
        1,
    )[1].split("\n}", 1)[0]
    assert "sMonIconLiveTemplates[MAX_SPRITES]" in source
    assert "sMonIconLiveImages[MAX_SPRITES]" in source
    assert "spriteTemplate = &sMonIconLiveTemplates[spriteId];" in body
    assert "spriteTemplate->images = &sMonIconLiveImages[spriteId];" in body
    assert "struct SpriteTemplate spriteTemplate =" not in body
    # Missing palettes must never wrap 0xFF to slot 15 and recolour icons.
    assert "IndexOfSpritePaletteTag(iconTemplate->paletteTag) == 0xFF" in body
    assert "LoadSpritePalette(&gMonIconPaletteTable[paletteIndex]);" in body
    assert "#define MON_ICON_VALID_PALETTES 4" in source
    assert "if (paletteIndex >= MON_ICON_VALID_PALETTES)" in body
    # Species must use actual palette assets to avoid corrupting OBJ palettes.
    assert "ARRAY_COUNT(gMonIconPaletteTable)" not in source
    assert source.count("MON_ICON_VALID_PALETTES") >= 5
    palette_index_table = source.split("const u8 gMonIconPaletteIndices[] =", 1)[1].split(
        "const struct SpritePalette gMonIconPaletteTable", 1)[0]
    import re
    indices = dict(re.findall(r"\[(SPECIES_\w+)\]\s*=\s*(\d+)", palette_index_table))
    assert set(map(int, indices.values())) == {0, 1, 2, 3}, (
        "Species reference invalid or placeholder icon palettes", indices)
    assert indices.get("SPECIES_UNOWN_QMARK") == "0", "Palette table must cover legacy form IDs"
    species_header = (ROOT / "include/constants/species.h").read_text()
    aliases = dict(re.findall(r"^#define (SPECIES_\w+) (SPECIES_\w+)\b", species_header, re.M))
    graphics_table = source.split("const u8 *const gMonIconTable[] =", 1)[1].split(
        "const u8 gMonIconPaletteIndices", 1)[0]
    icon_species = {
        aliases.get(species, species)
        for species, graphic in re.findall(r"\[(SPECIES_\w+)\]\s*=\s*(gMonIcon_\w+)", graphics_table)
        if graphic != "gMonIcon_QuestionMark"
    }
    palette_species = {aliases.get(species, species) for species in indices}
    assert icon_species <= palette_species, ("Missing explicit custom icon palette", icon_species - palette_species)
    assert len(list((ROOT / "graphics/pokemon/icon_palettes").glob("icon_palette_*.pal"))) == 4
    assert body.index("LoadSpritePalette(&gMonIconPaletteTable[paletteIndex]);") < body.index("spriteId = CreateSprite(spriteTemplate")
    assert body.index("if (spriteId == MAX_SPRITES)") < body.index("gSprites[spriteId].animPaused")
    assert source.count(
        "if (spriteId != MAX_SPRITES)\n        UpdateMonIconFrame(&gSprites[spriteId]);"
    ) == 2
    print("PASS: party/box icon templates remain live and sprite allocation failures are guarded")



def check_sprite_sort_bounds():
    # Sprite ordering runs every frame, including on party and Bag screens.
    # The old code read sSpriteOrder[-1] whenever a sprite reached slot 0
    # unless UBFIX was enabled; production builds must always be protected.
    source = (ROOT / "src/sprite.c").read_text()
    body = source.split("void SortSprites(void)\n{", 1)[1].split("\n}\n", 1)[0]
    assert "sSpriteOrder[j - 1]" in body
    assert "j--;\n            if (j == 0)\n                break;" in body
    assert "#ifdef UBFIX" not in body, "Sprite order bound guard must be unconditional"
    print("PASS: sprite sorting cannot read before sSpriteOrder[0]")


def main():
    check_icon_sprite_lifetime()
    check_sprite_sort_bounds()
    parser = argparse.ArgumentParser()
    parser.add_argument("--rom", type=Path)
    args = parser.parse_args()
    rom = args.rom.read_bytes() if args.rom else None
    common_table_bases = []
    for name, species, species_id, palette_index in ICONS:
        path = ROOT / "graphics/pokemon" / species / "icon.png"
        with Image.open(path) as im:
            assert im.size == (32, 64) and im.mode == "P", (
                f"{name}: party icon must be indexed 32x64, not battle art")
            pixels = list(im.getdata())
            assert max(pixels) <= 15 and min(pixels) >= 0
            first, second = pixels[:1024], pixels[1024:]
            assert first == second, f"{name}: invalid second animation frame"
            assert sum(x != 0 for x in first) > 40, (
                f"{name}: missing/blank icon silhouette")
            left, top, right, bottom = im.crop((0, 0, 32, 32)).getbbox()
            assert 12 <= left < right <= 28 and 9 <= top < bottom <= 25, (
                f"{name}: icon spills outside the party slot during the bounce")
            palette = im.getpalette()
            lines = (ROOT / "graphics/pokemon/icon_palettes" /
                     f"icon_palette_{palette_index}.pal").read_text().splitlines()
            expected_rgb = [int(channel) for line in lines[3:19]
                            for channel in line.split()]
            assert palette[:48] == expected_rgb, (
                f"{name}: icon palette does not match engine's palette "
                f"{palette_index}; this causes incorrect colours")
            if name == "Civilian":
                assert {0, 1, 2, 3} == set(pixels), "Civilian requires transparent, black, red and cyan pixels"
            payload = gba_tiles(im)
        assert len(payload) == 1024, f"{name}: expected 1024-byte 4bpp icon"
        print(f"PASS {name}: two 32x32 icon frames, runtime palette "
              f"{palette_index}, 4bpp tile layout")
        if rom is not None:
            matches = all_offsets(rom, payload)
            assert matches, f"{name}: exact party icon tiles missing from ROM"
            table_bases = set()
            for offset in matches:
                pointer = struct.pack("<I", 0x08000000 + offset)
                for pointer_at in all_offsets(rom, pointer):
                    table_bases.add(pointer_at - 4 * species_id)
            assert table_bases, f"{name}: icon ROM data has no pointer"
            common_table_bases.append(table_bases)
    if rom is not None:
        common = set.intersection(*common_table_bases)
        assert common, (
            "Starter icons not referenced by the same species-indexed "
            "gMonIconTable (4-byte pointer stride)")
        print("PASS: compiled ROM references all checked icons in the correct "
              f"species table at {[hex(x) for x in sorted(common)]}")
    print("NOTE: icon payload checks do not prove the party menu was opened "
          "in real mGBA.")


if __name__ == "__main__":
    main()
