MiningVille_Castle_Hall_MapScripts::
    map_script MAP_SCRIPT_ON_TRANSITION, MiningVille_Castle_ResetTemp
    .byte 0

MiningVille_Castle_ResetTemp::
    setvar VAR_TEMP_0, 0
    end

MiningVille_Castle_ToRoom1::
    lockall
    warp MAP_MINING_VILLE_CASTLE_GUEST_ROOM1, 8, 7
    waitstate
    end

MiningVille_Castle_ToRoom2::
    lockall
    warp MAP_MINING_VILLE_CASTLE_GUEST_ROOM2, 8, 7
    waitstate
    end

MiningVille_Castle_ToRoom3::
    lockall
    warp MAP_MINING_VILLE_CASTLE_GUEST_ROOM3, 8, 7
    waitstate
    end

MiningVille_Castle_ToRoom4::
    lockall
    warp MAP_MINING_VILLE_CASTLE_GUEST_ROOM4, 8, 7
    waitstate
    end

MiningVille_Castle_ToThrone::
    lockall
    warp MAP_MINING_VILLE_CASTLE_THRONE_ROOM, 6, 11
    waitstate
    end

MiningVille_Castle_ToKingsBedroom::
    lockall
    warp MAP_MINING_VILLE_CASTLE_KINGS_BEDROOM, 3, 6
    waitstate
    end

MiningVille_Castle_ToCafeteria::
    lockall
    warp MAP_MINING_VILLE_CASTLE_CAFETERIA, 5, 7
    waitstate
    end

@ The old preview exit remains available for pre-boat/debug visits. Once the
@ approved dock journey sets FLAG_MININGVILLE_ARRIVED_BY_BOAT, do not let
@ the player bypass the rescue by walking out of the castle. The later
@ boat/hero sequence must set FLAG_MININGVILLE_PEOPLE_FREED only after
@ the people have genuinely been freed.
MiningVille_Castle_ExitToFactory::
    lockall
    goto_if_unset FLAG_MININGVILLE_ARRIVED_BY_BOAT, MiningVille_Castle_ExitToFactory_DoWarp
    goto_if_set FLAG_MININGVILLE_PEOPLE_FREED, MiningVille_Castle_ExitToFactory_DoWarp
    msgbox MiningVille_Castle_RescueRequiredText, MSGBOX_DEFAULT
    releaseall
    end

MiningVille_Castle_ExitToFactory_DoWarp::
    warp MAP_ETTY_FACTORY, 7, 7
    waitstate
    end

MiningVille_Castle_RescueRequiredText:
    .string "I can't leave MiningVille while\\n"
    .string "its people are still trapped!$"

MiningVille_Castle_BasementLocked::
    msgbox MiningVille_Castle_BasementLockedText, MSGBOX_SIGN
    closemessage
    end

MiningVille_Castle_BasementLockedText:
    .string "BASEMENT - OFF LIMITS.$"

