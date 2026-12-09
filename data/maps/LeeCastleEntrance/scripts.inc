LeeCastleEntrance_MapScripts::
    .byte 0

LeeCastle_JadenMap::
    goto_if_set FLAG_LEE_DEFEATED, ForceStadium_Release
    goto_if_set FLAG_LEE_CASTLE_MAP, LeeCastle_TravelPrompt
    msgbox LeeCastle_JadenText, MSGBOX_DEFAULT
    checkitem ITEM_LEE_CASTLE_MAP, 1
    goto_if_eq VAR_RESULT, TRUE, LeeCastle_AlreadyHasMap
    additem ITEM_LEE_CASTLE_MAP, 1
    goto_if_eq VAR_RESULT, FALSE, LeeCastle_MapBagFull
    playse SE_SUCCESS
    msgbox LeeCastle_MapReceived, MSGBOX_DEFAULT
LeeCastle_AlreadyHasMap:
    setflag FLAG_LEE_CASTLE_MAP
LeeCastle_TravelPrompt:
    msgbox LeeCastle_TravelText, MSGBOX_YESNO
    goto_if_ne VAR_RESULT, YES, ForceStadium_Release
    closemessage
    warp MAP_LEE_CASTLE_ENTRANCE, 14, 14
    waitstate
    end

LeeCastle_MapBagFull:
    msgbox LeeCastle_MapFullText, MSGBOX_DEFAULT
    goto ForceStadium_Release

LeeCastle_EnterThrone::
    lockall
    goto_if_unset FLAG_LEE_CASTLE_MAP, LeeCastle_ExitToEtty
    warp MAP_LEE_THRONE, 6, 10
    waitstate
    end

LeeCastle_ExitToEtty::
    lockall
    warp MAP_ETTY, 6, 10
    waitstate
    end

LeeCastle_JadenText:
    .string "Jaden: Hey! I can't believe you\n"
    .string "actually did it!\p"
    .string "You should go fight Lee now!\n"
    .string "Here's the map to his castle!$"
LeeCastle_MapReceived:
    .string "Jaden gave you the map\n"
    .string "to Lee's Castle!$"
LeeCastle_TravelText:
    .string "Go to Lee's Castle now?$"
LeeCastle_MapFullText:
    .string "Your Key Items pocket is full.\n"
    .string "Make room, then talk to Jaden.$"
