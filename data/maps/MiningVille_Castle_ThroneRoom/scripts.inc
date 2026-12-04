MiningVille_Castle_ThroneRoom_MapScripts::
    map_script MAP_SCRIPT_ON_TRANSITION, MiningVille_Castle_ResetTemp
    .byte 0

MiningVille_Castle_ThroneExit::
    lockall
    warp MAP_MINING_VILLE_CASTLE_HALL, 8, 14
    waitstate
    end

MiningVille_Castle_Prower::
    msgbox MiningVille_Castle_ProwerText, MSGBOX_NPC
    end

MiningVille_Castle_ProwerText:
    .string "King Prower IV: Hello, esteemed\n"
    .string "guest! You may\p"
    .string "travel and document anywhere\n"
    .string "in the castle!\p"
    .string "Just.. not the basement :)$"
