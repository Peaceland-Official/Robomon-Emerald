MiningVille_Castle_GuestRoom4_MapScripts::
    map_script MAP_SCRIPT_ON_TRANSITION, MiningVille_Castle_ResetTemp
    .byte 0

MiningVille_Castle_Room4_Exit::
    lockall
    warp MAP_MINING_VILLE_CASTLE_HALL, 32, 7
    waitstate
    end
