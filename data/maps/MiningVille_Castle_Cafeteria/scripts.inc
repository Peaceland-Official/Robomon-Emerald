MiningVille_Castle_Cafeteria_MapScripts::
    map_script MAP_SCRIPT_ON_TRANSITION, MiningVille_Castle_ResetTemp
    .byte 0

MiningVille_Castle_CafeteriaExit::
    lockall
    warp MAP_MINING_VILLE_CASTLE_HALL, 32, 14
    waitstate
    end
