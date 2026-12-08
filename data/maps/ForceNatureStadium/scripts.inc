ForceNatureStadium_MapScripts::
    .byte 0

ForceNature_Encounter::
    lockall
    goto_if_set FLAG_FORCE_STADIUM_CAUGHT_NATURE, ForceNature_AfterCatch
    msgbox ForceNature_Speech, MSGBOX_DEFAULT
    msgbox ForceStadium_Challenge, MSGBOX_YESNO
    goto_if_ne VAR_RESULT, YES, ForceStadium_Release
    closemessage
    setwildbattle SPECIES_FORCE_NATURE, 93, ITEM_NONE
    dowildbattle
    specialvar VAR_RESULT, GetBattleOutcome
    goto_if_eq VAR_RESULT, B_OUTCOME_CAUGHT, ForceNature_Caught
    goto_if_eq VAR_RESULT, B_OUTCOME_LOST, ForceStadium_PlayerLost
    goto_if_eq VAR_RESULT, B_OUTCOME_DREW, ForceStadium_PlayerLost
    goto_if_eq VAR_RESULT, B_OUTCOME_WON, ForceStadium_ForceFainted
    goto ForceStadium_Release

ForceNature_Caught:
    setflag FLAG_FORCE_STADIUM_CAUGHT_NATURE
    msgbox ForceStadium_PathOpenText, MSGBOX_DEFAULT
    goto ForceStadium_Release

ForceNature_AfterCatch:
    msgbox ForceStadium_GoNextText, MSGBOX_YESNO
    goto_if_ne VAR_RESULT, YES, ForceStadium_Release
    warp MAP_FORCE_TECHNOLOGY_STADIUM, 8, 11
    waitstate
    end

ForceNature_Speech:
    .string "I see beauty in life.\n"
    .string "Prove that you're worthy to be\l"
    .string "part of this cycle!$"
