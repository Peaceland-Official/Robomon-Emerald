ForcePeaceStadium_MapScripts::
    .byte 0

ForcePeace_Encounter::
    lockall
    goto_if_set FLAG_FORCE_STADIUM_CAUGHT_PEACE, ForcePeace_AfterCatch
    msgbox ForcePeace_Speech, MSGBOX_DEFAULT
    msgbox ForceStadium_Challenge, MSGBOX_YESNO
    goto_if_ne VAR_RESULT, YES, ForceStadium_Release
    closemessage
    setwildbattle SPECIES_FORCE_PEACE, 96, ITEM_NONE
    dowildbattle
    specialvar VAR_RESULT, GetBattleOutcome
    goto_if_eq VAR_RESULT, B_OUTCOME_CAUGHT, ForcePeace_Caught
    goto_if_eq VAR_RESULT, B_OUTCOME_LOST, ForceStadium_PlayerLost
    goto_if_eq VAR_RESULT, B_OUTCOME_DREW, ForceStadium_PlayerLost
    goto_if_eq VAR_RESULT, B_OUTCOME_WON, ForceStadium_ForceFainted
    goto ForceStadium_Release

ForcePeace_Caught:
    setflag FLAG_FORCE_STADIUM_CAUGHT_PEACE
    msgbox ForceStadium_PathOpenText, MSGBOX_DEFAULT
    goto ForceStadium_Release

ForcePeace_AfterCatch:
    msgbox ForceStadium_GoNextText, MSGBOX_YESNO
    goto_if_ne VAR_RESULT, YES, ForceStadium_Release
    warp MAP_FORCE_CREATION_STADIUM, 8, 11
    waitstate
    end

ForcePeace_Speech:
    .string "I suppose you wish to catch me.\n"
    .string "Though I dislike fighting,\l"
    .string "I will not hold back!$"
