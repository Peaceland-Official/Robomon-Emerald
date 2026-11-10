#!/usr/bin/env python3
"""Smoke-test the REAL RoboMart Buy screen in real mGBA.

The ROM is an isolated CI-only direct-entry probe, not the playable game.
Check that the actual Buy menu opens and responds to scrolling between
Roboboard and Normal Oil, whose 32x32 icon data previously corrupted memory.
The icon-difference test does not by itself prove the artwork is fully aligned.
Screenshots are preserved whether the assertions pass or fail.
"""
import argparse
import base64
import io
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

def screenshot(path, window):
    # Capture the actual mGBA SDL window, not a hard-coded rectangle in the
    # 800x600 Xvfb desktop. SDL/window-manager placement is not guaranteed
    # to be centered, and a misplaced crop can sample the item list instead
    # of the Roboboard/Normal Oil sprite, causing a false icon failure.
    # ImageMagick accepts the X11 window ID in hexadecimal form.
    command("import", "-window", hex(int(window)), str(path))
    with Image.open(path) as im:
        frame = im.convert("RGB")
    # CI runs mgba -2: the 240x160 GBA framebuffer must be 480x320.
    # Fail visibly instead of silently measuring the wrong pixels.
    if frame.size != (480, 320):
        raise RuntimeError(
            f"Unexpected mGBA window size {frame.size}; expected 480x320. "
            f"Inspect {path} before interpreting icon coordinates."
        )
    return frame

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

def emit_failure_icon_frames(frames):
    """Print compact real-mGBA PNG previews if icon verification fails.

    Full-size screenshots and the pixel-difference image remain in CI
    artifacts; these encoded previews help diagnose blank or misplaced
    sprites without treating a changed item label as icon evidence.
    """
    for name, frame in frames.items():
        preview = frame.copy()
        preview.thumbnail((160, 160), Image.Resampling.NEAREST)
        buffer = io.BytesIO()
        preview.save(buffer, format="PNG", optimize=True)
        print("ROBOMON_ROBOMART_FAILURE_PNG:" + name + ":" +
              base64.b64encode(buffer.getvalue()).decode("ascii"), flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--window", required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    command("xdotool", "windowfocus", args.window)
    time.sleep(3)
    before = screenshot(args.out / "shop_before_buy.png", args.window)
    # Default mGBA SDL mapping: X is the GBA A button.
    press("x")
    time.sleep(4)
    buy = screenshot(args.out / "shop_buy_roboboard.png", args.window)
    press("Down")
    oil = screenshot(args.out / "shop_buy_normal_oil.png", args.window)
    # The actual Shop sprite centre is (x2=20, y2=83) for Roboboard
    # and Normal Oil. A 32x32 sprite at 2x mGBA resolution occupies
    # x=8..72, y=134..198. The old y=128..192 probe crop was stale
    # after the artwork-safe y=83 change and omitted the bottom six pixels.
    # Measure the entire icon, never the changing item-name text.
    icon_bounds = (8, 134, 72, 198)
    roboboard_icon = buy.crop(icon_bounds)
    normal_oil_icon = oil.crop(icon_bounds)
    roboboard_icon.save(args.out / "shop_roboboard_icon_crop.png")
    normal_oil_icon.save(args.out / "shop_normal_oil_icon_crop.png")
    icon_changed_pixels = delta(roboboard_icon, normal_oil_icon)
    # Inspect the larger left-side preview area as a diagnostic: if this
    # changes but the exact sprite footprint does not, the icon may be
    # displaced. A static background or NPC animation is not proof of an
    # icon change, so only the exact footprint gates the test.
    left_bounds = (0, 90, 120, 230)
    left_before = buy.crop(left_bounds)
    left_after = oil.crop(left_bounds)
    left_difference = ImageChops.difference(left_before, left_after)
    left_difference.save(args.out / "shop_left_preview_difference.png")
    left_changed_pixels = delta(left_before, left_after)
    left_difference_bbox = left_difference.getbbox()
    press("z")
    time.sleep(3)
    after_b = screenshot(args.out / "shop_after_b.png", args.window)
    report = {
        "scope": "CI-only direct Etty RoboMart entry, real mGBA Buy and scroll",
        "before": stats(before), "buy_roboboard": stats(buy),
        "buy_normal_oil": stats(oil), "after_b": stats(after_b),
        "menu_to_buy_changed_pixels": delta(before, buy),
        "scroll_changed_pixels": delta(buy, oil),
        "icon_preview_bounds_2x": icon_bounds,
        "icon_preview_changed_pixels": icon_changed_pixels,
        "left_preview_bounds_2x": left_bounds,
        "left_preview_changed_pixels": left_changed_pixels,
        "left_preview_difference_bbox": left_difference_bbox,
        "b_changed_pixels": delta(oil, after_b),
    }
    (args.out / "shop_probe.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2), flush=True)
    # A black-screen softlock has almost no light pixels or colour variation.
    # Diagnose *every* failed stage, including an A/Down input failure. Earlier
    # assertions used to escape before the icon screenshots were printed, so
    # CI could not distinguish an unopened Buy menu from a misplaced sprite.
    try:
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
            "Roboboard/Normal Oil icon footprint did not visibly change; "
            f"exact={icon_changed_pixels}, left={left_changed_pixels}, "
            f"left_bbox={left_difference_bbox}. Inspect icon crops and diff PNG.")
        assert report["b_changed_pixels"] > 800, (
            "B did not visibly return from the Buy list")
    except AssertionError as exc:
        print(f"FAIL: RoboMart live mGBA stage: {exc}", flush=True)
        emit_failure_icon_frames({
            "before_buy_viewport": before,
            "buy_roboboard_viewport": buy,
            "buy_normal_oil_viewport": oil,
            "after_b_viewport": after_b,
            "roboboard_icon": roboboard_icon,
            "normal_oil_icon": normal_oil_icon,
            "left_difference": left_difference,
        })
        raise
    print("PASS: RoboMart Buy opens, Roboboard/Normal Oil icon panel changes, B exits in real mGBA")

if __name__ == "__main__":
    main()
