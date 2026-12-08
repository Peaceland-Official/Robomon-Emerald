ForceTechnologyStadium_MapScripts::
    .byte 0

ForceTechnology_Encounter::
    lockall
    goto_if_set FLAG_FORCE_STADIUM_CAUGHT_TECHNOLOGY, ForceTechnology_AfterCatch
    msgbox ForceTechnology_Speech, MSGBOX_DEFAULT
    msgbox ForceStadium_Challenge, MSGBOX_YESNO
    goto_if_ne VAR_RESULT, YES, ForceStadium_Release
    closemessage
    setwildbattle SPECIES_FORCE_TECHNOLOGY, 94, ITEM_NONE
    dowildbattle
    specialvar VAR_RESULT, GetBattleOutcome
    goto_if_eq VAR_RESULT, B_OUTCOME_CAUGHT, ForceTechnology_Caught
    goto_if_eq VAR_RESULT, B_OUTCOME_LOST, ForceStadium_PlayerLost
    goto_if_eq VAR_RESULT, B_OUTCOME_DREW, ForceStadium_PlayerLost
    goto_if_eq VAR_RESULT, B_OUTCOME_WON, ForceStadium_ForceFainted
    goto ForceStadium_Release

ForceTechnology_Caught:
    setflag FLAG_FORCE_STADIUM_CAUGHT_TECHNOLOGY
    msgbox ForceStadium_PathOpenText, MSGBOX_DEFAULT
    goto ForceStadium_Release

ForceTechnology_AfterCatch:
    msgbox ForceStadium_GoNextText, MSGBOX_YESNO
    goto_if_ne VAR_RESULT, YES, ForceStadium_Release
    warp MAP_FORCE_CHAOS_STADIUM, 8, 11
    waitstate
    end

ForceTechnology_Speech:
    .string "You humans rely on me so much.\n"
    .string "Your whole journey is to complete\l"
    .string "something I claim. Now fight me!$"
