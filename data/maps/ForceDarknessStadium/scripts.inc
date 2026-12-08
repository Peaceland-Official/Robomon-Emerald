ForceDarknessStadium_MapScripts::
    .byte 0

ForceDarkness_Encounter::
    lockall
    goto_if_set FLAG_FORCE_STADIUM_CAUGHT_DARKNESS, ForceDarkness_AfterCatch
    msgbox ForceDarkness_Speech, MSGBOX_DEFAULT
    msgbox ForceStadium_Challenge, MSGBOX_YESNO
    goto_if_ne VAR_RESULT, YES, ForceStadium_Release
    closemessage
    setwildbattle SPECIES_FORCE_DARKNESS, 92, ITEM_NONE
    dowildbattle
    specialvar VAR_RESULT, GetBattleOutcome
    goto_if_eq VAR_RESULT, B_OUTCOME_CAUGHT, ForceDarkness_Caught
    goto_if_eq VAR_RESULT, B_OUTCOME_LOST, ForceStadium_PlayerLost
    goto_if_eq VAR_RESULT, B_OUTCOME_DREW, ForceStadium_PlayerLost
    goto_if_eq VAR_RESULT, B_OUTCOME_WON, ForceStadium_ForceFainted
    goto ForceStadium_Release

ForceDarkness_Caught:
    setflag FLAG_FORCE_STADIUM_CAUGHT_DARKNESS
    msgbox ForceStadium_PathOpenText, MSGBOX_DEFAULT
    goto ForceStadium_Release

ForceDarkness_AfterCatch:
    msgbox ForceStadium_GoNextText, MSGBOX_YESNO
    goto_if_ne VAR_RESULT, YES, ForceStadium_Release
    warp MAP_FORCE_NATURE_STADIUM, 8, 11
    waitstate
    end

ForceDarkness_Speech:
    .string "Hmph. I see you've caught my\n"
    .string "rival. Now face me in battle!$"
