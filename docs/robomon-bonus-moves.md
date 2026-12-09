# ROBOMON bonus move choices

Choose a ROBOMON in your party and open **Moves**. This menu still includes
the existing level-up moves and moves from earlier evolutions. It now also
includes utility moves and a bonus pool for each of your ROBOMON's types.
Bonus moves unlock at set levels and can be equipped from the menu without
an item or an NPC. The game does not automatically teach or equip them, so
it does not change wild movesets or scripted trainers' moves.

For a new ROBOMON, register the species in IsRobomonSpecies, give it its
proper types, and keep a species-specific level-up learnset for its
signature moves. Party > Moves automatically adds the matching bonus
choices. If you add a type, give it a pool in
src/data/pokemon/robomon_bonus_moves.h. Run
python3 tools/check_robomon_bonus_moves.py to validate the pools.
