#!/usr/bin/env python3
"""Append captured-state metatiles to the existing Force stadium art.

Run after build_force_stadiums.py. The live map replaces only tiles that
contain encounter art or the new portal, leaving the stadium fixtures alone.
"""
import re
import struct
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
STAGES = ("Light", "Darkness", "Nature", "Technology", "Chaos",
          "Peace", "Creation", "Destruction", "Life", "Death")
QUARTERS = ((0, 0), (8, 0), (0, 8), (8, 8))


def readwords(path):
    return [word for (word,) in struct.iter_unpack("<H", path.read_bytes())]


def writewords(path, words):
    path.write_bytes(struct.pack(f"<{len(words)}H", *words))


def build(stage):
    stadium = f"Force{stage}Stadium"
    where = ROOT / "data/tilesets/secondary" / f"force_{stage.lower()}"
    layout = ROOT / "data/layouts" / stadium / "map.bin"
    metatiles_path = where / "metatiles.bin"
    attrs_path = where / "metatile_attributes.bin"
    tiles_path = where / "tiles.png"
    map_tiles = readwords(layout)
    metatiles = readwords(metatiles_path)
    attrs = readwords(attrs_path)
    assert len(map_tiles) == 17 * 13 and len(metatiles) == len(attrs) * 8
    with Image.open(tiles_path) as existing:
        atlas = Image.new("P", (128, 256))
        atlas.putpalette(existing.getpalette())
        atlas.paste(existing)
    # Keep the original indexed palette values, even when colors coincide.
    next_id = max(word & 0x3ff for word in metatiles) - 511
    def box(i):
        x, y = i % 16 * 8, i // 16 * 8
        return x, y, x + 8, y + 8
    tiles = {atlas.crop(box(i)).tobytes(): i for i in reversed(range(next_id))}
    metas = {tuple(metatiles[i:i + 8]): i // 8 for i in range(0, len(metatiles), 8)}
    portal = Image.new("P", (17 * 16, 13 * 16))
    if stage != "Death":
        d = ImageDraw.Draw(portal)
        # An oval with concentric bands, safe in each arena's own palette.
        d.ellipse((123, 21, 148, 58), fill=11)
        d.ellipse((125, 23, 146, 56), fill=14)
        d.ellipse((127, 25, 144, 54), fill=12)
        d.ellipse((129, 28, 142, 52), fill=11)
        d.arc((130, 29, 141, 51), 45, 285, fill=13, width=2)
        d.line((136, 36, 136, 43), fill=15)
        d.line((133, 40, 139, 40), fill=15)
        d.point((127, 29), fill=15)
        d.point((144, 49), fill=15)
    def encode(tile):
        nonlocal next_id
        key = tile.tobytes()
        if key not in tiles:
            assert next_id < 512
            tiles[key] = next_id
            atlas.paste(tile, box(next_id)[:2])
            next_id += 1
        return 0x6000 | (512 + tiles[key])
    commands = []
    for n, word in enumerate(map_tiles):
        x, y = n % 17, n // 17
        original = (word & 1023) - 512
        pieces = metatiles[8 * original:8 * original + 8]
        parts = [portal.crop((x * 16 + dx, y * 16 + dy,
                              x * 16 + dx + 8, y * 16 + dy + 8))
                 for dx, dy in QUARTERS]
        if not any(p.getbbox() for p in parts) and not any((t & 1023) != 512 for t in pieces[4:]):
            continue
        replacement = tuple(pieces[:4] + [encode(p) for p in parts])
        if replacement not in metas:
            metas[replacement] = len(attrs)
            metatiles.extend(replacement)
            attrs.append(attrs[original])
        assert metas[replacement] < 512
        collision = "TRUE" if word & 0xc00 else "FALSE"
        if stage == "Death" and (x, y) == (8, 3):
            collision = "FALSE"
        commands.append(f"    setmetatile {x}, {y}, {512 + metas[replacement]}, {collision}")
    assert commands
    atlas.crop((0, 0, 128, 8 * ((next_id + 15) // 16))).save(tiles_path, bits=4)
    writewords(metatiles_path, metatiles)
    writewords(attrs_path, attrs)

    script_path = ROOT / "data/maps" / stadium / "scripts.inc"
    script = script_path.read_text()
    flag = f"FLAG_FORCE_STADIUM_CAUGHT_{stage.upper()}"
    done = f"Force{stage}_DrawCaptured"
    onload = f"Force{stage}_RestoreCaptured"
    block = (f"{stadium}_MapScripts::\n"
             f"    map_script MAP_SCRIPT_ON_LOAD, {onload}\n"
             f"    .byte 0\n\n"
             f"{onload}:\n"
             f"    call_if_set {flag}, {done}\n"
             f"    end\n\n"
             f"@ Captured tiles installed by tools/build_force_capture_portals.py.\n"
             f"{done}:\n" + "\n".join(commands) + "\n    return\n\n")
    script, count = re.subn(rf"\A.*?(?=Force{stage}_Encounter::)", lambda _: block, script, flags=re.S)
    assert count == 1
    script, count = re.subn(r"(setwildbattle SPECIES_FORCE_[A-Z]+, )\d+(, ITEM_NONE)",
                             r"\g<1>100\2", script)
    assert count == 1
    if stage != "Death":
        # Redraw immediately after capture as well as when entering or reloading.
        caught = f"Force{stage}_Caught:\n    setflag {flag}\n"
        hook = f"    call {done}\n    special DrawWholeMapView\n"
        assert caught in script
        if caught + hook not in script:
            script = script.replace(caught, caught + hook, 1)
    else:
        # The final catch fades out and returns to Etty to meet Jaden.
        script = script.replace("stop a team bent on taking over", "stop teams bent on taking over")
        # A completed Death stadium has no onward portal and no encounter.
        script = script.replace(f"    goto_if_set {flag}, ForceDeath_AfterCatch",
                                f"    goto_if_set {flag}, ForceStadium_Release")
        script = script.replace("ForceDeath_AfterCatch:\n    goto ForceFinale_Offer\n\n", "")
    script_path.write_text(script)
    print(f"{stadium}: {len(commands)} captured-state tiles")


if __name__ == "__main__":
    for stage in STAGES:
        build(stage)
