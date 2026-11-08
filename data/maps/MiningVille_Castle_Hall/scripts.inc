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

MiningVille_Castle_ExitToFactory::
    lockall
    warp MAP_ETTY_FACTORY, 7, 7
    waitstate
    end

MiningVille_Castle_BasementLocked::
    msgbox MiningVille_Castle_BasementLockedText, MSGBOX_SIGN
    closemessage
    end

MiningVille_Castle_BasementLockedText:
    .string "BASEMENT - OFF LIMITS.$"

MiningVille_Castle_PreviewGuide::
    lock
    faceplayer
    msgbox MiningVille_Castle_PreviewText, MSGBOX_YESNO
    goto_if_eq VAR_RESULT, NO, MiningVille_Castle_PreviewDecline
    warp MAP_MINING_VILLE_CASTLE_HALL, 32, 26
    waitstate
    end

MiningVille_Castle_PreviewDecline::
    release
    end

MiningVille_Castle_PreviewText:
    .string "Visit MiningVille Castle preview?$"
