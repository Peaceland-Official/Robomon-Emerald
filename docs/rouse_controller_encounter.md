# The Rouse — Controller special encounter (approved design)

## Location
- Upstairs in the Rouse kids' bedroom, on the table beside the gaming console.
- A visible controller object is interacted with by facing it and pressing A.
- Controller (#95) is Thunder-type and never appears in random encounters.

## Interaction
Display exactly:
> There is a controller on the table. It seems to be alive.

Advance dialogue and begin a wild battle against Controller (#95), level 7 (proposed level).
The encounter must use the actual registered Controller species and approved artwork, not a placeholder species in the shipped game.

## Persistent state
- Use a persistent per-save encounter-completed flag; never a temporary map flag.
- The first interaction consumes the unique encounter regardless of capture, defeat or running away.
- If Controller is caught, hide/remove the visible controller object immediately; it must remain absent on revisiting the Rouse.
- If Controller is defeated or the player runs away, the normal encounter is also spent. The Time Machine is the only later replay route.
- The encounter must not restart by leaving/re-entering the room, resetting the game, or interacting with the empty table.
- The later-game Time Machine may reopen this encounter without removing or overwriting any Controller previously captured. Its unlock and replay system are future work.

## Evolution
- Controller (#95, Thunder) evolves to The Controller (#96, Thunder/Dark) only by using a Thunder Stone.
- No level-based evolution; no level requirement.

## Implementation checklist (not yet implemented)
- [ ] Register Controller and The Controller species, graphics, types and evolution.
- [ ] Create the upstairs Rouse map and gaming-console/table event coordinates.
- [ ] Add a persistent flag and object visibility tied to it.
- [ ] Wire A-button script, exact dialogue, and battle with capture support.
- [ ] Consume encounter on battle end (catch/defeat/run), remove object on capture.
- [ ] Ensure Controller absent from all random encounter tables.
- [ ] Implement late-game Time Machine replay separately.
- [ ] Build ROM and test all three outcomes, persistence and evolution in Delta.

This file records approved behaviour. It is not a claim that the ROM already implements it.
