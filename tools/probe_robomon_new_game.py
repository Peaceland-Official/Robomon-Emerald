#!/usr/bin/env python3
"""Explore the live ROBOMON new-game introduction using real mGBA inputs.

This is an *exploratory screenshot probe*, not an assertion that the player
reached Etty, selected a starter, or completed the Eree encounter. A future
test must inspect the screenshots and identify the actual game state before
making any gameplay claims.
"""
import argparse
import base64
import hashlib
import io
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



# The artifact ZIP is retained as the full-resolution evidence. Emit only a
# handful of resized PNGs in Actions logs so the actual pixels can be inspected
# even when a downloaded artifact cannot be opened by the analysis runtime.
# This is a diagnostic transport, NOT an OCR claim or automated gameplay pass.
VISUAL_REVIEW_FRAMES = {
    *(f"new_game_probe_{n:03d}.png" for n in
      (48, 50, 51, 52, 53, 58, 59, 60, 61, 62, 63, 65)),
    "new_game_probe_049.png",
    "new_game_female_gender_highlight.png",
    *(f"new_game_mom_west_dialogue_{n}.png" for n in range(1, 9)),
    # The approved Mei battle-back sprite is visible during the opening
    # transition, BEFORE Baby Bob is sent out. Publish these actual emulator
    # frames for visual inspection; frame 17 is already Baby Bob, not Mei.
    *(f"new_game_controller_dialogue_or_battle_{n:02d}.png" for n in
      (12, 13, 14, 15, 16, 17, 18, 20)),
    "new_game_post_whiteout_fade_wait_01.png",
    "new_game_post_whiteout_fade_wait_02.png",
    "new_game_post_whiteout_downstairs_route_04_right.png",
    "new_game_post_whiteout_downstairs_route_05_up.png",
    "new_game_post_whiteout_downstairs_route_06_up.png",
    "new_game_post_whiteout_downstairs_settled.png",
}


def emit_visual_review_frame(path):
    if path.name not in VISUAL_REVIEW_FRAMES:
        return
    with Image.open(path) as img:
        frame = img.convert("RGB")
        frame.thumbnail((600, 450), Image.Resampling.NEAREST)
        buffer = io.BytesIO()
        frame.save(buffer, format="PNG", optimize=True)
    encoded = base64.b64encode(buffer.getvalue()).decode("ascii")
    print(f"ROBOMON_VISUAL_PNG:{path.name}:{encoded}", flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--window", required=True, help="X11 mGBA window id")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--baseline", type=Path, required=True)
    parser.add_argument("--presses", type=int, default=85)
    parser.add_argument("--gender", choices=("male", "female"), default="male",
                        help="Gender selected in the actual live new-game menu")
    parser.add_argument("--route", type=Path, required=True,
                        help="JSON collision-aware route generated after Etty installation")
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
    # The 45-A screenshot shows Wem asking who the player is, while the
    # 65-A screenshot has already reached name entry with Riku selected.
    # Capture EVERY intermediate frame so the next diagnostic ZIP reveals
    # the actual boy/girl selection menu and its exact input timing before
    # introducing a separate female live-play probe. This adds evidence
    # without changing the established male Controller/whiteout route.
    checkpoints = sorted({14, 18, 22} | set(range(46, 66)) |
                         {max(1, round(args.presses * fraction))
                          for fraction in (0.12, 0.3, 0.53, 0.76, 1.0)})
    report = {"method": "live mGBA SDL emulator; XTest A-button presses",
              "scope": "exploratory screenshots only, NOT encounter verification",
              "presses_requested": args.presses,
              "gender_requested": args.gender, "screenshots": []}
    for number in range(1, args.presses + 1):
        # Actual screenshot 41947940878/new_game_probe_049.png shows
        # the gender menu OPEN, MALE highlighted and FEMALE immediately
        # below. Change selection with Down BEFORE the 50th A press.
        # This is an evidence-based input, not a sprite or ROM modification.
        if args.gender == "female" and number == 50:
            run("xdotool", "keydown", "Down")
            time.sleep(0.16)
            run("xdotool", "keyup", "Down")
            time.sleep(0.5)
            selected = args.out / "new_game_female_gender_highlight.png"
            digest, current = capture(selected)
            emit_visual_review_frame(selected)
            report["female_menu_selection"] = {
                "source": "41947940878 real mGBA gender menu at A press 49",
                "file": selected.name, "sha256": digest,
                "note": "Visual confirmation of FEMALE highlight still required",
            }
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
            emit_visual_review_frame(filename)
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
        emit_visual_review_frame(filename)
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
        # Run 41767099556 proved that the old SINGLE white pixel at
        # (200,425) can lie ON a grey dialogue glyph ("But you--both
        # of you!"), falsely declaring the still-locked intro complete.
        # Sample multiple blank regions and the stable emerald border.
        whites = [frame.getpixel((x, 425)) for x in (180, 250, 400, 500, 600)]
        white_count = sum(min(pixel) >= 235 for pixel in whites)
        green_border = frame.getpixel((200, 450))
        return (white_count >= 3 and green_border[0] < 40 and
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

    # Real mGBA screenshots from runs 41798571231 (Mom dialogue opened)
    # and 41813752288 (Mom interaction failed) show the SAME house map
    # but a one-tile vertical spawn difference after the door warp. The
    # approved table's pink centre starts at screen y=286 in the successful
    # frame and y=254 in the failed frame. That 32-pixel difference puts
    # the player one tile too far south, so the later Left input hits the
    # table/chair instead of reaching Mom's north corridor.
    #
    # Align against the ACTUAL captured frame, rather than assuming that
    # an extra Up is always needed (it would misroute the successful case).
    # The palette and screen geometry here are from those real screenshots.
    def pink_table_top(frame):
        if frame.size != (800, 600):
            raise RuntimeError("Cannot align Mom route: unexpected mGBA frame size")
        rows = [y for y in range(230, 340)
                if any(frame.getpixel((x, y)) == (247, 206, 239)
                       for x in range(230, 282, 2))]
        return min(rows) if rows else None

    table_top_before = pink_table_top(previous)
    report["mom_entry_alignment"] = {
        "source_runs": [41798571231, 41813752288],
        "pink_table_top_before": table_top_before,
        "expected_pink_table_top": 286,
        "reason": "One-tile vertical warp-entry difference in actual mGBA PNGs",
    }
    if table_top_before not in (254, 286):
        previous = snapshot("mom_entry_unrecognized_alignment", previous)
        raise RuntimeError(
            f"Unknown house-entry alignment: pink table top={table_top_before}")

    # Actual mGBA PNGs from failed run 41826411504 show a 0.26s Up
    # keypress moved the camera TWO tiles: table y=254 -> y=318,
    # overshooting the proven y=286 route. Use shorter, measured
    # one-tile pulses, checking the *real frame* after every press.
    # Permit recovery from a two-tile overshoot, but never continue
    # if the final alignment is unproven.
    table_top_after = table_top_before
    report["mom_entry_alignment"]["attempts"] = []
    for attempt in range(1, 5):
        if table_top_after == 286:
            break
        direction = "Up" if table_top_after < 286 else "Down"
        # 0.12s is shorter than the observed two-tile 0.26s press.
        press_key(direction, hold=0.12, settle=0.7)
        previous = snapshot(
            f"mom_entry_align_{attempt:02d}_{direction.lower()}", previous)
        observed = pink_table_top(previous)
        report["mom_entry_alignment"]["attempts"].append({
            "direction": direction, "hold_seconds": 0.12,
            "pink_table_top_before": table_top_after,
            "pink_table_top_after": observed})
        if observed is None or observed not in (254, 286, 318):
            break
        if observed == table_top_after:
            # A short tap might only turn the player; try one longer
            # pulse on the next attempt, not a blind series of moves.
            press_key(direction, hold=0.17, settle=0.7)
            previous = snapshot(
                f"mom_entry_align_{attempt:02d}_{direction.lower()}_retry",
                previous)
            observed = pink_table_top(previous)
            report["mom_entry_alignment"]["attempts"].append({
                "direction": direction, "hold_seconds": 0.17,
                "pink_table_top_after": observed})
        table_top_after = observed
    report["mom_entry_alignment"]["pink_table_top_after"] = table_top_after
    if table_top_after != 286:
        previous = snapshot("mom_entry_alignment_failed", previous)
        raise RuntimeError(
            f"House-entry alignment did not reach proven route: {table_top_after}")
    print(f"PASS: house-entry aligned to proven Mom route (pink table top "
          f"{table_top_before} -> {table_top_after})", flush=True)

    # CI run 41791894169 proved the experimental south-of-table bypass
    # is blocked: Left inputs 7-10 produced EXACTLY identical frames, and
    # after two Up inputs the screenshot SHA matched mom_approach_north.
    # That loop returned the player to the original east-of-table tile,
    # never reaching Mom. Restore the precise input sequence from successful
    # real mGBA run 41768382665, which DID open Mom's dialogue. No ROM,
    # approved art, dialogue, or map data is changed by this test correction.
    report["mom_navigation_evidence"] = {
        "failed_run": 41791894169,
        "failure": "Left 7-10 blocked; Up 2 returned to starting screenshot",
        "known_good_run": 41768382665,
        "known_good": "Mom dialogue visibly opened with north-corridor approach",
    }
    for _ in range(5):
        press_key("Left", hold=0.22, settle=0.36)
    previous = snapshot("mom_approach_west", previous)
    press_key("Up", hold=0.22, settle=0.36)
    previous = snapshot("mom_approach_north", previous)
    press_key("Left", hold=0.22, settle=0.36)
    press_key("x", hold=0.22, settle=0.7)
    previous = snapshot("mom_initial_interact_attempt", previous)
    # The known-good run dismissed eight screens before its final approach.
    # Preserve this input sequence exactly for reproducibility, but do not
    # infer NPC identity or dialogue content from changed pixels alone.
    for _ in range(8):
        press_key("x", hold=0.18, settle=0.35)
    previous = snapshot("mom_initial_dialogue_attempt", previous)
    press_key("Left", hold=0.34, settle=0.55)
    previous = snapshot("mom_one_tile_north_of_npc", previous)
    press_key("Down", hold=0.15, settle=0.45)
    previous = snapshot("mom_face_south_from_north_corridor", previous)
    press_key("x", hold=0.26, settle=0.90)
    previous = snapshot("mom_north_interact", previous)
    if not wem_textbox_open(previous):
        # Test alternate facings at the observed position before aborting.
        # Each input is captured; a textbox alone does not identify Mom.
        report["mom_facing_recovery"] = []
        for facing in ("Up", "Left", "Right", "Down"):
            press_key(facing, hold=0.09, settle=0.35)
            faced = snapshot(f"mom_face_{facing.lower()}", previous)
            press_key("x", hold=0.24, settle=0.85)
            interacted = snapshot(f"mom_interact_{facing.lower()}", faced)
            opened = wem_textbox_open(interacted)
            report["mom_facing_recovery"].append({
                "facing": facing, "textbox_open": opened,
                "pixels_changed_on_interact": changed_pixels(faced, interacted)})
            previous = interacted
            if opened:
                break
    if not wem_textbox_open(previous):
        report["scope"] = ("Real mGBA: Mom approach and facing probes "
                           "did not visibly open dialogue; Town Map, "
                           "starter and encounters NOT verified")
        (args.out / "new_game_probe_report.json").write_text(
            json.dumps(report, indent=2) + "\n", encoding="utf-8")
        raise RuntimeError("Mom interaction not observed after facing probes")

    # The known-good interaction was inferred at the north-adjacent tile.
    # Keep the downstream house-exit route anchored to that tested sequence.
    mom_interaction_tile_hypothesis = (2, 5)

    report["mom_interaction_textbox_observed"] = True
    print("PASS: Mom interaction opened a dialogue textbox in real mGBA; "
          "dialogue contents and quest state still need verification", flush=True)
    # A visible textbox is proof of interaction, not proof that the
    # Town Map was awarded. Record the next frames without asserting it.
    for step in range(1, 9):
        press_key("x", hold=0.22, settle=0.45)
        # Preserve EVERY live page to catch clipped/advanced female text.
        previous = snapshot(f"mom_west_dialogue_{step}", previous)

    # The previous mGBA run (41609066857) visibly opened Mom's textbox.
    # Continue exploring from the inferred adjacent-to-Mom position. This is
    # disposable CI gameplay, never a user save. Screenshots are evidence
    # of attempted navigation, not proof of an encounter.
    for extra in range(18):
        if not wem_textbox_open(previous):
            break
        press_key("x", hold=0.22, settle=0.45)
        _, previous = capture(args.out / "mom_clear_latest.png")
    previous = snapshot("mom_dialogue_cleared_for_exit", previous)

    # The previous live mGBA run (41632789678) proved that the guessed
    # six-Right/three-Down exit route remains INDOORS. Its first two east
    # inputs moved, but later inputs stalled against interior furniture.
    # Plan around Mom's occupied tile from the ACTUAL layout map referenced
    # by layouts.json. This is a hypothesis about player coordinates, NOT
    # evidence that the player occupies (1,6); retain every frame to check.
    import struct
    from collections import deque

    house = json.loads(Path("data/maps/Etty_PlayerHouse_1F/map.json").read_text())
    layouts = json.loads(Path("data/layouts/layouts.json").read_text())["layouts"]
    layout = next(item for item in layouts if item["id"] == house["layout"])
    width, height = layout["width"], layout["height"]
    raw = Path(layout["blockdata_filepath"]).read_bytes()
    if len(raw) != 2 * width * height:
        raise RuntimeError("House layout binary has unexpected dimensions")
    tiles = struct.unpack("<" + "H" * (width * height), raw)
    occupied = {(obj["x"], obj["y"]) for obj in house["object_events"]
                if obj.get("flag") == "0"}
    # Source-map facts, NOT inferred emulator player coordinates.
    mom_events = [obj for obj in house["object_events"]
                  if obj["script"] == "Etty_PlayerHouse_1F_EventScript_Mom"]
    if len(mom_events) != 1:
        raise RuntimeError("Expected exactly one Mom object in house map")
    mom_tile = (mom_events[0]["x"], mom_events[0]["y"])
    report["mom_source_map"] = {
        "npc_tile": list(mom_tile),
        "script": mom_events[0]["script"],
        "note": "NPC map coordinates only; emulator player position unknown"}
    if mom_tile != (2, 6):
        raise RuntimeError(f"Mom NPC moved to {mom_tile}; revise probe route")
    start, goal = mom_interaction_tile_hypothesis, (8, 7)  # UNVERIFIED player start hypothesis
    if not any((warp["x"], warp["y"]) == (8, 8) and
               warp["dest_map"] == "MAP_ETTY"
               for warp in house["warp_events"]):
        raise RuntimeError("House exit warp no longer matches expected tile")

    def house_walkable(x, y):
        return (0 <= x < width and 0 <= y < height and
                not (tiles[y * width + x] & 0xC00) and
                (x, y) not in occupied)

    # A plain shortest-path search goes east through (5,5), exactly the
    # furniture collision that stopped the last live mGBA run. Require a
    # waypoint on the western bottom corridor to test an ALTERNATE route.
    # This is an exploratory route; the engine's metatile behavior can
    # still block tiles whose map-grid collision bits are clear.
    for_route = ((-1, 0, "Left"), (0, 1, "Down"),
                 (1, 0, "Right"), (0, -1, "Up"))

    def plan_leg(origin, destination):
        frontier = deque([origin])
        parent = {origin: None}
        while frontier and destination not in parent:
            x, y = frontier.popleft()
            for dx, dy, direction in for_route:
                nxt = (x + dx, y + dy)
                if nxt not in parent and house_walkable(*nxt):
                    parent[nxt] = ((x, y), direction)
                    frontier.append(nxt)
        if destination not in parent:
            raise RuntimeError(f"No collision-aware house path: {origin} to {destination}")
        leg = []
        pos = destination
        while pos != origin:
            prev_pos, direction = parent[pos]
            leg.append({"direction": direction, "from": list(prev_pos),
                        "to": list(pos)})
            pos = prev_pos
        leg.reverse()
        return leg

    waypoint = (1, 8)
    steps = plan_leg(start, waypoint) + plan_leg(waypoint, goal)
    report["house_exit_plan"] = {
        "start_assumed_not_measured": list(start), "goal": list(goal),
        "layout_binary": layout["blockdata_filepath"], "steps": steps,
        "note": "Route is collision-aware but player coordinates unverified"}
    print("HOUSE EXIT ROUTE:", " ".join(s["direction"] for s in steps),
          flush=True)
    for n, step in enumerate(steps, 1):
        press_key(step["direction"], hold=0.24, settle=0.56)
        latest = snapshot(f"home_exit_path_{n:02d}_{step['direction'].lower()}",
                          previous)
        report.setdefault("house_exit_inputs", []).append({
            "step": n, "direction": step["direction"],
            "expected_tile_if_start_correct": step["to"],
            "changed_pixels": changed_pixels(previous, latest)})
        previous = latest
    # A SouthArrowWarp only fires on SOUTHWARD entry to the mat.
    # The planned route ends one tile north, not on the warp itself.
    press_key("Down", hold=0.25, settle=1.3)
    previous = snapshot("home_exit_warp_attempt", previous)

    # Run 41754562288 provides direct emulator screenshot evidence: the
    # player is visibly STANDING ON the orange mat after the first Down,
    # with the white exit arrow one tile BELOW. The old recovery immediately
    # moved sideways/up, never attempting the arrow's southward threshold.
    # Press Down AGAIN from the mat before guessing alternate routes.
    report["house_exit_arrow_followup"] = []
    for attempt in (1, 2):
        if not confirmed_house_interior(previous):
            break
        press_key("Down", hold=0.29, settle=1.6)
        latest = snapshot(f"home_exit_arrow_south_{attempt:02d}", previous)
        indoor = confirmed_house_interior(latest)
        report["house_exit_arrow_followup"].append({
            "attempt": attempt,
            "still_indoors": indoor,
            "changed_pixels": changed_pixels(previous, latest),
            "note": "Real emulator screenshot; verify exterior visually",
        })
        previous = latest
        if not indoor:
            break

    # Actual mGBA frames from run 41654320267 show the player moving
    # horizontally PAST the orange entrance mat: path step 10 stands
    # over the mat, step 11 stands just east of it. The previous recovery
    # swept horizontally again, but only pressed Down while EAST of the
    # mat. This is a TEST ROUTE error, not proof that the map warp fails.
    # Re-align with the mat and press Down to cross the exit threshold.
    # Capture every attempt and require a genuine outdoor colour change.
    if confirmed_house_interior(previous):
        # The engine's SouthArrowWarp checks the direction of entry.
        # Crossing the mat sideways is insufficient: step NORTH of each
        # mat column, then step SOUTH into it to trigger the warp.
        recovery = (
            ["Left", "Up", "Down"] +
            ["Left", "Up", "Down"] +
            ["Right", "Up", "Down"]
        )
        report["house_exit_recovery"] = {
            "reason": ("run 41654320267 screenshot: player crossed orange "
                       "door mat horizontally without stepping south"),
            "method": "enter orange mat from north (SouthArrowWarp); verify frame",
            "steps": [],
        }
        for n, direction in enumerate(recovery, 1):
            press_key(direction, hold=0.24, settle=0.75)
            latest = snapshot(f"home_exit_recovery_{n:02d}_{direction.lower()}",
                              previous)
            indoors = confirmed_house_interior(latest)
            report["house_exit_recovery"]["steps"].append({
                "step": n, "direction": direction,
                "changed_pixels": changed_pixels(previous, latest),
                "still_indoors": indoors,
            })
            previous = latest
            if not indoors:
                report["house_exit_recovery"]["outdoor_transition_step"] = n
                print("HOUSE EXIT: outdoor colour test passed at step "
                      f"{n}; verify screenshot for actual warp", flush=True)
                break

    # Run 41901370133: the final real mGBA recovery screenshot shows the
    # player ONE TILE EAST of the orange door mat, facing the blue exit arrow.
    # The 0.24-second horizontal pulses above skip two tiles: the player
    # alternated between the east and west sides of the mat without ever
    # standing in its column. Try a short ONE-TILE west pulse, then cross
    # the SouthArrowWarp from the north. Save every frame; this is not proof
    # of leaving the house until outdoor grass is positively observed.
    if confirmed_house_interior(previous):
        report["house_exit_mat_alignment_probe"] = {
            "evidence_run": 41901370133,
            "observed": "player one tile east of orange mat after recovery_09_down",
            "method": "short west pulse onto mat column; up then down through exit",
            "steps": [],
        }
        for n, direction in enumerate(("Left", "Up", "Down", "Down"), 1):
            press_key(direction, hold=0.105, settle=0.85)
            latest = snapshot(f"home_exit_mat_align_{n:02d}_{direction.lower()}",
                              previous)
            indoors = confirmed_house_interior(latest)
            report["house_exit_mat_alignment_probe"]["steps"].append({
                "step": n, "direction": direction,
                "changed_pixels": changed_pixels(previous, latest),
                "still_indoors": indoors,
            })
            previous = latest
            if not indoors:
                break

    # Never treat a planned path as actual movement: the next visual check
    # must confirm the player is outdoors before attempting Etty's lab.
    # Absence of yellow flooring is not proof of an outdoor warp: fades,
    # menus and textboxes also fail the interior-colour test. Require a
    # positive outdoor grass observation before attempting the Etty route.
    def confirmed_etty_outdoors(frame):
        if frame.size != (800, 600):
            return False
        pixels = frame.crop((160, 160, 640, 480)).getdata()
        grass = sum(grn > red + 25 and grn > blue + 10
                    for red, grn, blue in pixels)
        print(json.dumps({"outdoor_green_pixels_for_warp": grass}), flush=True)
        return grass > 15000

    if not confirmed_etty_outdoors(previous):
        report["scope"] = ("Real mGBA: house exit did not yield a verified "
                           "outdoor grass frame; lab route NOT attempted")
        (args.out / "new_game_probe_report.json").write_text(
            json.dumps(report, indent=2) + "\n", encoding="utf-8")
        raise RuntimeError("No verified outdoor frame after Mom house exit")
    route = json.loads(args.route.read_text(encoding="utf-8"))
    if route["start"] != [5, 9] or route["goal"] != [7, 17]:
        raise RuntimeError("Unexpected Etty lab route endpoints")
    report["lab_route_plan"] = route
    blocked_steps = 0
    for n, step in enumerate(route["steps"], 1):
        press_key(step["direction"], hold=0.23, settle=0.55)
        latest = snapshot(f"lab_path_{n:02d}_{step['direction'].lower()}", previous)
        movement = changed_pixels(previous, latest)
        report.setdefault("lab_route_input", []).append({
            "step": n, "direction": step["direction"],
            "expected_tile": step["to"], "changed_pixels": movement})
        blocked_steps = blocked_steps + 1 if movement < 100 else 0
        previous = latest
        if blocked_steps >= 3:
            report["scope"] = ("Real mGBA: planned Etty route blocked by "
                               "three consecutive non-moving screenshots; "
                               "laboratory and encounters NOT verified")
            (args.out / "new_game_probe_report.json").write_text(
                json.dumps(report, indent=2) + "\n", encoding="utf-8")
            print("NOT VERIFIED: route stalled at step", n,
                  "expected tile", step["to"], flush=True)
            return
    press_key(route["lab_entry"], hold=0.28, settle=1.3)
    previous = snapshot("lab_door_warp_attempt", previous)
    press_key("Up", hold=0.22, settle=0.9)
    previous = snapshot("lab_door_followup", previous)

    # The lab's first visit must run Professor Wem's scripted dialogue.
    # If 24 A presses produce NO change, the prior probe was not in an
    # active lab conversation and had no basis to claim starter testing.
    # Save the diagnostic screenshots and stop rather than attributing
    # later outdoor movement to The Rouse.
    lab_dialogue_moved = False
    for n in range(1, 25):
        press_key("x", hold=0.22, settle=0.4)
        if n in (1, 3, 5, 10, 15, 20, 24):
            latest = snapshot(f"lab_wem_dialogue_{n:02d}", previous)
            if changed_pixels(previous, latest) > 600:
                lab_dialogue_moved = True
            previous = latest
    report["lab_dialogue_screen_changes_observed"] = lab_dialogue_moved
    if not lab_dialogue_moved:
        report["scope"] = ("Real mGBA: Mom dialogue observed; lab route "
                           "instrumented tile by tile, but no Professor Wem "
                           "dialogue changes observed. Starter selection, "
                           "Rouse and Eree encounters NOT verified.")
        (args.out / "new_game_probe_report.json").write_text(
            json.dumps(report, indent=2) + "\n", encoding="utf-8")
        print("NOT VERIFIED: lab conversation never changed after 24 A "
              "presses; do not interpret later screens as Rouse gameplay",
              flush=True)
        return

    # The last successful live run (41760908075) reached Wem's REAL lab,
    # but 24 A presses stopped on "I wouldn't be able to complete it in my
    # lifetime!" while the introductory script was still LOCKALL. Every
    # later directional input was ignored; the old "Rouse entry" screenshot
    # was actually another line of Wem's dialogue. Do not navigate until
    # the last "BABY BILLY, BABY BOB, or SAPLING!" page is dismissed.
    report["lab_intro_finish"] = []
    for n in range(1, 25):
        if not wem_textbox_open(previous):
            break
        press_key("x", hold=0.24, settle=0.65)
        latest = snapshot(f"lab_intro_finish_{n:02d}", previous)
        report["lab_intro_finish"].append({
            "press": n, "textbox_still_open": wem_textbox_open(latest),
            "changed_pixels": changed_pixels(previous, latest)})
        previous = latest
    if wem_textbox_open(previous):
        report["scope"] = ("Real mGBA: entered Wem's laboratory, but the "
                           "introductory LOCKALL dialogue remains open; "
                           "starter and Controller gameplay NOT tested")
        (args.out / "new_game_probe_report.json").write_text(
            json.dumps(report, indent=2) + "\n", encoding="utf-8")
        raise RuntimeError("Wem's lab introductory dialogue did not close")
    report["lab_intro_textbox_closed"] = True
    previous = snapshot("lab_intro_textbox_closed", previous)

    # The approved boards are at (4,7), (6,7), (8,7). The lab's
    # actual warp arrival is at y=12, NOT y=11 as the previous probe
    # assumed. Run 41807506800 real mGBA screenshots show the player
    # still two rows below Bob's board after three Up inputs; pressing
    # A produced no textbox. Move FOUR tiles from y=12 to (6,8) so
    # the player faces Bob's board at (6,7). This is test-only.
    for n in range(1, 5):
        press_key("Up", hold=0.24, settle=0.6)
        previous = snapshot(f"lab_bob_approach_{n:02d}", previous)
    press_key("x", hold=0.24, settle=1.0)
    previous = snapshot("lab_bob_board_interaction", previous)
    if not wem_textbox_open(previous):
        report["scope"] = ("Real mGBA: no visible starter-board prompt after "
                           "approach; do not assume a ROBOMON was acquired")
        (args.out / "new_game_probe_report.json").write_text(
            json.dumps(report, indent=2) + "\n", encoding="utf-8")
        print("NOT VERIFIED: starter board interaction not observed", flush=True)
        return
    report["starter_board_dialogue_observed"] = True
    # Default YES accepts the starter; the remaining presses advance
    # rival selection and Wem's final speech. Record all key milestones.
    for n in range(1, 31):
        press_key("x", hold=0.24, settle=0.55)
        if n in (1, 2, 3, 5, 8, 12, 16, 20, 25, 30):
            previous = snapshot(f"lab_bob_selection_{n:02d}", previous)
    report["lab_starter_selection_attempted"] = True
    report["lab_starter_textbox_remaining"] = wem_textbox_open(previous)
    if wem_textbox_open(previous):
        report["scope"] = ("Real mGBA: Baby Bob selection was attempted, "
                           "but a dialogue remains open. No confirmed "
                           "starter acquisition or Rouse entry.")
        (args.out / "new_game_probe_report.json").write_text(
            json.dumps(report, indent=2) + "\n", encoding="utf-8")
        print("NOT VERIFIED: lab dialogue still open after starter selection",
              flush=True)
        return

    # The real lab's doorway is at (6,12)/(7,12). From the assumed board
    # interaction position (6,8), step SOUTH four times to cross its warp.
    for n in range(1, 6):
        press_key("Down", hold=0.25, settle=0.95)
        previous = snapshot(f"lab_exit_south_{n:02d}", previous)
        if confirmed_etty_outdoors(previous):
            break
    if not confirmed_etty_outdoors(previous):
        report["scope"] = ("Real mGBA: lab starter selection attempted but "
                           "outdoor exit not confirmed; Rouse NOT tested")
        (args.out / "new_game_probe_report.json").write_text(
            json.dumps(report, indent=2) + "\n", encoding="utf-8")
        print("NOT VERIFIED: no Etty outdoor frame after lab exit", flush=True)
        return

    # Walk from the laboratory exit to the Rouse door using the generated
    # collision-aware route, rather than the former arbitrary 3 Right,
    # 8 Up, 4 Right guess. A map path is not proof of actual movement.
    rouse_route = route.get("rouse")
    if not rouse_route or rouse_route["start"] != [7, 17] or (
            rouse_route["goal"] != [14, 9]):
        raise RuntimeError("Missing or outdated generated Rouse approach route")
    report["rouse_approach_plan"] = rouse_route
    blocked = 0
    for n, step in enumerate(rouse_route["steps"], 1):
        press_key(step["direction"], hold=0.24, settle=0.55)
        latest = snapshot(f"rouse_approach_{n:02d}_{step['direction'].lower()}",
                          previous)
        movement = changed_pixels(previous, latest)
        blocked = blocked + 1 if movement < 100 else 0
        previous = latest
        if blocked >= 3:
            report["scope"] = ("Real mGBA: Rouse outdoor approach stalled; "
                               "Controller encounter NOT verified")
            (args.out / "new_game_probe_report.json").write_text(
                json.dumps(report, indent=2) + "\n", encoding="utf-8")
            print("NOT VERIFIED: Rouse approach blocked at", n, flush=True)
            return
    # The Rouse entrance is a BG_EVENT A-button interaction on the tile
    # immediately NORTH of (14,9), not an automatic door warp.
    press_key("Up", hold=0.09, settle=0.45)
    previous = snapshot("rouse_face_door_north", previous)
    press_key("x", hold=0.26, settle=1.5)
    previous = snapshot("rouse_door_interaction", previous)
    if confirmed_etty_outdoors(previous):
        # The live run 41767099556 shows the avatar one tile EAST of
        # the actual Rouse doorway after following the static route.
        # A from that tile produced no textbox/warp. Re-align LEFT,
        # then face north and press A again, preserving both screenshots.
        press_key("Left", hold=0.24, settle=0.55)
        previous = snapshot("rouse_door_realign_left", previous)
        press_key("Up", hold=0.09, settle=0.45)
        press_key("x", hold=0.26, settle=1.5)
        previous = snapshot("rouse_door_realign_interaction", previous)
        if confirmed_etty_outdoors(previous):
            # CircleCI screenshot from 2026-11-06 still shows the player
            # one tile EAST of the visible doorway after this attempt.
            # Test a further westward tile alignment, then interact north.
            # Preserve frames so we can distinguish a blocked movement
            # from a genuinely broken BG_EVENT entrance.
            press_key("Left", hold=0.18, settle=0.65)
            previous = snapshot("rouse_door_second_left", previous)
            press_key("Up", hold=0.09, settle=0.45)
            previous = snapshot("rouse_door_second_face_north", previous)
            press_key("x", hold=0.26, settle=1.5)
            previous = snapshot("rouse_door_second_interaction", previous)
    if confirmed_etty_outdoors(previous):
        report["scope"] = ("Real mGBA: Rouse door interaction did not "
                           "produce a confirmed interior; Controller "
                           "and Rouse exit NOT verified")
        (args.out / "new_game_probe_report.json").write_text(
            json.dumps(report, indent=2) + "\n", encoding="utf-8")
        print("NOT VERIFIED: still outdoors after Rouse A-button", flush=True)
        return
    report["rouse_interior_candidate"] = True

    # First verify the downstairs exit independently of the Controller
    # battle. The player should arrive at (8,7) and trigger Rouse_Exit
    # by stepping DOWN to the (8,8) walk-on event.
    press_key("Down", hold=0.27, settle=1.5)
    previous = snapshot("rouse_walk_on_exit", previous)
    if not confirmed_etty_outdoors(previous):
        press_key("x", hold=0.25, settle=1.4)
        previous = snapshot("rouse_exit_a_fallback", previous)
    report["rouse_exit_outdoor_colour_observed"] = confirmed_etty_outdoors(previous)
    if not report["rouse_exit_outdoor_colour_observed"]:
        report["scope"] = ("Real mGBA: Rouse entry candidate, but downstairs "
                           "exit did not yield an outdoor frame; Controller "
                           "battle NOT verified")
        (args.out / "new_game_probe_report.json").write_text(
            json.dumps(report, indent=2) + "\n", encoding="utf-8")
        print("NOT VERIFIED: Rouse downstairs exit needs visual review",
              flush=True)
        return

    # Re-enter The Rouse to test its upstairs Controller. The exit script
    # returns to the same (14,9) outdoor tile facing the gated door.
    press_key("Up", hold=0.09, settle=0.45)
    press_key("x", hold=0.26, settle=1.5)
    previous = snapshot("rouse_reentry_after_exit", previous)
    if confirmed_etty_outdoors(previous):
        report["scope"] = ("Real mGBA: Rouse exit showed outdoor grass, "
                           "but re-entry failed; upstairs NOT tested")
        (args.out / "new_game_probe_report.json").write_text(
            json.dumps(report, indent=2) + "\n", encoding="utf-8")
        return

    # Plan the two indoor legs against the actual binary layouts.
    # Console at (3,1) is furniture; its only reachable interaction
    # neighbor is (3,2), facing NORTH (verified by map validator).
    def indoor_route(map_dir, origin, targets):
        m = json.loads(Path(f"data/maps/{map_dir}/map.json").read_text())
        l = next(x for x in layouts if x["id"] == m["layout"])
        w, h = l["width"], l["height"]
        data = Path(l["blockdata_filepath"]).read_bytes()
        if len(data) != 2 * w * h:
            raise RuntimeError(f"Invalid indoor collision data for {map_dir}")
        cells = struct.unpack("<" + "H" * (w * h), data)
        def free(pos):
            x, y = pos
            return 0 <= x < w and 0 <= y < h and not (
                cells[y * w + x] & 0x400)
        frontier = deque([origin])
        parents = {origin: None}
        while frontier:
            p = frontier.popleft()
            for dx, dy, direction in for_route:
                nxt = (p[0] + dx, p[1] + dy)
                if nxt not in parents and free(nxt):
                    parents[nxt] = (p, direction)
                    frontier.append(nxt)
        for target, face in targets:
            if target in parents:
                path = []
                pos = target
                while pos != origin:
                    parent, direction = parents[pos]
                    path.append(direction)
                    pos = parent
                return list(reversed(path)), face
        raise RuntimeError(f"No reachable indoor interaction in {map_dir}")

    lower_path, stair_facing = indoor_route(
        "Etty_Rouse_1F", (8, 7),
        [((8, 3), "Up"), ((7, 2), "Right"), ((9, 2), "Left")])
    report["rouse_lower_stair_route"] = lower_path
    # Actual screenshots from successful run 41877203998 and newer
    # 41880082122 show the fourth Up can ALREADY enter Rouse 2F.
    # Sending a fifth blind Up then sends the avatar BACK downstairs in
    # 41880082122. Identify the upstairs bedroom by its white bed instead
    # of assuming a fixed number of inputs across warp animations.
    def upstairs_bed_visible(frame):
        rgb = frame.convert("RGB")
        # The white downstairs cupboard caused a false positive in run
        # 41880082122 (850 pale pixels). Require BOTH the upstairs bed
        # and the violet Controller object near the bedroom's left wall.
        bed = sum(min(px) > 210 for px in
                  rgb.crop((185, 330, 255, 415)).getdata())
        violet = sum(b > r * 1.1 and b > g * 1.2 and b > 70 and r > 50
                     for r, g, b in rgb.crop((260, 260, 287, 305)).getdata())
        report.setdefault("rouse_stair_visual_probes", []).append(
            {"bed_pale_pixels": bed, "console_violet_pixels": violet})
        return bed > 400 and violet > 400

    upstairs = False
    for n, direction in enumerate(lower_path, 1):
        press_key(direction, hold=0.24, settle=0.9)
        previous = snapshot(f"rouse_lower_stair_path_{n:02d}", previous)
        if upstairs_bed_visible(previous):
            upstairs = True
            report["rouse_stair_warp_observed_after_input"] = n
            break
    if not upstairs:
        for extra in range(1, 4):
            press_key(stair_facing, hold=0.24, settle=1.4)
            previous = snapshot(f"rouse_stairs_retry_{extra:02d}", previous)
            if upstairs_bed_visible(previous):
                upstairs = True
                report["rouse_stair_warp_observed_after_input"] = len(lower_path) + extra
                break
    report["rouse_stairs_upstairs_bed_observed"] = upstairs
    if not upstairs:
        report["scope"] = ("Real mGBA: downstairs Rouse exit observed, but "
                           "upstairs bedroom was not reached; Controller "
                           "encounter NOT verified in this run.")
        (args.out / "new_game_probe_report.json").write_text(
            json.dumps(report, indent=2) + "\n", encoding="utf-8")
        print("NOT VERIFIED: no upstairs bedroom after stair inputs", flush=True)
        return
    previous = snapshot("rouse_upstairs_warp_confirmed", previous)

    upper_path, console_facing = indoor_route(
        "Etty_Rouse_2F", (7, 1), [((3, 2), "Up")])
    report["rouse_upper_console_route"] = upper_path
    for n, direction in enumerate(upper_path, 1):
        press_key(direction, hold=0.24, settle=0.65)
        previous = snapshot(f"rouse_upper_console_path_{n:02d}", previous)

    # Actual mGBA PNGs from run 41835831596 show the avatar aligned with
    # the purple console horizontally, but with an empty floor tile between
    # the avatar and console. The upstairs warp apparently finishes with a
    # one-tile walk away from its (7,1) map warp position; indoor_route's
    # assumed origin therefore leaves the avatar one row too far south.
    # Try ONE northward tile from the photographed endpoint and capture it
    # before interacting. If furniture blocks this move, the image will
    # show no translation, allowing the next run to distinguish the cases.
    previous = snapshot("rouse_console_before_final_north", previous)
    press_key("Up", hold=0.24, settle=0.65)
    previous = snapshot("rouse_console_one_tile_north", previous)

    # REAL screenshot comparison: run 41899295880 aligned the player's
    # brown-haired sprite directly under the violet console, and opened
    # THE CONTROLLER dialogue. Run 41914421728 finished one tile WEST of
    # that console; pressing A opened the HOENN region map on the wall,
    # then the probe mistakenly treated those map screens as battle.
    # Detect their horizontal separation in the *actual* mGBA image.
    # The pixel values below are from those two diagnostic PNGs, not
    # assumptions about the indoor_route's nominal starting tile.
    def console_horizontal_offset(frame):
        rgb = frame.convert("RGB")
        violet = [x for y in range(245, 305) for x in range(310, 490)
                  if rgb.getpixel((x, y)) == (156, 140, 239)]
        # 41951334712 actual female screenshot has Mei dark hair RGB
        # (66, 41, 49), while Riku uses (49, 16, 0). Both share
        # the same pixel x-center under the violet console.
        hair_colour = (66, 41, 49) if args.gender == "female" else (49, 16, 0)
        hair = [x for y in range(265, 320) for x in range(345, 455)
                if rgb.getpixel((x, y)) == hair_colour]
        if len(violet) < 12 or len(hair) < 40:
            return None
        return sum(violet) / len(violet) - sum(hair) / len(hair)

    offset = console_horizontal_offset(previous)
    report["rouse_console_horizontal_alignment"] = {
        "observed_offset_pixels": offset,
        "evidence": "41899295880 aligned (~4px), 41914421728 west (~34px)",
        "corrections": [],
    }
    for n in range(1, 3):
        if offset is None or abs(offset) <= 16:
            break
        direction = "Right" if offset > 16 else "Left"
        press_key(direction, hold=0.105, settle=0.8)
        previous = snapshot(f"rouse_console_horizontal_correct_{n:02d}_{direction.lower()}", previous)
        updated = console_horizontal_offset(previous)
        report["rouse_console_horizontal_alignment"]["corrections"].append({
            "direction": direction, "before": offset, "after": updated,
        })
        offset = updated
    report["rouse_console_horizontal_alignment"]["final_offset_pixels"] = offset
    if offset is None or abs(offset) > 16:
        report["scope"] = ("Real mGBA: upstairs console alignment uncertain; "
                           "do not confuse the wall region map with Controller battle.")
        (args.out / "new_game_probe_report.json").write_text(
            json.dumps(report, indent=2) + "\n", encoding="utf-8")
        print("NOT VERIFIED: console alignment uncertain", flush=True)
        return
    press_key(console_facing, hold=0.09, settle=0.45)
    previous = snapshot("rouse_console_face_north", previous)
    before_console = previous
    press_key("x", hold=0.25, settle=1.0)
    previous = snapshot("controller_console_first_interaction", previous)
    report["controller_first_interaction_changed_pixels"] = changed_pixels(
        before_console, previous)
    # A changed frame can be a final movement animation, not dialogue.
    # In successful run 41798571231 the first A frame changed, but the
    # following twelve A presses produced identical, textbox-free frames.
    report["controller_console_textbox_observed"] = wem_textbox_open(previous)
    # 42114356325 real mGBA screenshots: the avatar is horizontally aligned
    # under the violet console (2.25 px offset) and facing north, but A
    # produces an unchanged frame. The photographed avatar is still one
    # floor tile SOUTH of the (3,1) sign's reachable (3,2) approach.
    # Take up to two short northward steps, capture each real frame, and
    # retry A. A second north input can be blocked by the console, so
    # only a genuine dialogue textbox can establish successful entry.
    report["controller_console_vertical_retries"] = []
    if not report["controller_console_textbox_observed"]:
        for retry in range(1, 3):
            press_key("Up", hold=0.24, settle=0.8)
            previous = snapshot(f"controller_console_north_retry_{retry:02d}", previous)
            before_retry = previous
            press_key("x", hold=0.25, settle=1.0)
            previous = snapshot(f"controller_console_interaction_retry_{retry:02d}", previous)
            textbox = wem_textbox_open(previous)
            report["controller_console_vertical_retries"].append({
                "attempt": retry,
                "changed_pixels_after_a": changed_pixels(before_retry, previous),
                "textbox_observed": textbox,
            })
            if textbox:
                report["controller_console_textbox_observed"] = True
                break
    if not report["controller_console_textbox_observed"]:
        report["scope"] = ("Real mGBA: reached upstairs Rouse and corrected "
                           "console approach, but pressing A did not open dialogue "
                           "the frame; Controller battle NOT verified")
        (args.out / "new_game_probe_report.json").write_text(
            json.dumps(report, indent=2) + "\n", encoding="utf-8")
        print("NOT VERIFIED: no textbox from upstairs console A-button",
              flush=True)
        return
    # Real mGBA run 41877203998 reached "THE CONTROLLER challenges you!"
    # only at screenshot 12. Earlier tests stopped BEFORE the actual battle.
    # Advance through the challenge message and allow extra time for the
    # transition animation, then capture the real opponent healthbox and
    # Mei's battle back for manual visual verification.
    for n in range(1, 21):
        press_key("x", hold=0.23, settle=3.0 if n in (13, 14, 15) else 0.6)
        if n in (1, 2, 3, 4, 6, 8, 10, 12, 13, 14, 15, 16, 17, 18, 20):
            previous = snapshot(f"controller_dialogue_or_battle_{n:02d}", previous)

    # Real mGBA run 41899295880 visibly reached the Controller battle
    # (healthbox THE / CONTROLLER at frame 17). Frame 20 showed the
    # level-30 Controller using TACKLE against level-5 Baby Bob. Continue
    # the SAME live encounter to collect the faint/whiteout/respawn frames.
    # Do not infer the destination from setrespawn source or ROM checks:
    # the next run's screenshots must show the actual post-loss map.
    report["controller_post_battle_probe"] = {
        "starting_evidence": "mGBA 41899295880 frame 20: Controller used TACKLE",
        "a_presses": "21..36",
        "whiteout_destination_verified": False,
        "note": "Exploratory capture; review screenshots for actual Etty respawn",
    }
    for n in range(21, 37):
        press_key("x", hold=0.23, settle=1.2 if n <= 27 else 0.7)
        previous = snapshot(f"controller_battle_or_whiteout_{n:02d}", previous)

    # REAL mGBA run 41923861778: frames 28-33 show Baby Bob fainting,
    # no usable ROBOMON, and the player whiteing out. Frames 35-36 show
    # an upstairs bedroom, but this ALONE cannot establish the destination:
    # Etty_PlayerHouse_2F and Etty_Rouse_2F both reuse precisely the same
    # LittlerootTown_BrendansHouse_2F map.bin and tilesets. Descend and
    # inspect the 1F NPCs: only Etty_PlayerHouse_1F has Mom at (2, 6);
    # Rouse_1F has no object events. A screenshot of the same 2F bedroom
    # must NEVER be reported as confirmed Etty whiteout.
    # Run 41947940878 captured a completely BLACK frame at A press 36.
    # The first two attempted Right inputs occurred DURING the respawn fade
    # (first frame black, second bright); they did not move the player.
    # Wait for the *actual game pixels* to become bright before issuing
    # any movement, rather than counting fade inputs as successful steps.
    report["post_whiteout_fade_evidence"] = []
    fade_bright = 0
    for fade_step in range(1, 8):
        time.sleep(0.65)
        previous = snapshot(f"post_whiteout_fade_wait_{fade_step:02d}", previous)
        fade_bright = sum(max(px) > 135 for px in
                          previous.crop((260, 220, 545, 445)).getdata())
        report["post_whiteout_fade_evidence"].append({
            "step": fade_step, "bright_pixels": fade_bright,
            "source": "real mGBA screenshot",
        })
        if fade_bright > 30000:
            break
    if fade_bright <= 30000:
        report["scope"] = ("Real mGBA: whiteout fade did not visibly finish; "
                           "downstairs and Etty destination NOT verified")
        (args.out / "new_game_probe_report.json").write_text(
            json.dumps(report, indent=2) + "\n", encoding="utf-8")
        print("NOT VERIFIED: whiteout still dark after fade wait", flush=True)
        return

    report["post_whiteout_map_disambiguation"] = {
        "source_run": 41923861778,
        "whiteout_text_observed": True,
        "shared_2f_layout": "LittlerootTown_BrendansHouse_2F/map.bin",
        "expected_etty_heal_tile": [4, 2],
        "expected_downstairs_warp": [7, 1],
        "route_from_heal_tile": ["Right", "Right", "Right", "Right", "Up"],
        "etty_mom_npc_verified": False,
        "route_correction_evidence": (
            "41947940878 actual frame 36 is BLACK after whiteout; "
            "first two Right presses were consumed by fade, third turned "
            "and fourth moved one tile. Now wait for a bright frame "
            "BEFORE the four-Right/two-Up movement sequence. "
            "Do not assert Etty without downstairs Mom screenshot."
        ),
        "note": "Review actual 1F screenshots and identify Mom; 2F art is identical.",
    }
    # Run 41951334712 REAL frame 05_up already shows Etty 1F with Mom
    # standing left of the pink table. Frame 06_up WARPS BACK upstairs;
    # never issue the redundant sixth movement during destination proof.
    for n, direction in enumerate(
            ("Right", "Right", "Right", "Right", "Up"), 1):
        # A new direction initially turns the avatar without moving.
        # In actual 41936238475, the first Right and first Up each changed
        # fewer than 700 pixels; the following two Right presses MOVED.
        # Therefore the earlier 3-Right/1-Up route stopped at (6,2)
        # facing north, not on the (7,1) staircase warp.
        # Keep horizontal presses short to avoid skipping tiles.
        press_key(direction, hold=0.105 if direction == "Right" else 0.24,
                  settle=1.1)
        previous = snapshot(
            f"post_whiteout_downstairs_route_{n:02d}_{direction.lower()}",
            previous)
    previous = snapshot("post_whiteout_downstairs_wait", previous)
    time.sleep(2.0)
    previous = snapshot("post_whiteout_downstairs_settled", previous)
    # Actual 41951334712 frame 05_up: Mom at x~208, y~388,
    # dark-brown hair RGB (123,66,66) and pink dress (214,115,165).
    # Check BOTH sprite colours in the photographed 1F NPC region;
    # Rouse has no Mom NPC. A camera shift may give a false negative,
    # never claim verification without this visual evidence.
    mom_crop = previous.crop((195, 370, 222, 408))
    mom_pixels = list(mom_crop.getdata())
    mom_hair = sum(px == (123, 66, 66) for px in mom_pixels)
    mom_pink = sum(px == (214, 115, 165) for px in mom_pixels)
    mom_visible = mom_hair > 80 and mom_pink > 12
    report["post_whiteout_map_disambiguation"]["mom_sprite_pixels"] = {
        "hair": mom_hair, "pink": mom_pink,
        "region": [195, 370, 222, 408],
        "source": "actual 41951334712 downstairs frame 05_up",
    }
    report["post_whiteout_map_disambiguation"]["etty_mom_npc_verified"] = mom_visible
    print(f"ETTY WHITEOUT: Mom NPC visually {'CONFIRMED' if mom_visible else 'NOT VERIFIED'} "
          f"(hair={mom_hair}, pink={mom_pink})", flush=True)

    # Continue the SAME real save after confirming Mom downstairs. The
    # Etty bedroom has the approved physical wall map at (2,1), reachable
    # from the tile (2,2). This tests the actual overworld A interaction,
    # not the separate CI-only direct renderer hook.
    report["etty_wall_map_live"] = {
        "entry": "actual Etty PlayerHouse 2F wall interaction",
        "verified": False,
        "note": "Exploratory mGBA screenshots; never substitute direct renderer hook",
    }
    if mom_visible:
        try:
            # We are one step below the downstairs staircase in the actual
            # Mom-confirmation screenshot. Step north to warp upstairs.
            press_key("Up", hold=0.24, settle=1.6)
            previous = snapshot("etty_wall_map_return_upstairs", previous)
            wall_path, wall_facing = indoor_route(
                "Etty_PlayerHouse_2F", (7, 2), [((2, 2), "Up")])
            report["etty_wall_map_live"]["planned_route"] = wall_path
            for n, direction in enumerate(wall_path, 1):
                press_key(direction, hold=0.24, settle=0.7)
                previous = snapshot(
                    f"etty_wall_map_approach_{n:02d}_{direction.lower()}", previous)
            # Run 42148630295 shows the post-whiteout staircase warp can
            # deposit the avatar ONE tile west of the assumed (7,2) origin.
            # Five planned Left steps then stop at (1,2), beside the actual
            # (2,1) WORLD MAP: repeated A presses leave the screen unchanged.
            # Measure the violet cabinet one tile EAST of the map against
            # the player's hair in real screenshots. When standing directly
            # below the map, the cabinet is about 32 screen pixels to the
            # right of the avatar; in the failed run it was about 65px.
            def bedroom_map_alignment(frame):
                rgb = frame.convert("RGB")
                violet = [x for y in range(260, 315) for x in range(350, 615)
                          if rgb.getpixel((x, y)) == (156, 140, 239)]
                hair_colour = ((66, 41, 49) if args.gender == "female"
                               else (49, 16, 0))
                hair = [x for y in range(265, 320) for x in range(350, 455)
                        if rgb.getpixel((x, y)) == hair_colour]
                if len(violet) < 20 or len(hair) < 30:
                    return None
                return sum(violet) / len(violet) - sum(hair) / len(hair)

            offset = bedroom_map_alignment(previous)
            report["etty_wall_map_live"]["alignment_corrections"] = []
            for retry in range(1, 4):
                if offset is None:
                    raise RuntimeError("Cannot visually locate bedroom map cabinet and player")
                if 16 <= offset <= 48:
                    break
                direction = "Right" if offset > 48 else "Left"
                press_key(direction, hold=0.20, settle=0.75)
                previous = snapshot(
                    f"etty_wall_map_align_{retry:02d}_{direction.lower()}", previous)
                new_offset = bedroom_map_alignment(previous)
                report["etty_wall_map_live"]["alignment_corrections"].append({
                    "direction": direction, "before": offset, "after": new_offset})
                offset = new_offset
            report["etty_wall_map_live"]["cabinet_offset_pixels"] = offset
            if offset is None or not 16 <= offset <= 48:
                raise RuntimeError(f"Bedroom map alignment not verified: {offset}")
            press_key(wall_facing, hold=0.09, settle=0.55)
            previous = snapshot("etty_wall_map_face_north", previous)
            # Run 42088156881 proved the first A began PRINTING the
            # two-line wall message, while the second A only finished
            # printing it: the second screenshot still showed the textbox.
            # A further fresh A press is needed to dismiss the message.
            # Capture every step and stop only on a visually matched map.
            press_key("x", hold=0.25, settle=2.5)
            previous = snapshot("etty_wall_map_dialogue", previous)
            from probe_robomon_world_map import map_similarity
            reference = Image.open("graphics/robomon/world_map.png").convert("RGB")
            verified = False
            report["etty_wall_map_live"]["dialogue_advance_attempts"] = []
            for attempt in range(1, 5):
                press_key("x", hold=0.20, settle=2.4)
                previous = snapshot(
                    f"etty_wall_map_advance_{attempt:02d}", previous)
                # The Xvfb root screenshot is 800x600; mGBA's 2x
                # GBA screen occupies (160,140)-(640,460).
                game_screen = previous.crop((160, 140, 640, 460))
                dark, light, stripes = map_similarity(game_screen, reference)
                verified = dark > 0.75 and light > 0.75 and stripes < 0.025
                report["etty_wall_map_live"]["dialogue_advance_attempts"].append({
                    "attempt": attempt, "dark": dark, "light": light,
                    "red_stripes": stripes, "map_visible": verified})
                if verified:
                    previous = snapshot("etty_wall_map_opened", previous)
                    break
            report["etty_wall_map_live"]["artwork_match"] = {
                "dark": dark, "light": light, "red_stripes": stripes}
            report["etty_wall_map_live"]["verified"] = verified
            print("ETTY WALL MAP actual A-button interaction:",
                  "CONFIRMED" if verified else "NOT VERIFIED",
                  f"dark={dark:.3f} light={light:.3f} stripes={stripes:.3f}",
                  flush=True)
            if verified:
                press_key("z", hold=0.20, settle=2.0)
                previous = snapshot("etty_wall_map_after_b", previous)
        except Exception as exc:
            report["etty_wall_map_live"]["error"] = str(exc)
            print("ETTY WALL MAP actual interaction NOT VERIFIED:", exc,
                  flush=True)

    # Optional live extension: after the REAL wall-map interaction, travel
    # through the house exit to ETTY FACTORY, speak to its Mysterious Man,
    # and explore the normal Bag UI. This never enters Eree's Lab and does
    # not change the distributed ROM. The screenshots, not planned routes,
    # determine what is actually verified.
    report["factory_portable_map_live"] = {
        "verified": False, "factory_gift_verified": False,
        "note": "Exploratory actual mGBA navigation, no CI entry hook"}
    if report["etty_wall_map_live"].get("verified"):
        try:
            return_path, _ = indoor_route(
                "Etty_PlayerHouse_2F", (2, 2), [((7, 2), "Up")])
            report["factory_portable_map_live"]["bedroom_exit_route"] = return_path
            for n, direction in enumerate(return_path, 1):
                press_key(direction, hold=0.20, settle=0.60)
                if n == len(return_path):
                    previous = snapshot("factory_route_bedroom_stairs", previous)
            press_key("Up", hold=0.23, settle=1.8)
            previous = snapshot("factory_route_downstairs_warp", previous)
            if not confirmed_house_interior(previous):
                raise RuntimeError("House interior not visible after upstairs stairs")
            # The stair warp deposits the player near (8,2) on the 1F map.
            # Do not reuse the earlier Mom-dialogue exit hypothesis.
            lower_path, _ = indoor_route(
                "Etty_PlayerHouse_1F", (8, 2), [((8, 7), "Down")])
            report["factory_portable_map_live"]["downstairs_exit_route"] = lower_path
            # The upstairs warp may place the avatar one tile beyond the
            # source warp coordinate. Detect the ACTUAL grass transition
            # after every step to avoid walking an extra tile outside.
            outside = False
            for n, direction in enumerate(lower_path, 1):
                press_key(direction, hold=0.20, settle=0.6)
                previous = snapshot(f"factory_route_exit_leg_{n:02d}", previous)
                if confirmed_etty_outdoors(previous):
                    outside = True
                    break
            if not outside:
                for attempt in range(1, 4):
                    press_key("Down", hold=0.22, settle=1.4)
                    previous = snapshot(
                        f"factory_route_exit_arrow_{attempt:02d}", previous)
                    if confirmed_etty_outdoors(previous):
                        outside = True
                        break
            if not confirmed_etty_outdoors(previous):
                raise RuntimeError("No positively identified Etty outdoor frame")
            route_to_factory = json.loads(args.route.read_text())["factory"]
            if (route_to_factory["start"] != [5, 9] or
                    route_to_factory["goal"] != [32, 22] or
                    route_to_factory["dest_map"] != "MAP_ETTY_FACTORY"):
                raise RuntimeError("Unexpected Factory route plan")
            report["factory_portable_map_live"]["outside_route"] = route_to_factory
            for n, step in enumerate(route_to_factory["steps"], 1):
                press_key(step["direction"], hold=0.18, settle=0.45)
                if n % 5 == 0 or n == len(route_to_factory["steps"]):
                    previous = snapshot(f"factory_route_outside_{n:03d}", previous)
            press_key("Up", hold=0.23, settle=1.8)
            previous = snapshot("factory_route_entrance", previous)
            press_key("Up", hold=0.20, settle=1.2)
            previous = snapshot("factory_route_entrance_followup", previous)
            # First photograph the interior. Do not identify the room as
            # Factory solely because a static path said it should be there.
            # If the entrance failed, subsequent NPC and Bag frames will
            # expose the mistake rather than creating a false pass.
            man_path, man_face = indoor_route(
                "Etty_Factory", (6, 11), [((4, 10), "Up")])
            report["factory_portable_map_live"]["man_route"] = man_path
            for n, direction in enumerate(man_path, 1):
                press_key(direction, hold=0.20, settle=0.65)
                previous = snapshot(f"factory_man_approach_{n:02d}", previous)
            press_key(man_face, hold=0.08, settle=0.6)
            press_key("x", hold=0.23, settle=1.6)
            previous = snapshot("factory_man_greeting", previous)
            for n in range(1, 9):
                press_key("x", hold=0.20, settle=0.8)
                previous = snapshot(f"factory_man_gift_page_{n:02d}", previous)
            # Probe normal Start -> Bag -> Key Items -> USE, not a direct
            # call to FieldInitRegionMap. UI positions are hypotheses until
            # the captured frames are inspected; only artwork matching can
            # mark the portable map as verified.
            for n in range(12):
                if not wem_textbox_open(previous):
                    break
                press_key("x", hold=0.19, settle=0.6)
                _, previous = capture(args.out / "factory_dialogue_clear.png")
            # Interact with the Factory scientist separately: healing must
            # not be confused with the map gift or Eree's laboratory.
            healer_path, healer_face = indoor_route(
                "Etty_Factory", (4, 10), [((9, 9), "Up")])
            report["factory_portable_map_live"]["healer_route"] = healer_path
            for n, direction in enumerate(healer_path, 1):
                press_key(direction, hold=0.19, settle=0.6)
                if n == len(healer_path):
                    previous = snapshot("factory_healer_approach", previous)
            press_key(healer_face, hold=0.08, settle=0.6)
            press_key("x", hold=0.22, settle=1.5)
            previous = snapshot("factory_healer_question", previous)
            press_key("x", hold=0.22, settle=1.4)
            previous = snapshot("factory_healer_yes_attempt", previous)
            # Real mGBA run 42138142846 showed that the third follow-up
            # A closed the healer textbox. A blind fourth A immediately
            # re-opened the scientist's "Welcome to the Factory!" dialogue.
            # Subsequent Start/Bag inputs were swallowed by that textbox.
            # Stop on the *observed* closed frame instead of blindly
            # pressing A four times (or claiming a Bag bug).
            for n in range(1, 9):
                press_key("x", hold=0.20, settle=0.7)
                previous = snapshot(f"factory_healer_page_{n:02d}", previous)
                if not wem_textbox_open(previous):
                    break
            healer_closed = not wem_textbox_open(previous)
            report["factory_portable_map_live"]["healer_dialogue_closed"] = healer_closed
            if not healer_closed:
                raise RuntimeError("Factory healer dialogue did not close; refusing Bag navigation")
            # These frames prove the healing script's dialogue, but do not
            # measure party HP before/after, so do not claim HP verification.
            press_key("Return", hold=0.23, settle=1.4)
            previous = snapshot("factory_start_menu", previous)
            if wem_textbox_open(previous):
                raise RuntimeError("Start did not open: Factory healer textbox still visible")
            # Real mGBA run 42144678603 shows that the Start menu opens
            # with BAG *already selected*. Moving Down twice selected SAVE,
            # and the following input opened the save confirmation instead
            # of the Bag. Keep the initial BAG selection and press A once.
            previous = snapshot("factory_start_menu_bag_highlight", previous)
            press_key("x", hold=0.23, settle=1.4)
            previous = snapshot("factory_bag_open_attempt", previous)
            # Real mGBA run 42157837650 showed that RIGHT from ITEMS
            # switches to POKE BALLS, not KEY ITEMS. The pocket enum in
            # include/constants/item.h is ITEMS=0, BALLS=1, TMHM=2,
            # BERRIES=3, KEY ITEMS=4; src/item_menu.c wraps LEFT from
            # pocket 0 to POCKETS_COUNT-1 (KEY ITEMS). Do not accidentally
            # select an empty POKE BALLS pocket and then close the Bag.
            press_key("Left", hold=0.18, settle=0.8)
            previous = snapshot("factory_bag_key_items_attempt", previous)
            press_key("Down", hold=0.18, settle=0.55)
            previous = snapshot("factory_bag_world_map_highlight_attempt", previous)
            press_key("x", hold=0.23, settle=0.85)
            previous = snapshot("factory_bag_world_map_context_attempt", previous)
            press_key("x", hold=0.23, settle=2.2)
            previous = snapshot("factory_bag_world_map_use_attempt", previous)
            from probe_robomon_world_map import map_similarity
            reference = Image.open("graphics/robomon/world_map.png").convert("RGB")
            game_screen = previous.crop((160, 140, 640, 460))
            dark, light, stripes = map_similarity(game_screen, reference)
            verified = dark > 0.75 and light > 0.75 and stripes < 0.025
            report["factory_portable_map_live"]["artwork_match"] = {
                "dark": dark, "light": light, "red_stripes": stripes}
            print("FACTORY PORTABLE WORLD MAP actual Bag UI:",
                  "CONFIRMED" if verified else "NOT VERIFIED",
                  f"dark={dark:.3f} light={light:.3f} stripes={stripes:.3f}",
                  flush=True)
            if not verified:
                raise RuntimeError("WORLD MAP did not open through actual Bag USE")
            press_key("z", hold=0.20, settle=1.5)
            previous = snapshot("factory_bag_world_map_after_b", previous)
            after_b = previous.crop((160, 140, 640, 460))
            exit_dark, exit_light, _ = map_similarity(after_b, reference)
            exit_verified = not (exit_dark > 0.75 and exit_light > 0.75)
            report["factory_portable_map_live"]["b_returns_to_bag"] = exit_verified
            if not exit_verified:
                raise RuntimeError("B did not exit portable WORLD MAP back to Bag")
            # The only WORLD MAP acquisition in this clean new-game route
            # is the Mysterious Man's Factory gift. Reaching its Bag USE
            # action after his dialogue confirms actual item acquisition,
            # not merely a screenshot of the gift text.
            report["factory_portable_map_live"]["factory_gift_verified"] = True
            report["factory_portable_map_live"]["verified"] = True
        except Exception as exc:
            report["factory_portable_map_live"]["error"] = str(exc)
            print("FACTORY / PORTABLE WORLD MAP live probe NOT VERIFIED:",
                  exc, flush=True)

    report["scope"] = ("Real mGBA screenshots include Rouse entry/exit, "
                       "Controller battle and post-battle A-button probe. "
                       "Review actual frames before claiming Mei's live "
                       "sleeves, female Mom dialogue or Etty whiteout.")
    (args.out / "new_game_probe_report.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8")
    # A successful build must not conceal a failed real-world Bag path.
    # This is the actual Factory gift -> Start -> Bag -> Key Items -> USE
    # interaction, not the separate CI-only renderer entry hook.
    if not report.get("factory_portable_map_live", {}).get("verified"):
        raise RuntimeError(
            "Real mGBA portable WORLD MAP Bag entry/B exit was not verified; "
            "inspect new_game_factory_bag_* screenshots and probe report")
    print("Real mGBA WORLD MAP Bag entry and B exit VERIFIED.", flush=True)
    print("Probe captured Controller/Rouse exploration screenshots; "
          "battle and name NOT automatically verified.", flush=True)


if __name__ == "__main__":
    main()
