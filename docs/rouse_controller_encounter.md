# The Rouse — The Controller encounter (current approved design)

## Present-day Rouse
- Upstairs, beside the gaming console, interact with **The Controller (#96)**.
- The Controller is **Thunder/Dark**, not the ordinary Controller (#95).
- It is a **single special encounter**, never a random wild encounter.
- The console has a scripted one-time wild battle (level 30), with win/catch persistence; it still needs emulator verification.
- Its supplied original battle art is for **The Controller (#96)**.

## Unique battle requirements (partially implemented)
- Register The Controller's real species, type, original front/back graphics and battle data first.
- Use a persistent per-save flag to prevent replay after the encounter is resolved.
- Define and test behaviour for capture, defeat and running away.
- Never substitute a different species or unapproved sprite to make a test battle work.

## Past Rouse (future Time Machine feature)
- The ordinary **Controller (#95)** is found in the **past**, accessed later via the Time Machine.
- Controller (#95) is Thunder-type and evolves into The Controller (#96) with a Thunder Stone.
- Original battle artwork for ordinary Controller (#95) has **not** been supplied.
- Do not place Controller (#95) in present-day Rouse or its random encounter tables.

## Present-day random encounters (future)
Only Ritty (#18), Lily (#14), and Scientist (#16) are random Rouse encounters.
The Controller (#96) is unique and must not appear randomly.

## Implementation status
- [x] Two provisional Rouse maps and staircase links registered.
- [x] Upstairs console inspection dialogue.
- [x] Wire approved Controller front/back artwork into species slot OLD_UNOWN_C (#96) via deterministic build installer; emulator battle visual verification still pending.
- [x] Add unique The Controller battle and persistent flag (static source implementation; Delta gameplay verification pending).
- [ ] Add Time Machine access to past Rouse and ordinary Controller.
- [ ] Confirm the new sprite and Rouse console encounter in emulator; boot smoke tests are not full gameplay tests.

This document supersedes the earlier, incorrect plan that placed Controller (#95)
upstairs in the present-day Rouse.
