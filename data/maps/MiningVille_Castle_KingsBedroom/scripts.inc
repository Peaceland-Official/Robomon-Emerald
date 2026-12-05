MiningVille_Castle_KingsBedroom_MapScripts::
    map_script MAP_SCRIPT_ON_TRANSITION, MiningVille_Castle_ResetTemp
    .byte 0

MiningVille_Castle_KingsBedroomExit::
    lockall
    warp MAP_MINING_VILLE_CASTLE_THRONE_ROOM, 11, 8
    waitstate
    end
