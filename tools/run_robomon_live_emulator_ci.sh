#!/usr/bin/env bash
# Run the real mGBA wall-map and Factory Bag interaction probe
# that previously passed on GitHub Actions. This must not be replaced
# with an isolated title-screen renderer test.
set -euo pipefail
ROM=$(find . -maxdepth 1 -name '*.gba' -print -quit)
test -n "$ROM"
mkdir -p emulator-diagnostics
cp etty-lab-route.json emulator-diagnostics/etty-lab-route.json
# A quoted heredoc keeps the emulator window variable inside the same
# bash process. It prevents outer-shell expansion under set -u and keeps
# Xvfb session cleanup/exit codes intact.
export ROM
xvfb-run -a -s "-screen 0 800x600x24" bash -s <<'MGBA_SESSION'
  set -euo pipefail
  SDL_VIDEODRIVER=x11 SDL_AUDIODRIVER=dummy mgba -2 "$ROM" > emulator-diagnostics/mgba.log 2>&1 &
  emulator_pid=$!
  trap "kill $emulator_pid 2>/dev/null || true" EXIT
  sleep 12
  if ! kill -0 "$emulator_pid" 2>/dev/null; then
    cat emulator-diagnostics/mgba.log
    exit 1
  fi
  import -window root emulator-diagnostics/boot.png
  # Capture the title after the intro has had time to finish.
  sleep 20
  import -window root emulator-diagnostics/title.png
  # Use XTest keyboard events on the actual SDL emulator window.
  window=$(xdotool search --onlyvisible --name "mGBA" | head -n 1 || true)
  if [ -z "$window" ]; then
    window=$(xdotool search --onlyvisible --name "." | head -n 1 || true)
  fi
  if [ -z "$window" ]; then
    echo "Could not find an emulator window for input" >&2
    exit 1
  fi
  echo "mGBA window: $window ($(xdotool getwindowname "$window"))"
  xdotool windowfocus "$window"
  echo "X11 keyboard focus: $(xdotool getwindowfocus)"
  # Hold each button for multiple 60 Hz frames; a 12 ms tap can
  # fall entirely between emulator input polls and be missed.
  xdotool keydown Return
  sleep 0.35
  xdotool keyup Return
  sleep 12
  import -window root emulator-diagnostics/after_start.png
  # The first Start skips the lengthy Emerald intro; only the
  # second Start is expected to open the actual title menu.
  xdotool keydown Return
  sleep 0.35
  xdotool keyup Return
  sleep 8
  import -window root emulator-diagnostics/after_title_start.png
  # Default mGBA SDL mapping: X = GBA A (select New Game).
  xdotool keydown x
  sleep 0.35
  xdotool keyup x
  sleep 8
  import -window root emulator-diagnostics/after_confirm.png
  # Continue with real A-button presses and record screenshots at
  # milestones. This is diagnostic exploration only: do not claim
  # Etty navigation or Eree gameplay until frames are inspected.
  # The long new-game route can fail before the Factory/Bag assertions.
  # Print the real probe recorded stage and error into the CI console
  # while still failing the job; screenshots and JSON remain artifacts.
  if ! python3 tools/probe_robomon_new_game.py \
    --window "$window" \
    --out emulator-diagnostics \
    --baseline emulator-diagnostics/after_confirm.png \
    --route etty-lab-route.json \
    --presses 85 | tee emulator-diagnostics/new_game_probe.log; then
    echo "FAIL: real mGBA Factory/Bag gameplay probe did not complete."
    if [ -f emulator-diagnostics/new_game_probe_report.json ]; then
      echo "Last recorded gameplay probe state (JSON):"
      python3 -m json.tool emulator-diagnostics/new_game_probe_report.json | tail -n 150
    else
      echo "No gameplay JSON report was written; inspect mGBA logs and screenshots."
    fi
    exit 1
  fi
MGBA_SESSION
# The hanging bedroom wall map was intentionally removed. Verify that
# source-level requirement and that the post-whiteout mGBA screenshot really
# identified Mom downstairs; the Factory Bag USE test below remains mandatory.
python3 - <<'PY'
import hashlib
import json
from pathlib import Path
folder = Path("emulator-diagnostics")
report = json.loads((folder / "new_game_probe_report.json").read_text())
# The probe records screenshot metadata in report["screenshots"], not in a
# separate global `names`. Build the index from real captured frames so a
# successful Factory/Bag playthrough cannot fail with NameError here.
names = {}
for entry in report.get("screenshots", []):
    stage = entry.get("stage")
    if stage:
        assert stage not in names, f"Duplicate live screenshot stage: {stage}"
        names[stage] = entry
bedroom = json.loads(Path("data/maps/Etty_PlayerHouse_2F/map.json").read_text())
assert not any(e.get("script") == "EventScript_RegionMap"
               for e in bedroom["bg_events"]), "Removed bedroom wall map returned"
whiteout = report.get("post_whiteout_map_disambiguation", {})
assert whiteout.get("etty_mom_npc_verified") is True, (
    "Real mGBA post-whiteout Mom downstairs not confirmed", whiteout)
print("PASS: removed bedroom wall map stays removed; real Etty 1F Mom identified.")
# Independently gate the Factory NPC -> Key Items -> USE path.
# A successful ROM build or direct renderer test cannot substitute
# for these screenshots from an actual new-game mGBA session.
factory = report.get("factory_portable_map_live", {})
assert factory.get("verified") is True, f"Real Factory/Bag path not verified: {factory}"
assert factory.get("factory_gift_verified") is True, factory
assert factory.get("healer_dialogue_closed") is True, factory
match = factory.get("artwork_match", {})
assert match.get("dark", 0) > 0.75, match
assert match.get("light", 0) > 0.75, match
assert match.get("red_stripes", 1) < 0.025, match
assert factory.get("b_returns_to_bag") is True, factory
required = (
    "factory_man_greeting",
    "factory_man_gift_page_02",
    "factory_healer_question",
    "factory_healer_yes_attempt",
    "factory_bag_key_items_attempt",
    "factory_bag_world_map_use_attempt",
    "factory_bag_world_map_after_b",
)
for stage in required:
    assert stage in names, f"Missing live screenshot stage: {stage}"
    entry = names[stage]
    screenshot = folder / entry["file"]
    assert screenshot.is_file(), f"Missing live screenshot: {screenshot}"
    assert hashlib.sha256(screenshot.read_bytes()).hexdigest() == entry["sha256"], (stage, "Screenshot SHA256 mismatch")
assert names["factory_bag_world_map_use_attempt"]["sha256"] != (
    names["factory_bag_world_map_after_b"]["sha256"]
), "B did not visibly return to Bag"
print("PASS: actual ETTY FACTORY NPC gift, healer dialogue, Bag WORLD MAP and B exit.")
# Healing dialogue is confirmed, but party HP is not measured here.
PY
python3 tools/check_emulator_boot_frame.py \
  emulator-diagnostics/boot.png emulator-diagnostics/title.png \
  emulator-diagnostics/after_start.png \
  emulator-diagnostics/after_title_start.png emulator-diagnostics/after_confirm.png
python3 tools/check_emulator_progress_frames.py \
  emulator-diagnostics/boot.png emulator-diagnostics/title.png \
  emulator-diagnostics/after_start.png \
  emulator-diagnostics/after_title_start.png emulator-diagnostics/after_confirm.png

