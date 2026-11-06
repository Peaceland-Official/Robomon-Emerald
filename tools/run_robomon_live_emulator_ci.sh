#!/usr/bin/env bash
# Reuse the same real mGBA wall-map and Factory Bag interaction probe
# that previously passed on GitHub Actions. This must not be replaced
# with an isolated title-screen renderer test.
set -euo pipefail
ROM=$(find . -maxdepth 1 -name '*.gba' -print -quit)
test -n "$ROM"
mkdir -p emulator-diagnostics
cp etty-lab-route.json emulator-diagnostics/etty-lab-route.json
export ROM
xvfb-run -a -s "-screen 0 800x600x24" bash -c '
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
  python3 tools/probe_robomon_new_game.py \
    --window "$window" \
    --out emulator-diagnostics \
    --baseline emulator-diagnostics/after_confirm.png \
    --route etty-lab-route.json \
    --presses 85 | tee emulator-diagnostics/new_game_probe.log
'
# This is the real overworld wall interaction, NOT the title-screen
# renderer hook. Do not let a successful ROM build conceal a broken
# or unverified bedroom wall-map event.
python3 - <<'PY'
import json
from pathlib import Path
folder = Path("emulator-diagnostics")
report = json.loads((folder / "new_game_probe_report.json").read_text())
wall = report.get("etty_wall_map_live", {})
assert wall.get("entry") == "actual Etty PlayerHouse 2F wall interaction", wall
assert wall.get("verified") is True, f"Real Etty wall map not verified: {wall}"
match = wall.get("artwork_match", {})
assert match.get("dark", 0) > 0.75, match
assert match.get("light", 0) > 0.75, match
assert match.get("red_stripes", 1) < 0.025, match
names = {entry["stage"]: entry for entry in report["screenshots"] if "stage" in entry}
opened = names["etty_wall_map_opened"]
after_b = names["etty_wall_map_after_b"]
assert (folder / opened["file"]).is_file(), opened
assert (folder / after_b["file"]).is_file(), after_b
assert opened["sha256"] != after_b["sha256"], "B did not visibly exit the wall map"
print("PASS: real mGBA bedroom wall interaction opened approved WORLD MAP; B exited.")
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
    entry = names[stage]
    assert (folder / entry["file"]).is_file(), entry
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

