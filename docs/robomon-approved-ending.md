# ROBOMON — Approved Ending: The Betrayal of Lee

Status: **User-approved story canon**, with the victory sequence clarified December 9, 2026. Preserve dialogue wording; wrap lines only for GBA textboxes. Lee's six-member ROBOMON team is confirmed below; do not invent moves, abilities, held items, Force roster, character artwork, or unspecified NPC dialogue.

## Jaden, secretly Lee
After the player saves MiningVille, they first meet Jaden. Jaden appears friendly, offers occasional useful journey items at selected locations, and does **not** follow the player. His identity as Lee must remain secret until the castle reveal.

First meeting:
> Jaden: “Hello! I’m Jaden! And… after seeing what you did there? I’m extremely impressed and intrigued on how you did it! Let’s be friends! Yes?! THANK YOU SO MUCH! Take this as a thank you!”

One-time reward: **x2 Normal Oil and x40 Roboboards**, with inventory-safe granting and no music (SFX only).

## Forces and WORLD MAP
The WORLD MAP cursor must navigate freely between **every world-map location** in all four directions, without trapped or disconnected nodes. **Teleportation to any valid destination unlocks only after the player collects/catches ALL the Forces**, *not* after the entire game ends. Safe landing positions required.

After the player returns from catching all Forces, Jaden is waiting:
> Jaden: “Hey! I can’t believe you actually did it! You should go fight Lee now! Here’s the map to his castle!”

He gives the player a map to **Lee's Castle** in Etty. Catching Death fades to black and returns the player to Etty to meet Jaden; the Forces’ circle and Time Rift are not unlocked yet.

## Lee's Castle — throne-room betrayal
When the player enters, **Jaden faces away from the player toward his throne, wearing his Jaden outfit**. He speaks without turning:
> Jaden: “I can’t believe you actually did it.. got every force.. your gullibility was perfect for my plan. Now you’ll be handing those over to me.”

> Y/N: “What? What do you mean, Jaden?”

While facing away, change Jaden's sprite to his **Lee outfit**; then animate his turn to face the player. The true appearance is revealed at that moment:
> ???: “There never was a Jaden - there was only ever… LEE!”

> “Traitor Lee challenges you!”

Lee fights with **his own ROBOMON team**, NOT the Forces. **Every member is level 100**. **Approved EXACT SEND-OUT ORDER (all level 100): 1. Leon; 2. Boqueen; 3. ShadowMaw; 4. Prowstaff; 5. The Corrupted One; 6. The Sands of Time.** Moves, abilities and held items remain TBD with user. Do not generate unapproved sprites.

## Special loss sequence and rematch
If the player loses to Traitor Lee, fade to a completely black screen:
> Lee: “Really? Down so fast?”

Present exactly two choices:
- **Get back up:** The player gets up in the throne room, their **entire ROBOMON party is fully healed**, and Lee says “ARGH YOU NEVER FALL, DO YOU?!” Immediately rematch. **Lee's individual ROBOMON retain their remaining lower HP** from the previous attempt, including any fainted team members; NEVER heal or reset Lee's party when choosing Get back up. This is explicitly approved, so repeated battles are winnable. Repeat after every loss.
- **Castle Entrance:** Return to the castle entrance. On re-entry, the Jaden-to-Lee betrayal cutscene **repeats**. **Lee's entire ROBOMON team is restored to full HP ONLY when the player chooses Castle Entrance and re-enters for a fresh attempt.** This is explicitly approved.

Do not apply normal whiteout/return-to-house handling. Preserve player items and Forces. Handle special battle callbacks and persisted enemy HP without softlocks.

## Victory and reward
On defeat, Lee says exactly:
> “What? No?! How is this possible! I’ve never been beat! How could I lose to - a simple child! No.. I refuse. Fine. Take it. My most prized possession.”

Then:
> “Lee gave you a Shiny Charm!”

Give **one Shiny Charm** (real usable item, not merely dialogue), with safe inventory handling and one-time reward logic.

Lee continues:
> “But mark my wor- my words. I will return. And I will *coughs* reshape this world to how I want it to be”

Then:
> “Lee ran away”

Animate Lee running away. After defeating Lee, fade to black and show all ten Forces standing in a circle around the player. Light and Nature address the player. The Forces open the gold Time Rift in the separate scientists’ room reached through the small back door in Prof. Wem’s lab. Offer Yes/No travel: Yes goes directly to the scientists’ room; No returns to the castle and leaves the Rift open.

Defeating Lee completes the main story. Robodex completion and optional shiny hunting are postgame activities. A reward for collecting every ROBOMON is planned but undecided; do not grant a placeholder reward.

## Return to Etty — celebration
After defeating Lee, when the player returns to **Etty**, everyone is waiting in the town square to celebrate. **Professor Wem, Mom, and other relevant story characters** are present, each with distinct congratulatory dialogue, in the spirit of:
> “WELL DONE! YOU DID IT! YOU SAVED US ALL!”

The townspeople have different congratulatory lines and should leave the paths open.

## Implementation safeguards
Preserve existing Etty/MiningVille/Factory/Controller content, approved user art, and ROBOMON's no-music, no-magic, no-romance rules. Use GitHub Actions for repository builds, and verify gameplay in mGBA before marking features complete.
