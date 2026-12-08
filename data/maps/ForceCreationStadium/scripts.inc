ForceCreationStadium_MapScripts::
    .byte 0

ForceCreation_Encounter::
    lockall
    goto_if_set FLAG_FORCE_STADIUM_CAUGHT_CREATION, ForceCreation_AfterCatch
    msgbox ForceCreation_Speech, MSGBOX_DEFAULT
    msgbox ForceStadium_Challenge, MSGBOX_YESNO
    goto_if_ne VAR_RESULT, YES, ForceStadium_Release
    closemessage
    setwildbattle SPECIES_FORCE_CREATION, 97, ITEM_NONE
    dowildbattle
    specialvar VAR_RESULT, GetBattleOutcome
    goto_if_eq VAR_RESULT, B_OUTCOME_CAUGHT, ForceCreation_Caught
    goto_if_eq VAR_RESULT, B_OUTCOME_LOST, ForceStadium_PlayerLost
    goto_if_eq VAR_RESULT, B_OUTCOME_DREW, ForceStadium_PlayerLost
    goto_if_eq VAR_RESULT, B_OUTCOME_WON, ForceStadium_ForceFainted
    goto ForceStadium_Release

ForceCreation_Caught:
    setflag FLAG_FORCE_STADIUM_CAUGHT_CREATION
    msgbox ForceStadium_PathOpenText, MSGBOX_DEFAULT
    goto ForceStadium_Release

ForceCreation_AfterCatch:
    msgbox ForceStadium_GoNextText, MSGBOX_YESNO
    goto_if_ne VAR_RESULT, YES, ForceStadium_Release
    warp MAP_FORCE_DESTRUCTION_STADIUM, 8, 11
    waitstate
    end

ForceCreation_Speech:
    .string "Your power is strong. I suppose\n"
    .string "I claim you, but he does it\l"
    .string "better. Anyway, face me!$"
