#!/usr/bin/env python3
"""Smoke-test the REAL RoboMart Buy screen in real mGBA.

The ROM is an isolated CI-only direct-entry probe, not the playable game.
Check that the actual Buy menu opens and responds to scrolling between
Roboboard and Normal Oil, whose 32x32 icon data previously corrupted memory.
This screen-change test does not independently prove icon pixels are correct.
Screenshots are preserved whether the assertions pass or fail.
"""
import argparse
import json
import subprocess
import time
from pathlib import Path
from PIL import Image, ImageChops

def command(*args):
    subprocess.run(args, check=True, stdout=subprocess.DEVNULL)

def press(key):
    command("xdotool", "keydown", key)
    time.sleep(0.20)
    command("xdotool", "keyup", key)
    time.sleep(2.0)

def screenshot(path):
    command("import", "-window", "root", str(path))
    with Image.open(path) as im:
        # The -2 SDL scale places the 480x320 GBA viewport centrally in
        # the 800x600 Xvfb desktop; avoid sampling the black window borders.
        return im.convert("RGB").crop((160, 140, 640, 460))

def stats(frame):
    pixels = list(frame.getdata())
    dark = sum(max(p) < 24 for p in pixels) / len(pixels)
    bright = sum(max(p) > 145 for p in pixels) / len(pixels)
    return {"dark_fraction": round(dark, 4),
            "bright_fraction": round(bright, 4),
            "unique_colours": len(set(pixels))}

def delta(a, b):
    diff = ImageChops.difference(a, b)
    return sum(max(p) > 24 for p in diff.getdata())

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--window", required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    command("xdotool", "windowfocus", args.window)
    time.sleep(3)
    before = screenshot(args.out / "shop_before_buy.png")
    # Default mGBA SDL mapping: X is the GBA A button.
    press("x")
    time.sleep(4)
    buy = screenshot(args.out / "shop_buy_roboboard.png")
    press("Down")
    oil = screenshot(args.out / "shop_buy_normal_oil.png")
    # GBA item sprites are centered at (x2=20, y2=84) with a 32x32
    # footprint. The 2x mGBA viewport therefore places them within
    # x=8..72, y=136..200. Capture these actual emulator pixels so a
    # changed item-list label cannot masquerade as a correctly drawn icon.
    icon_bounds = (8, 136, 72, 200)
    roboboard_icon = buy.crop(icon_bounds)
    normal_oil_icon = oil.crop(icon_bounds)
    roboboard_icon.save(args.out / "shop_roboboard_icon_crop.png")
    normal_oil_icon.save(args.out / "shop_normal_oil_icon_crop.png")
    icon_changed_pixels = delta(roboboard_icon, normal_oil_icon)
    press("z")
    time.sleep(3)
    after_b = screenshot(args.out / "shop_after_b.png")
    report = {
        "scope": "CI-only direct Etty RoboMart entry, real mGBA Buy and scroll",
        "before": stats(before), "buy_roboboard": stats(buy),
        "buy_normal_oil": stats(oil), "after_b": stats(after_b),
        "menu_to_buy_changed_pixels": delta(before, buy),
        "scroll_changed_pixels": delta(buy, oil),
        "icon_preview_bounds_2x": icon_bounds,
        "icon_preview_changed_pixels": icon_changed_pixels,
        "b_changed_pixels": delta(oil, after_b),
    }
    (args.out / "shop_probe.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2), flush=True)
    # A black-screen softlock has almost no light pixels or colour variation.
    # Require a visible, changed shop menu AND a visible, changed item list.
    for name, frame in (("shop", before), ("Buy Roboboard", buy),
                        ("Buy Normal Oil", oil)):
        measured = stats(frame)
        assert measured["bright_fraction"] > 0.03, (
            f"{name}: black/dark frame; see screenshot {measured}")
        assert measured["unique_colours"] > 12, (
            f"{name}: blank/monochrome frame; see screenshot {measured}")
    assert report["menu_to_buy_changed_pixels"] > 800, (
        "Selecting Buy did not visibly open a different screen")
    assert report["scroll_changed_pixels"] > 40, (
        "Moving from Roboboard to Normal Oil did not visibly update Buy")
    assert report["icon_preview_changed_pixels"] > 80, (
        "Roboboard and Normal Oil did not visibly change the expected item-icon "
        "panel; inspect shop_*_icon_crop.png before trusting item alignment")
    assert report["b_changed_pixels"] > 800, (
        "B did not visibly return from the Buy list")
    print("PASS: RoboMart Buy opens, Roboboard/Normal Oil icon panel changes, B exits in real mGBA")

if __name__ == "__main__":
    main()
