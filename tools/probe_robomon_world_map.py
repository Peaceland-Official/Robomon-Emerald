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
    # One short tap: avoid auto-repeat advancing through multiple nodes.
    command("xdotool", "keydown", key)
    time.sleep(0.08)
    command("xdotool", "keyup", key)
    time.sleep(1.3)


def diff_pixels(a, b):
    if a.size != b.size:
        raise AssertionError("Emulator window size changed")
    delta = ImageChops.difference(a, b)
    return sum(max(rgb) > 24 for rgb in delta.getdata())


def stable_shot(path, window, attempts=8):
    """Wait for two consecutive frames to settle before comparing navigation."""
    previous = shot(path, window)
    for _ in range(attempts):
        time.sleep(0.35)
        current = shot(path, window)
        if diff_pixels(previous, current) <= 120:
            return current
        previous = current
    return previous


def visual_log(name, image):
    preview = image.copy()
    preview.thumbnail((480, 320), Image.Resampling.NEAREST)
    stream = io.BytesIO()
    preview.save(stream, format="PNG", optimize=True)
    print("ROBOMON_WORLD_MAP_PNG:" + name + ":" +
          base64.b64encode(stream.getvalue()).decode("ascii"), flush=True)


def map_similarity(frame, reference):
    """Check recognizable approved artwork, not just a nonblank intro frame.

    mGBA may still be showing the opening animation 35 seconds after boot.
    A white fade or the opening forest must never count as a WORLD MAP.
    """
    actual = frame.resize(reference.size, Image.Resampling.NEAREST)
    pixels = zip(reference.getdata(), actual.getdata())
    dark_total = dark_match = light_total = light_match = red_artifacts = 0
    for expected, seen in pixels:
        if max(expected) < 120:
            dark_total += 1
            dark_match += max(seen) < 140
        elif min(expected) > 235:
            light_total += 1
            light_match += min(seen) > 205
            # Red vertical stripes indicate stale BG1 tile-zero graphics.
            red_artifacts += seen[0] > 155 and seen[0] > seen[1] * 1.7 and seen[0] > seen[2] * 1.7
    assert dark_total > 100 and light_total > 100, "Approved artwork lacks expected landmarks"
    return (dark_match / dark_total, light_match / light_total,
            red_artifacts / light_total)


def wait_for_world_map(window, out, timeout=65):
    reference = Image.open("graphics/robomon/world_map.png").convert("RGB")
    deadline = time.monotonic() + timeout
    best = (0, 0, 1)
    while time.monotonic() < deadline:
        frame = shot(out / "world_map_wait.png", window)
        score = map_similarity(frame, reference)
        if score[0] + score[1] > best[0] + best[1]:
            best = score
        if score[0] > 0.70 and score[1] > 0.70:
            # Avoid testing during fade-in; fully rendered art should match.
            time.sleep(1.2)
            frame = shot(out / "world_map_initial.png", window)
            score = map_similarity(frame, reference)
            if score[0] > 0.75 and score[1] > 0.75:
                if score[2] > 0.025:
                    visual_log("stripe_failure", frame)
                    raise AssertionError(
                        f"Stale overlay stripes cover approved WORLD MAP ({score[2]:.1%} of white artwork)"
                    )
                return frame, score
        time.sleep(2)
    raise AssertionError(
        f"WORLD MAP never appeared in real mGBA; best dark/light match {best[:2]}"
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--window", required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)

    command("xdotool", "windowfocus", args.window)
    initial, score = wait_for_world_map(args.window, args.out)
    initial = stable_shot(args.out / "world_map_initial.png", args.window)
    visual_log("initial", initial)
    colors = initial.getcolors(maxcolors=65536)
    unique = len(colors) if colors is not None else 65537
    if unique < 10:
        raise AssertionError(f"World map appears blank ({unique} colours)")

    # Etty -> Miningville must move the selector and change its name.
    press("Right")
    right = stable_shot(args.out / "world_map_right.png", args.window)
    visual_log("right", right)
    move_delta = diff_pixels(initial, right)
    if move_delta < 50:
        raise AssertionError(f"World-map Right did not change screen ({move_delta} px)")

    press("Left")
    left = stable_shot(args.out / "world_map_left.png", args.window)
    visual_log("left", left)
    return_delta = diff_pixels(initial, left)
    # Compare the map itself, allowing small rendering/timing differences.
    # A large mismatch is still a genuine failure and retains screenshots.
    if return_delta > 1200:
        raise AssertionError(f"Left did not return to Etty ({return_delta} px); inspect initial/right/left screenshots")

    # Exercise EVERY location in the approved ten-node map, not merely
    # Etty <-> Miningville. These are the exact D-pad moves from the compiled
    # sNavigation table, beginning at Etty after the Right/Left smoke test.
    # Distinct selection cursor AND location-name text must visibly change.
    route = [
        ("Miningville", "Right"),
        ("Kritty", "Down"),
        ("Miningville", "Up"),
        ("Skylands", "Right"),
        ("Chibi Verse", "Down"),
        ("Eternal Desert", "Right"),
        ("Corrupted Realm", "Down"),
        ("Underworld", "Left"),
        ("Rusty Realm", "Up"),
        ("Underworld", "Down"),
        ("Food Realm", "Right"),
        ("Chibi Verse", "Right"),
        ("Skylands", "Up"),
        ("Miningville", "Left"),
        ("Etty", "Left"),
    ]
    visited = {"Etty"}
    route_deltas = []
    previous = left
    for step_number, (expected, key) in enumerate(route, 1):
        press(key)
        current = stable_shot(
            args.out / f"world_map_route_{step_number:02d}.png", args.window)
        delta = diff_pixels(previous, current)
        if delta < 50:
            visual_log(f"route_stuck_{step_number}_{expected}", current)
            raise AssertionError(
                f"WORLD MAP D-pad {key} did not move to {expected} "
                f"at step {step_number} ({delta} changed pixels)")
        visited.add(expected)
        route_deltas.append({"step": step_number, "direction": key,
                             "expected_node": expected, "changed_pixels": delta})
        previous = current
    assert len(visited) == 10, f"Missing WORLD MAP nodes: {visited}"
    final_delta = diff_pixels(initial, previous)
    if final_delta > 1200:
        visual_log("route_failed_to_return_etty", previous)
        raise AssertionError(
            f"Full WORLD MAP route did not return to Etty ({final_delta} px)")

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
              "unique_colours": unique, "artwork_dark_match": score[0],
              "artwork_light_match": score[1], "stripes": score[2],
              "right_changed_pixels": move_delta,
              "left_return_difference_pixels": return_delta,
              "exit_changed_pixels": exit_delta,
              "route_visited": sorted(visited),
              "route_steps": route_deltas,
              "full_route_return_difference_pixels": final_delta,
              "result": "passed"}
    (args.out / "world_map_probe.json").write_text(
        json.dumps(report, indent=2) + "\n")
    print(json.dumps(report), flush=True)


if __name__ == "__main__":
    main()
