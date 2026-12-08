ForceDestructionStadium_MapScripts::
    .byte 0

ForceDestruction_Encounter::
    lockall
    goto_if_set FLAG_FORCE_STADIUM_CAUGHT_DESTRUCTION, ForceDestruction_AfterCatch
    msgbox ForceDestruction_Speech, MSGBOX_DEFAULT
    msgbox ForceStadium_Challenge, MSGBOX_YESNO
    goto_if_ne VAR_RESULT, YES, ForceStadium_Release
    closemessage
    setwildbattle SPECIES_FORCE_DESTRUCTION, 98, ITEM_NONE
    dowildbattle
    specialvar VAR_RESULT, GetBattleOutcome
    goto_if_eq VAR_RESULT, B_OUTCOME_CAUGHT, ForceDestruction_Caught
    goto_if_eq VAR_RESULT, B_OUTCOME_LOST, ForceStadium_PlayerLost
    goto_if_eq VAR_RESULT, B_OUTCOME_DREW, ForceStadium_PlayerLost
    goto_if_eq VAR_RESULT, B_OUTCOME_WON, ForceStadium_ForceFainted
    goto ForceStadium_Release

ForceDestruction_Caught:
    setflag FLAG_FORCE_STADIUM_CAUGHT_DESTRUCTION
    msgbox ForceStadium_PathOpenText, MSGBOX_DEFAULT
    goto ForceStadium_Release

ForceDestruction_AfterCatch:
    msgbox ForceStadium_GoNextText, MSGBOX_YESNO
    goto_if_ne VAR_RESULT, YES, ForceStadium_Release
    warp MAP_FORCE_LIFE_STADIUM, 8, 11
    waitstate
    end

ForceDestruction_Speech:
    .string "Your world will come to ruin.\n"
    .string "Your destruction is inevitable!$"
