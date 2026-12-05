MiningVille_Castle_ThroneRoom_MapScripts::
    map_script MAP_SCRIPT_ON_TRANSITION, MiningVille_Castle_ResetTemp
    .byte 0

MiningVille_Castle_ThroneExit::
    lockall
    warp MAP_MINING_VILLE_CASTLE_HALL, 12, 16
    waitstate
    end

MiningVille_Castle_Prower::
    goto_if_set FLAG_MININGVILLE_PROWER_GREETED, MiningVille_Castle_ProwerRepeat
    msgbox MiningVille_Castle_ProwerText, MSGBOX_NPC
    setflag FLAG_MININGVILLE_PROWER_GREETED
    end

MiningVille_Castle_ProwerRepeat:
    msgbox MiningVille_Castle_ProwerRepeatText, MSGBOX_NPC
    end

MiningVille_Castle_ProwerText:
    .string "King Prower IV: Hello, esteemed\n"
    .string "guest! You may\p"
    .string "travel and document anywhere\n"
    .string "in the castle!\p"
    .string "Just.. not the basement :)$"

MiningVille_Castle_ProwerRepeatText:
    .string "Enjoying your stay?$"

MiningVille_Castle_ThroneEnterBedroom::
    lockall
    warp MAP_MINING_VILLE_CASTLE_KINGS_BEDROOM, 7, 9
    waitstate
    end
