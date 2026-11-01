# Eree encounter — implementation and QA

## Story / required behavior

- Actual playable town is `MAP_ETTY`, **not** `MAP_LITTLEROOT_TOWN`.
- Eree's building is in the lower-right of Etty, east of Professor Wem's lab.
- Exterior sign: "Definitely NOT Eree's Lair".
- Guard stops players without a ROBOMON and gives one Normal Oil (basic healing item).
- Inside the dedicated `MAP_ETTY_EREE_LAB`, Eree faces his workbench.
- Preserve the originally agreed confrontation text in `data/maps/Etty/scripts.inc`:
  "ARGH! YOU STARTLED ME! NO ONE STARTLES ME! YOU'LL PAY FOR THAT!"
- Battle against **Watcheree**, with exactly Giga Drain, Razor Leaf, Brick Break, Sleep Powder.
- Defeat sends either Riku or Mei to the actual Etty player's upstairs bedroom via `HEAL_LOCATION_ETTY_PLAYER_HOUSE_2F`; win makes Eree run off.
- Eree leaves a visible Fire Stone item ball; bag-full retries and one-time pickup must work.
- No music, no romance, no non-Robomon encounters.

## Implementation

- Dedicated map: `data/maps/Etty_EreeLab/` with independent lab layout.
- Independent exterior layout: `data/layouts/Etty/` (generated at build time).
- Eree and Watcheree art from the user's recovered Robodex original pixel art, converted at build time by `tools/install_robomon_eree.py`.
- Watcheree uses previously unused old-Unown species slot 252. Eree uses trainer ID 855.
- Eree overworld graphic uses previously unused Natu-doll slot 76.
- `tools/check_eree_encounter.py` validates structure, sprites, items and battle wiring.
- `.github/workflows/build.yml` installs art, validates maps and builds ROM. Commit status context `ROBOMON/Eree-build` is posted when permitted.

## MUST verify before declaring complete

1. GitHub Actions build succeeds on the branch. Do not assume success from code commits.
2. Open the ROM in an actual emulator and verify the entrance works both before and after obtaining a starter.
3. Inspect the exterior visually: a proper distinct laboratory facade and sign, not a misplaced NPC or blocked tile.
4. Inspect the interior visually: workbench and Eree's original sprite, proper collision and no overlaps.
5. Fight Watcheree, check exact four moves and original sprite, check victory animation and dropped Fire Stone.
6. Lose intentionally and verify home return for both Riku and Mei.
7. Check full-bag Fire Stone retry and persistence after leaving/re-entering; no duplicates.
8. Confirm Wem's lab, starter boards, Rouse and house layouts are unchanged.
9. Confirm music remains disabled in town, lab and boss battle.

## Current verification caveat

Static validation and build workflow were added, but a successful CI run and emulator gameplay/visual tests **have not yet been observed**. Until then, this is an implementation candidate, not a confirmed bug-tested release.
