#!/usr/bin/env python3
"""Real mGBA screenshot probe for the ROBOMON world-map renderer.

CI uses a temporary (uncommitted) title-screen hook to enter the *same*
FieldInitRegionMap function used by wall maps and the portable key item.
This proves map rendering, selector navigation and B exit in an emulator,
NOT that the overworld wall event or Bag interaction has been reached.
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


def shot(path, window):
    command("import", "-window", window, str(path))
    with Image.open(path) as im:
        return im.convert("RGB")


def press(key):
    command("xdotool", "keydown", key)
    time.sleep(0.22)
    command("xdotool", "keyup", key)
    time.sleep(1.1)


def diff_pixels(a, b):
    if a.size != b.size:
        raise AssertionError("Emulator window size changed")
    delta = ImageChops.difference(a, b)
    return sum(max(rgb) > 24 for rgb in delta.getdata())


def visual_log(name, image):
    preview = image.copy()
    preview.thumbnail((480, 320), Image.Resampling.NEAREST)
    stream = io.BytesIO()
    preview.save(stream, format="PNG", optimize=True)
    print("ROBOMON_WORLD_MAP_PNG:" + name + ":" +
          base64.b64encode(stream.getvalue()).decode("ascii"), flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--window", required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)

    command("xdotool", "windowfocus", args.window)
    time.sleep(1.0)
    initial = shot(args.out / "world_map_initial.png", args.window)
    visual_log("initial", initial)
    # A solid/black/empty map is not a successful render.
    colors = initial.getcolors(maxcolors=65536)
    unique = len(colors) if colors is not None else 65537
    if unique < 20:
        raise AssertionError(f"World map appears blank ({unique} colours)")

    # Etty -> Miningville must move the selector and change its name.
    press("Right")
    right = shot(args.out / "world_map_right.png", args.window)
    visual_log("right", right)
    move_delta = diff_pixels(initial, right)
    if move_delta < 50:
        raise AssertionError(f"World-map Right did not change screen ({move_delta} px)")

    press("Left")
    left = shot(args.out / "world_map_left.png", args.window)
    visual_log("left", left)
    return_delta = diff_pixels(initial, left)
    if return_delta > 120:
        raise AssertionError(f"Left did not return to Etty ({return_delta} px)")

    # CI-only hook resumes normal title screen on B; no saved game is altered.
    press("z")
    time.sleep(2.0)
    exited = shot(args.out / "world_map_after_b.png", args.window)
    visual_log("after_b", exited)
    exit_delta = diff_pixels(initial, exited)
    if exit_delta < 1000:
        raise AssertionError(f"B did not exit map ({exit_delta} px)")

    report = {"probe": "real mGBA, temporary direct world-map entry",
              "scope": "renderer/navigation/B exit, NOT wall/Bag entry verification",
              "unique_colours": unique, "right_changed_pixels": move_delta,
              "left_return_difference_pixels": return_delta,
              "exit_changed_pixels": exit_delta,
              "result": "passed"}
    (args.out / "world_map_probe.json").write_text(
        json.dumps(report, indent=2) + "\n")
    print(json.dumps(report), flush=True)


if __name__ == "__main__":
    main()
