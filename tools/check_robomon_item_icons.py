#!/usr/bin/env python3
"""Validate the six approved ROBOMON Bag icons before the GBA build.

This checks the actual compiled icon paths and palettes, not just filenames.
The original supplied drawings remain unchanged at their reference paths.
"""
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
items = {
    "good_oil": "ITEM_SUPER_POTION",
    "delicious_oil": "ITEM_HYPER_POTION",
    "de_ruster": "ITEM_REVIVE",
    "gear": "ITEM_RARE_CANDY",
    "normal_oil": "ITEM_POTION",
    "roboboard": "ITEM_POKE_BALL",
}
table = (ROOT / "src/data/item_icon_table.h").read_text()
gfx = (ROOT / "src/data/graphics/items.h").read_text()
header = (ROOT / "include/graphics.h").read_text()
for name, item in items.items():
    symbol = "".join(part.capitalize() for part in name.split("_"))
    icon = ROOT / f"graphics/robomon/item_icons/{name}.png"
    palette_file = ROOT / f"graphics/robomon/item_icons/{name}.pal"
    original = (ROOT / "graphics/robomon/item_sources/normal_oil.png" if name == "normal_oil"
                else ROOT / "graphics/Roboboard.png" if name == "roboboard"
                else ROOT / f"graphics/items/icons/{name}.png")
    assert original.exists(), f"Missing preserved user artwork: {original}"
    assert icon.read_bytes() != original.read_bytes(), f"Indexed output missing: {name}"
    assert f"[{item}] = {{gItemIcon_{symbol}, gItemIconPalette_{symbol}}}" in table
    assert f'gItemIcon_{symbol}[] = INCGFX_U32("graphics/robomon/item_icons/{name}.png", ".4bpp.lz")' in gfx
    assert f'gItemIconPalette_{symbol}[] = INCGFX_U32("graphics/robomon/item_icons/{name}.pal", ".gbapal.lz")' in gfx
    assert f"extern const u32 gItemIcon_{symbol}[];" in header
    assert f"extern const u32 gItemIconPalette_{symbol}[];" in header
    lines = palette_file.read_text().splitlines()
    assert lines[:3] == ["JASC-PAL", "0100", "16"]
    rgb = [tuple(map(int, line.split())) for line in lines[3:]]
    assert len(rgb) == 16 and all(len(color) == 3 for color in rgb)
    with Image.open(icon) as image:
        assert image.size == (32, 32) and image.mode == "P", (name, image.size, image.mode)
        assert image.info.get("transparency") == 0, f"{name}: palette slot zero must be transparent"
        pixels = list(image.getdata())
        assert max(pixels) <= 15 and min(pixels) == 0
        assert sum(pixel != 0 for pixel in pixels) > 40, f"{name}: empty icon"
        assert image.getpalette()[:48] == [component for color in rgb for component in color], (
            f"{name}: icon palette and .pal disagree")
    print(f"PASS: {name} 32x32/4bpp/transparent + correct Bag item mapping")
print("PASS: all six original ROBOMON drawings preserved")
