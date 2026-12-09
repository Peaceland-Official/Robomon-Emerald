LeeBlackout_MapScripts::
    map_script MAP_SCRIPT_ON_FRAME_TABLE, LeeBlackout_OnFrame
    .byte 0
LeeBlackout_OnFrame:
    map_script_2 VAR_TEMP_0, 0, LeeBlackout_Choice
    .2byte 0
LeeBlackout_Choice:
    setvar VAR_TEMP_0, 1
    lockall
    hideobjectat LOCALID_PLAYER, MAP_LEE_BLACKOUT
    msgbox LeeBlackout_Text, MSGBOX_DEFAULT
    closemessage
    multichoice 9, 6, MULTI_LEE_RETRY, TRUE
    switch VAR_RESULT
    case 0, LeeBlackout_GetUp
    special ResetLeeBattle
    special HealPlayerParty
    clearflag FLAG_LEE_RETRY
    warp MAP_LEE_CASTLE_ENTRANCE, 14, 14
    waitstate
    end
LeeBlackout_GetUp:
    special HealPlayerParty
    setflag FLAG_LEE_RETRY
    warp MAP_LEE_THRONE, 6, 7
    waitstate
    end
LeeBlackout_Text:
    .string "Lee: Really? Down so fast?$"
