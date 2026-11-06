MiningVille_Castle_GuestRoom1_MapScripts::
    map_script MAP_SCRIPT_ON_TRANSITION, MiningVille_Castle_ResetTemp
    .byte 0

MiningVille_Castle_Room1_Exit::
    lockall
    warp MAP_MINING_VILLE_CASTLE_HALL, 8, 8
    waitstate
    end
