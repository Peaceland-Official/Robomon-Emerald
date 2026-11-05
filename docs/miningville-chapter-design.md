# Miningville chapter and footsteps — approved design

DESIGN ONLY; not implemented or emulator tested.

## Artwork and maps
Use user's supplied angry King Prower, Beast Prower, and seated Prower illustrations. No AI image generation. Build a walkable throne room with red carpet, gold pillars/decorations and brown throne; player walks to seated Prower and presses A. Guards may get new sprites; Juswer and servants use existing NPCs.

## Story
Arrival: Juswer says 'Oh my! A visitor! Please…. you must help us!' looks side to side and says 'Guh - I must be off! Please, take this…' He gives note: 'King Prower is forcing us to mine in these dungeons!' Then 'Also! You’ll need this,' and gives Miningville town map.
Castle guard pretends to be nice: 'Ahhh! A visitor! Please follow me! I’ll take you to your room!' Escort to luxury room. Wall castle map: A views; B prompts take map? No closes; Yup removes wall map and adds portable castle map to Bag. Prower on throne: 'Hello, esteemed guest! You may travel and document anywhere in the castle! Just.. not the basement :)'. Later a guard directs player to cafeteria. Keep rescue section medium length; exact middle dialogue needs approval.
After freeing prisoners, Prower orders 'GUARDS! SEIZE THEM!' Servants say 'Y/N! We’ll handle the guards! You beat Prower!' Prower says 'YOU! COME HERE YOU LITTLE-' and sends Beast Prower. After Beast Prower is defeated, player can attempt to catch level 30 King Prower; capture NOT guaranteed. King Prower evolves into Beast Prower at level 40.
If all party ROBOMON faint: servants say 'We’re not letting you die! You’ve done so much for us' then system message 'The servants poured Normal Oil and threw De-Rusters on your ROBOMON!' De-Rusters revive; Normal Oil heals; retry possible.

## Footsteps — entire game
Original, subtle Minecraft-style surface-specific step sounds, not copied Minecraft samples. Grass rustle, stone taps, wood knocks, gravel crunch, sand shuffle, carpet muffled, water splashes, metal clinks. Alternate variants at step cadence, low volume, preserve other SFX, no music. Implement via GBA metatile surface behavior and sound engine; test in mGBA.

## Remaining work
- [ ] Implement maps, story events, species, evolution and capture.
- [ ] Import approved sprites.
- [ ] Implement global footsteps and GBA audio assets.
- [ ] Compile in Actions and verify gameplay in emulator.
- [ ] Preserve Etty, Eree Lab, Controller, starters and existing sprite fixes.
