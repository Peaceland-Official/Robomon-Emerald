MiningVille_Castle_GuestRoom3_MapScripts::
    map_script MAP_SCRIPT_ON_TRANSITION, MiningVille_Castle_ResetTemp
    .byte 0

MiningVille_Castle_Room3_Exit::
    lockall
    warp MAP_MINING_VILLE_CASTLE_HALL, 24, 8
    waitstate
    end
