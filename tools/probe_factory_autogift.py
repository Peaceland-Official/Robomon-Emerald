#!/usr/bin/env python3
"""Isolate Factory gift SCRIPT execution from NPC A-button collision in mGBA.

This uses a disposable CI-only map-script hook to call the actual Factory
gift body. It does NOT prove the NPC interaction, Bag ownership or Bag USE.
The normal verify-factory and full gameplay tests remain mandatory.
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
    time.sleep(0.22)
    command("xdotool", "keyup", key)
    time.sleep(1.5)


def capture(path):
    command("import", "-window", "root", str(path))
    with Image.open(path) as im:
        return im.convert("RGB")


def textbox_open(frame):
    # Existing Emerald dialogue box border/white-paper landmarks.
    if frame.size != (800, 600):
        return False
    # A real Emerald message box has a large pale interior across the
    # lower portion of the 800x600 Xvfb screenshot. The old probe required
    # a bright green border pixel at (200,450), but that coordinate is
    # inside the message panel on the default mGBA SDL viewport. As a
    # result a perfectly valid dialogue could be reported as "closed".
    # Sample the panel interior at several rows/columns instead of
    # depending on a single theme-specific border colour.
    sample_x = (180, 250, 320, 400, 500, 600)
    sample_y = (399, 414, 429, 444)
    pale_count = sum(
        min(frame.getpixel((x, y))) >= 220
        for y in sample_y for x in sample_x
    )
    return pale_count >= 14


def delta(a, b):
    return sum(max(rgb) > 24 for rgb in ImageChops.difference(a, b).getdata())


def emit_failure_frames(out, step_count):
    """Expose real emulator pixels when the Factory script probe fails.

    The full-resolution PNG artifacts remain authoritative. These compact
    console previews make a failing CI job diagnosable even when the artifact
    download is unavailable; they do not count as successful gameplay proof.
    """
    names = [
        "auto_gift_initial.png",
        "auto_gift_after_a_01.png",
        f"auto_gift_after_a_{step_count:02d}.png",
        "auto_gift_start_menu.png",
    ]
    for name in dict.fromkeys(names):
        path = out / name
        if not path.is_file():
            continue
        with Image.open(path) as frame:
            preview = frame.convert("RGB")
            preview.thumbnail((240, 180), Image.Resampling.NEAREST)
            data = io.BytesIO()
            preview.save(data, format="PNG", optimize=True)
        print("ROBOMON_FACTORY_AUTOGIFT_FAILURE_PNG:" + name + ":" +
              base64.b64encode(data.getvalue()).decode("ascii"), flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--window", required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    command("xdotool", "windowfocus", args.window)
    time.sleep(3)
    initial = capture(args.out / "auto_gift_initial.png")
    steps = []
    previous = initial
    closed = False
    for n in range(1, 13):
        press("x")
        current = capture(args.out / f"auto_gift_after_a_{n:02d}.png")
        steps.append({"press": n, "textbox_open": textbox_open(current),
                      "changed_pixels": delta(previous, current)})
        previous = current
        if not textbox_open(current):
            closed = True
            break
    press("Return")
    menu = capture(args.out / "auto_gift_start_menu.png")
    report = {
        "scope": "real mGBA, CI-only auto-trigger of original Factory gift core",
        "limitations": "Does NOT verify NPC A interaction, item ownership, or Bag WORLD MAP USE",
        "initial_textbox_open": textbox_open(initial),
        "steps": steps,
        "dialogue_closed": closed,
        "menu_changed_pixels": delta(previous, menu),
    }
    (args.out / "auto_gift_report.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2), flush=True)
    try:
        assert report["initial_textbox_open"], (
            "Factory gift core did not open a visible greeting textbox on direct entry")
        assert steps and steps[0]["changed_pixels"] > 40, (
            "Factory auto-gift first A did not advance dialogue")
        assert closed, "Factory auto-gift script did not release control after 12 A presses"
        assert report["menu_changed_pixels"] > 800, (
            "Start menu did not respond after Factory auto-gift dialogue closed")
    except AssertionError as exc:
        print(f"FAIL: Factory auto-gift live mGBA probe: {exc}", flush=True)
        print("Inspect retained full-resolution PNGs and JSON; publishing "
              "downsized actual emulator frames for diagnosis.", flush=True)
        emit_failure_frames(args.out, len(steps))
        raise
    print("PASS: actual Factory gift script body advances and releases player control in mGBA; NPC and Bag remain unverified")


if __name__ == "__main__":
    main()
