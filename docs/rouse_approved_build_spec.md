# The Rouse — approved build specification

## Exterior and access
- Etty: independent **two-storey yellow house with a red pitched roof**.
- Door entry requires the player to own at least one starter Robomon.
- Do not reuse Eree's Lair as The Rouse.
- Preserve the player's ability to leave both floors via working stairs/warps.

## Ground floor
- Living room with sofa and television.
- Dining table with chairs.
- Kitchen.
- Painting area.
- Indoor roaming/random encounter pool: **Lily (#14), Scientist (#16), Ritty (#18) only**.
- Do not place Controller or The Controller in random encounter tables.

## Upstairs
- Master bedroom.
- Children's bedroom with **grey/red bed and yellow/orange bed**.
- TV and gaming console.
- Beside the console: one interactable **The Controller (#96)**. The player's A-button interaction reads:
  "There is a controller on the table. It seems to be alive."
- Interaction starts the one-time special encounter with The Controller. The original level-7 encounter proposal needs confirmation before gameplay implementation.
- Record a persistent event flag after the encounter is resolved so the same present-day object cannot be repeatedly farmed.
- Time Machine later provides a **past-timeline Rouse** encounter with normal **Controller (#95)**. This is a separate encounter and does not remove previously caught Robomon.

## Etty obtainable roster
The five obtainable Robomon for the Etty chapter are:
1. Chosen starter: Baby Billy, Baby Bob, or Sapling.
2. Ritty.
3. Lily.
4. The Controller.
5. Scientist.

## Art supplied vs missing
Original approved front/back pixel art supplied: **Lily, Scientist, Ritty, The Controller**.
Do not mislabel The Controller artwork as normal Controller.
Normal Controller and the other evolutions' artwork will be supplied later. Do not invent sprites.

## Implementation checklist
- [ ] Build dedicated Rouse layouts, collision data, and map registration.
- [ ] Add Etty exterior warp and Rouse interior return warp.
- [ ] Implement starter ownership entry check.
- [ ] Add stairs and two-floor interiors.
- [ ] Register Lily, Scientist, Ritty, The Controller as active species with their actual supplied graphics.
- [ ] Implement their approved types and battle data.
- [ ] Implement three-species indoor random encounters.
- [ ] Add unique The Controller object, A-button script, and persistent encounter flag.
- [ ] Add Time Machine past timeline and normal Controller after artwork is supplied.
- [ ] Compile and playtest on Delta.

**Status:** This document is a build specification, not proof that the maps or species are in the ROM.
