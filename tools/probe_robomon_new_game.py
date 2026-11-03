#!/usr/bin/env python3
"""Explore the live ROBOMON new-game introduction using real mGBA inputs.

This is an *exploratory screenshot probe*, not an assertion that the player
reached Etty, selected a starter, or completed the Eree encounter. A future
test must inspect the screenshots and identify the actual game state before
making any gameplay claims.
"""
import argparse
import hashlib
import json
import subprocess
import time
from pathlib import Path

from PIL import Image, ImageChops


def run(*args):
    subprocess.run(args, check=True, stdout=subprocess.DEVNULL)


def capture(path):
    run("import", "-window", "root", str(path))
    data = path.read_bytes()
    with Image.open(path) as img:
        rgb = img.convert("RGB")
    return hashlib.sha256(data).hexdigest(), rgb


def changed_pixels(before, after):
    if before.size != after.size:
        raise AssertionError("The emulator desktop size changed during probing")
    width, height = before.size
    area = (width // 5, height // 5, 4 * width // 5, 4 * height // 5)
    diff = ImageChops.difference(before.crop(area), after.crop(area))
    return sum(max(rgb) > 24 for rgb in diff.getdata())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--window", required=True, help="X11 mGBA window id")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--baseline", type=Path, required=True)
    parser.add_argument("--presses", type=int, default=85)
    args = parser.parse_args()
    if not 1 <= args.presses <= 200:
        parser.error("--presses must be 1..200")
    args.out.mkdir(parents=True, exist_ok=True)
    run("xdotool", "windowfocus", args.window)
    with Image.open(args.baseline) as img:
        previous = img.convert("RGB")
    # Capture the exact part of Wem's introduction where the Roboboard
    # opens and releases Ritty. Earlier probes jumped from press 10 to 26,
    # missing the user's reported corrupt intro board entirely.
    checkpoints = sorted({14, 18, 22} | {max(1, round(args.presses * fraction))
                          for fraction in (0.12, 0.3, 0.53, 0.76, 1.0)})
    report = {"method": "live mGBA SDL emulator; XTest A-button presses",
              "scope": "exploratory screenshots only, NOT encounter verification",
              "presses_requested": args.presses, "screenshots": []}
    for number in range(1, args.presses + 1):
        # SDL polls buttons once per GBA frame. Keep each press down long
        # enough to be registered, but release it between dialogue advances.
        run("xdotool", "keydown", "x")
        time.sleep(0.16)
        run("xdotool", "keyup", "x")
        time.sleep(0.28)
        if number in checkpoints:
            time.sleep(0.8)
            filename = args.out / f"new_game_probe_{number:03d}.png"
            digest, current = capture(filename)
            changed = changed_pixels(previous, current)
            entry = {"a_presses": number, "file": filename.name,
                     "sha256": digest, "changed_pixels_from_previous": changed}
            report["screenshots"].append(entry)
            print(json.dumps(entry), flush=True)
            previous = current
    # The first probe's real screenshot showed the name-entry keyboard
    # after 85 A presses. Those presses had typed AAA; this is a disposable
    # CI save, never the player's approved Riku/Mei save. Press GBA Start
    # to accept the test name, then try to advance through the remainder
    # of the introduction. Capture evidence rather than assuming success.
    run("xdotool", "keydown", "Return")
    time.sleep(0.25)
    run("xdotool", "keyup", "Return")
    time.sleep(1.2)
    digest, current = capture(args.out / "new_game_after_name_start.png")
    report["screenshots"].append({
        "stage": "after name-entry Start", "file": "new_game_after_name_start.png",
        "sha256": digest, "changed_pixels_from_previous": changed_pixels(previous, current)})
    previous = current
    for stage, count in (("confirm_name", 5), ("continue_intro", 12),
                         ("approach_etty", 12)):
        for _ in range(count):
            run("xdotool", "keydown", "x")
            time.sleep(0.16)
            run("xdotool", "keyup", "x")
            time.sleep(0.28)
        time.sleep(1.2)
        filename = args.out / f"new_game_{stage}.png"
        digest, current = capture(filename)
        entry = {"stage": stage, "additional_a_presses": count,
                 "file": filename.name, "sha256": digest,
                 "changed_pixels_from_previous": changed_pixels(previous, current)}
        report["screenshots"].append(entry)
        print(json.dumps(entry), flush=True)
        previous = current
    # Continue from the real Etty screenshot, which previously stopped in
    # Professor Wem's welcome dialogue. This is a route EXPERIMENT, not
    # proof of reaching Mom's house or selecting a starter. Record the
    # resulting frames so a human can confirm each transition.
    def press_key(key, hold=0.17, settle=0.33):
        run("xdotool", "keydown", key)
        time.sleep(hold)
        run("xdotool", "keyup", key)
        time.sleep(settle)

    def snapshot(stage, previous_frame):
        time.sleep(0.9)
        filename = args.out / f"new_game_{stage}.png"
        digest, frame = capture(filename)
        entry = {"stage": stage, "file": filename.name,
                 "sha256": digest,
                 "changed_pixels_from_previous": changed_pixels(previous_frame, frame)}
        report["screenshots"].append(entry)
        print(json.dumps(entry), flush=True)
        return frame

    # Etty begins with Wem standing beside the player at approximately
    # (10,11). Advance his dialogue before testing any directional input.
    for _ in range(10):
        press_key("x")
    previous = snapshot("after_wem_welcome", previous)

    # The prior real mGBA capture showed Wem's *final* dialogue box still
    # open at this point. Directional keys do not dismiss a MSGBOX_DEFAULT,
    # so the old "house route" was just walking against an active textbox.
    # Explicitly dismiss the final line and retain frame evidence before
    # attempting movement. Extra A presses are harmless once the script ends.
    for attempt in range(1, 4):
        press_key("x", hold=0.22, settle=0.65)
        previous = snapshot(f"wem_dialogue_dismiss_{attempt}", previous)

    # Verified real mGBA screenshots from run 41586246088 reveal that the
    # previous probe's "house route" still had Wem's dialogue box OPEN.
    # Directional input was ignored, and the later Mom interaction attempts
    # actually happened outdoors. Never navigate until the dialogue box is
    # visibly gone. This is a pixel-state observation, not a gameplay claim.
    def wem_textbox_open(frame):
        if frame.size != (800, 600):
            return False  # unknown window geometry: preserve evidence
        white = frame.getpixel((200, 425))
        green_border = frame.getpixel((200, 450))
        return (min(white) >= 245 and green_border[0] < 40 and
                green_border[1] >= 220 and 90 <= green_border[2] <= 210)

    for extra in range(1, 25):
        if not wem_textbox_open(previous):
            break
        press_key("x", hold=0.25, settle=0.6)
        if extra <= 3 or extra % 4 == 0:
            previous = snapshot(f"wem_clear_extra_{extra:02d}", previous)
        else:
            # Capture the actual state after every press, even if not
            # uploading a separate screenshot for each intermediate frame.
            _, previous = capture(args.out / "wem_clear_latest.png")
    if wem_textbox_open(previous):
        previous = snapshot("wem_dialogue_STILL_OPEN_route_blocked", previous)
        report["scope"] = ("Exploratory mGBA: Wem dialogue could not be "
                           "dismissed; route and encounters NOT verified")
        (args.out / "new_game_probe_report.json").write_text(
            json.dumps(report, indent=2) + "\n", encoding="utf-8")
        raise RuntimeError("Wem dialogue remains open after 24 additional A presses")
    previous = snapshot("wem_dialogue_confirmed_closed", previous)

    # Try the shortest exterior route toward the player's house:
    # from (10,11) go west to x=5, then north to its entrance at (5,8).
    # No position is assumed from key counts; inspect the screenshots.
    for _ in range(5):
        press_key("Left")
    previous = snapshot("house_route_west", previous)
    for _ in range(2):
        press_key("Up")
    previous = snapshot("house_route_north", previous)
    press_key("Up")
    previous = snapshot("house_entrance_attempt", previous)

    # Inspecting the *real* previous mGBA screenshots revealed a route
    # mistake: after the west/north leg the player is TWO tiles west of
    # the visible house door. An extra Up simply hits the house wall.
    # Move east along the walkable front path to the actual door column
    # (Etty map warp x=5, y=8), then approach from (5,9).
    for _ in range(2):
        press_key("Right")
    previous = snapshot("house_door_column", previous)
    press_key("Up", hold=0.26, settle=1.4)
    previous = snapshot("house_door_warp_attempt", previous)

    # One additional upward press helps reveal whether the map actually
    # transitioned into Mom's house. Keep this as evidence, not an
    # assertion that the transition succeeded.
    press_key("Up", hold=0.26, settle=1.0)
    previous = snapshot("house_door_followup", previous)

    # Independently verify that the doorway actually changed to Mom's
    # interior. Comparison of real mGBA screenshots (runs 41576466347 and
    # 41586246088) shows yellow floor overwhelmingly dominates the house,
    # whereas Etty's outdoor grass overwhelmingly dominates failed routes.
    # Never label subsequent outdoor movement as a Mom interaction.
    def confirmed_house_interior(frame):
        if frame.size != (800, 600):
            return False
        pixels = frame.crop((160, 160, 640, 480)).getdata()
        yellow = green = 0
        for red, grn, blue in pixels:
            yellow += (red > 150 and grn > 130 and blue < 150
                       and red > grn * 0.78)
            green += (grn > red + 25 and grn > blue + 10)
        print(json.dumps({"house_floor_yellow_pixels": yellow,
                          "outdoor_green_pixels": green}), flush=True)
        return yellow > 2 * green and yellow > 15000

    if not confirmed_house_interior(previous):
        previous = snapshot("house_entry_NOT_CONFIRMED", previous)
        report["scope"] = ("Real mGBA screenshots: Etty house entry failed "
                           "or is visually unconfirmed; no Mom, starter or "
                           "encounter gameplay verification claimed")
        (args.out / "new_game_probe_report.json").write_text(
            json.dumps(report, indent=2) + "\n", encoding="utf-8")
        raise RuntimeError("Player has not visually entered Mom's house")
    previous = snapshot("house_interior_VISUALLY_CONFIRMED", previous)

    # The next checkpoint investigates the interior rather than ending at
    # the threshold. Mom's map object is at (2,6), while the two exit warps
    # are (8,8)/(9,8). These are exploratory XTest inputs; the preceding
    # screenshots MUST be inspected to confirm that the house was entered
    # before interpreting any of the following as movement inside it.
    for _ in range(5):
        press_key("Left", hold=0.22, settle=0.36)
    previous = snapshot("mom_approach_west", previous)
    press_key("Up", hold=0.22, settle=0.36)
    previous = snapshot("mom_approach_north", previous)
    press_key("Left", hold=0.22, settle=0.36)
    press_key("x", hold=0.22, settle=0.7)
    previous = snapshot("mom_interact_attempt", previous)
    for _ in range(8):
        press_key("x", hold=0.18, settle=0.35)
    previous = snapshot("mom_dialogue_attempt", previous)

    # Real mGBA screenshots from build 909910d show the player at the
    # north-east edge of the dining table (approximately tile 5,5), facing
    # west. Mom is at (2,6). The earlier probe pressed A from three tiles
    # away; it could not activate her event. Try the open northern walkway
    # (y=5) toward (2,5), then face south and interact.
    # Capture EACH movement so collision or missed input is visible.
    for step in range(1, 4):
        press_key("Left", hold=0.34, settle=0.55)
        previous = snapshot(f"mom_north_walk_left_{step}", previous)
    # Actual mGBA screenshots from build 9864f1b show the player ended
    # TWO tiles west of Mom, on the same row (rather than north of her).
    # The old Down + A sequence faced an empty floor tile, so no Mom
    # dialogue could possibly trigger. Walk one tile east, face east
    # again against Mom's occupied tile, then interact with A.
    press_key("Right", hold=0.32, settle=0.60)
    previous = snapshot("mom_west_approach_east", previous)
    press_key("Right", hold=0.15, settle=0.45)
    previous = snapshot("mom_face_east", previous)
    press_key("x", hold=0.26, settle=0.90)
    previous = snapshot("mom_west_interact", previous)
    # Capture dialogue progression individually to identify a blocked
    # script, unexpected text, or a successful transition to the next
    # objective. These are observations, not assertions.
    for step in range(1, 9):
        press_key("x", hold=0.22, settle=0.45)
        if step in (1, 3, 5, 8):
            previous = snapshot(f"mom_west_dialogue_{step}", previous)

    report["scope"] = ("Exploratory mGBA frames including Etty welcome, "
                       "corrected Mom's house doorway alignment, and attempted "
                       "interior approach and corrected west-side Mom interaction. "
                       "starter battle, Rouse or Controller success asserted "
                       "without manual screenshot inspection")
    (args.out / "new_game_probe_report.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print("Probe captured actual emulator frames. No Etty/Eree gameplay "
          "state was asserted or verified.", flush=True)


if __name__ == "__main__":
    main()
