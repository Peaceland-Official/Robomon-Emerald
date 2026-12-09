ForceChaosStadium_MapScripts::
    map_script MAP_SCRIPT_ON_LOAD, ForceChaos_RestoreCaptured
    .byte 0

ForceChaos_RestoreCaptured:
    call_if_set FLAG_FORCE_STADIUM_CAUGHT_CHAOS, ForceChaos_DrawCaptured
    end

@ Captured tiles installed by tools/build_force_capture_portals.py.
ForceChaos_DrawCaptured:
    setmetatile 8, 0, 542, TRUE
    setmetatile 9, 0, 543, TRUE
    setmetatile 7, 1, 544, FALSE
    setmetatile 8, 1, 545, FALSE
    setmetatile 9, 1, 546, FALSE
    setmetatile 6, 2, 547, FALSE
    setmetatile 7, 2, 548, FALSE
    setmetatile 8, 2, 549, FALSE
    setmetatile 9, 2, 550, FALSE
    setmetatile 10, 2, 547, FALSE
    setmetatile 6, 3, 547, FALSE
    setmetatile 7, 3, 551, FALSE
    setmetatile 8, 3, 552, TRUE
    setmetatile 9, 3, 553, FALSE
    return

ForceChaos_Encounter::
    lockall
    goto_if_set FLAG_FORCE_STADIUM_CAUGHT_CHAOS, ForceChaos_AfterCatch
    msgbox ForceChaos_Speech, MSGBOX_DEFAULT
    msgbox ForceStadium_Challenge, MSGBOX_YESNO
    goto_if_ne VAR_RESULT, YES, ForceStadium_Release
    closemessage
    setwildbattle SPECIES_FORCE_CHAOS, 100, ITEM_NONE
    dowildbattle
    specialvar VAR_RESULT, GetBattleOutcome
    goto_if_eq VAR_RESULT, B_OUTCOME_CAUGHT, ForceChaos_Caught
    goto_if_eq VAR_RESULT, B_OUTCOME_LOST, ForceStadium_PlayerLost
    goto_if_eq VAR_RESULT, B_OUTCOME_DREW, ForceStadium_PlayerLost
    goto_if_eq VAR_RESULT, B_OUTCOME_WON, ForceStadium_ForceFainted
    goto ForceStadium_Release

ForceChaos_Caught:
    setflag FLAG_FORCE_STADIUM_CAUGHT_CHAOS
    call ForceChaos_DrawCaptured
    special DrawWholeMapView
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
