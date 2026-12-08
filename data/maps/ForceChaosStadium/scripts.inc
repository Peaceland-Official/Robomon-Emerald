ForceChaosStadium_MapScripts::
    .byte 0

ForceChaos_Encounter::
    lockall
    goto_if_set FLAG_FORCE_STADIUM_CAUGHT_CHAOS, ForceChaos_AfterCatch
    msgbox ForceChaos_Speech, MSGBOX_DEFAULT
    msgbox ForceStadium_Challenge, MSGBOX_YESNO
    goto_if_ne VAR_RESULT, YES, ForceStadium_Release
    closemessage
    setwildbattle SPECIES_FORCE_CHAOS, 95, ITEM_NONE
    dowildbattle
    specialvar VAR_RESULT, GetBattleOutcome
    goto_if_eq VAR_RESULT, B_OUTCOME_CAUGHT, ForceChaos_Caught
    goto_if_eq VAR_RESULT, B_OUTCOME_LOST, ForceStadium_PlayerLost
    goto_if_eq VAR_RESULT, B_OUTCOME_DREW, ForceStadium_PlayerLost
    goto_if_eq VAR_RESULT, B_OUTCOME_WON, ForceStadium_ForceFainted
    goto ForceStadium_Release

ForceChaos_Caught:
    setflag FLAG_FORCE_STADIUM_CAUGHT_CHAOS
    msgbox ForceStadium_PathOpenText, MSGBOX_DEFAULT
    goto ForceStadium_Release

ForceChaos_AfterCatch:
    msgbox ForceStadium_GoNextText, MSGBOX_YESNO
    goto_if_ne VAR_RESULT, YES, ForceStadium_Release
    warp MAP_FORCE_PEACE_STADIUM, 8, 11
    waitstate
    end

ForceChaos_Speech:
    .string "I embody your nightmares.\n"
    .string "Come face the legend you dare\l"
    .string "to challenge!$"
