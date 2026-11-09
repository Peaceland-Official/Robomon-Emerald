#!/usr/bin/env python3
"""Probe the real Etty Factory WORLD MAP giver in real mGBA.

This checks visible NPC dialogue advancement and a possible repeat interaction,
not yet Bag WORLD MAP USE or the full new-game travel route. All images
are retained for visual review; no OCR or invented success claims.
"""
import argparse
import base64
import io
import json
import subprocess
import time
from pathlib import Path
from PIL import Image, ImageChops


def run(*args):
    subprocess.run(args, check=True, stdout=subprocess.DEVNULL)


def press(key, hold=0.30, settle=1.0):
    run("xdotool", "keydown", key)
    time.sleep(hold)
    run("xdotool", "keyup", key)
    time.sleep(settle)


def capture(path, window):
    # Capture the actual 2x mGBA client viewport. A fixed crop of the
    # 800x600 Xvfb root silently sampled the wrong area when SDL placed
    # the emulator away from the desktop centre.
    run("import", "-window", hex(int(window)), str(path))
    with Image.open(path) as img:
        frame = img.convert("RGB")
    if frame.size != (480, 320):
        raise RuntimeError(
            f"Unexpected mGBA viewport {frame.size}; expected 480x320. "
            f"Inspect {path} before interpreting Factory dialogue pixels."
        )
    return frame


def stats(frame):
    pixels = list(frame.getdata())
    return {
        "bright_fraction": round(sum(max(p) > 145 for p in pixels) / len(pixels), 4),
        "unique_colours": len(set(pixels)),
    }


def changed(a, b):
    return sum(max(p) > 24 for p in ImageChops.difference(a, b).getdata())


def emit_failure_frames(frames):
    """Publish downsized *actual* mGBA pixels when a probe assertion fails.

    The retained full-resolution PNGs are authoritative. These console
    previews are diagnostic only, not OCR or proof of a successful gift.
    """
    for name, frame in frames.items():
        preview = frame.copy()
        preview.thumbnail((240, 160), Image.Resampling.NEAREST)
        buffer = io.BytesIO()
        preview.save(buffer, format="PNG", optimize=True)
        encoded = base64.b64encode(buffer.getvalue()).decode("ascii")
        print(f"ROBOMON_FACTORY_FAILURE_PNG:{name}:{encoded}", flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--window", required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    run("xdotool", "windowfocus", args.window)
    time.sleep(3)

    initial = capture(args.out / "factory_before_interaction.png", args.window)
    # The CI-only new game starts directly south of the actual giver at
    # (4,4). An Up press faces him; the occupied tile prevents walking
    # through him. The NPC script itself is NOT modified for this probe.
    press("Up", hold=0.20)
    facing = capture(args.out / "factory_facing_mysterious_man.png", args.window)
    press("x", settle=1.8)
    greeting = capture(args.out / "factory_giver_greeting.png", args.window)
    # Some SDL/XTest key events can land between emulator input polls.
    # Retry only if the visible textbox has not changed, retaining every
    # attempt as evidence. Do not treat a retry as proof of item receipt.
    gift_attempts = []
    for attempt in range(1, 4):
        press("x", settle=1.8)
        gift = capture(args.out / f"factory_world_map_gift_attempt_{attempt}.png", args.window)
        difference = changed(greeting, gift)
        gift_attempts.append({"attempt": attempt, "changed_from_greeting": difference})
        if difference > 40:
            break
    gift.save(args.out / "factory_world_map_gift.png")
    # A changed textbox is NOT the same as a dismissed textbox: a page
    # transition can change thousands of pixels while dialogue stays open.
    # Compare each actual emulator frame with the unobstructed Factory
    # immediately after facing the NPC. This prevents a premature extra A
    # press from being mistaken for the repeat interaction.
    gift_overworld_difference = changed(facing, gift)
    dismiss_threshold = max(1800, gift_overworld_difference // 5)
    dismiss_attempts = []
    dismissed = False
    for attempt in range(1, 11):
        press("x", settle=1.8)
        after = capture(args.out / f"factory_after_gift_attempt_{attempt}.png", args.window)
        from_gift = changed(gift, after)
        from_overworld = changed(facing, after)
        dismiss_attempts.append({
            "attempt": attempt,
            "changed_from_gift": from_gift,
            "changed_from_overworld": from_overworld,
        })
        if from_overworld <= dismiss_threshold:
            dismissed = True
            break
    after.save(args.out / "factory_after_gift.png")
    # Do not press A into an unknown dialogue state; retain the screenshots
    # and report a real failure instead of advancing unpredictably.
    if dismissed:
        press("x", settle=1.8)
        repeat = capture(args.out / "factory_giver_repeat.png", args.window)
    else:
        repeat = after.copy()
        repeat.save(args.out / "factory_giver_repeat.png")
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
        "gift_attempts": gift_attempts,
        "dismiss_changed": changed(gift, after),
        "dismiss_attempts": dismiss_attempts,
        "dismiss_reached_overworld": dismissed,
        "dismiss_overworld_threshold": dismiss_threshold,
        "gift_overworld_difference": gift_overworld_difference,
        "repeat_changed": changed(after, repeat),
        "repeat_changed_from_initial": changed(initial, repeat),
    }
    (args.out / "factory_probe.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2), flush=True)

    try:
        for name, frame in frames.items():
            info = stats(frame)
            assert info["bright_fraction"] > 0.03 and info["unique_colours"] > 12, (
                f"{name}: blank or black screen; see captured PNG")
        assert report["greeting_changed"] > 800, "A did not visibly open NPC dialogue"
        assert report["gift_changed"] > 40, "Second A did not advance NPC dialogue"
        assert report["dismiss_reached_overworld"], (
            "Gift dialogue never returned to unobstructed Factory after ten A presses")
        assert report["dismiss_changed"] > 800, "Gift dialogue did not visibly dismiss"
        assert report["repeat_changed"] > 800, "Repeat NPC interaction produced no visible change"
        assert report["repeat_changed_from_initial"] > 800, (
            "After gift dismissal, repeat frame still resembles the empty Factory")
    except AssertionError as exc:
        print(f"FAIL: Factory NPC live mGBA probe: {exc}", flush=True)
        print("Publishing cropped, unaltered-scene previews of each real emulator checkpoint.", flush=True)
        emit_failure_frames(frames)
        raise
    print("PASS: Factory NPC A-button sequence visibly advances in real mGBA; inspect PNGs before claiming gift or repeat dialogue verified")


if __name__ == "__main__":
    main()
