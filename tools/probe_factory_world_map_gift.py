#!/usr/bin/env python3
"""Probe the real Etty Factory WORLD MAP giver in real mGBA.

This checks visible NPC dialogue advancement and a possible repeat interaction,
not yet Bag WORLD MAP USE or the full new-game travel route. All images
are retained for visual review; no OCR or invented success claims.
"""
import argparse
import json
import subprocess
import time
from pathlib import Path
from PIL import Image, ImageChops


def run(*args):
    subprocess.run(args, check=True, stdout=subprocess.DEVNULL)


def press(key, hold=0.18, settle=1.0):
    run("xdotool", "keydown", key)
    time.sleep(hold)
    run("xdotool", "keyup", key)
    time.sleep(settle)


def capture(path):
    run("import", "-window", "root", str(path))
    with Image.open(path) as img:
        return img.convert("RGB").crop((160, 140, 640, 460))


def stats(frame):
    pixels = list(frame.getdata())
    return {
        "bright_fraction": round(sum(max(p) > 145 for p in pixels) / len(pixels), 4),
        "unique_colours": len(set(pixels)),
    }


def changed(a, b):
    return sum(max(p) > 24 for p in ImageChops.difference(a, b).getdata())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--window", required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    run("xdotool", "windowfocus", args.window)
    time.sleep(3)

    initial = capture(args.out / "factory_before_interaction.png")
    # The CI-only new game starts directly south of the actual giver at
    # (4,4). A short Up pulse faces him; the occupied tile prevents walking
    # through him. The NPC script itself is NOT modified for this probe.
    press("Up", hold=0.10)
    facing = capture(args.out / "factory_facing_mysterious_man.png")
    press("x", settle=1.8)
    greeting = capture(args.out / "factory_giver_greeting.png")
    press("x", settle=1.8)
    gift = capture(args.out / "factory_world_map_gift.png")
    press("x", settle=1.8)
    after = capture(args.out / "factory_after_gift.png")
    press("x", settle=1.8)
    repeat = capture(args.out / "factory_giver_repeat.png")

    frames = {
        "initial": initial, "facing": facing, "greeting": greeting,
        "gift": gift, "after": after, "repeat": repeat,
    }
    report = {
        "scope": "real mGBA, isolated direct entry to original Factory NPC",
        "limitations": "pixel changes do not identify dialogue text, prove item receipt, Bag USE, or full Etty route",
        "frames": {name: stats(frame) for name, frame in frames.items()},
        "greeting_changed": changed(facing, greeting),
        "gift_changed": changed(greeting, gift),
        "dismiss_changed": changed(gift, after),
        "repeat_changed": changed(after, repeat),
    }
    (args.out / "factory_probe.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2), flush=True)

    for name, frame in frames.items():
        info = stats(frame)
        assert info["bright_fraction"] > 0.03 and info["unique_colours"] > 12, (
            f"{name}: blank or black screen; see captured PNG")
    assert report["greeting_changed"] > 800, "A did not visibly open NPC dialogue"
    assert report["gift_changed"] > 40, "Second A did not advance NPC dialogue"
    assert report["dismiss_changed"] > 800, "Gift dialogue did not visibly dismiss"
    assert report["repeat_changed"] > 800, "Repeat NPC dialogue did not visibly open"
    print("PASS: Factory NPC A-button sequence visibly advances in real mGBA; inspect PNGs before claiming gift or repeat dialogue verified")


if __name__ == "__main__":
    main()
