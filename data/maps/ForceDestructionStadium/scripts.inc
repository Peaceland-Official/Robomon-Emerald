ForceDestructionStadium_MapScripts::
    map_script MAP_SCRIPT_ON_LOAD, ForceDestruction_RestoreCaptured
    .byte 0

ForceDestruction_RestoreCaptured:
    call_if_set FLAG_FORCE_STADIUM_CAUGHT_DESTRUCTION, ForceDestruction_DrawCaptured
    end

@ Captured tiles installed by tools/build_force_capture_portals.py.
ForceDestruction_DrawCaptured:
    setmetatile 8, 0, 541, TRUE
    setmetatile 9, 0, 542, TRUE
    setmetatile 7, 1, 543, FALSE
    setmetatile 8, 1, 544, FALSE
    setmetatile 9, 1, 545, FALSE
    setmetatile 7, 2, 546, FALSE
    setmetatile 8, 2, 547, FALSE
    setmetatile 9, 2, 548, FALSE
    setmetatile 7, 3, 549, FALSE
    setmetatile 8, 3, 550, TRUE
    setmetatile 9, 3, 551, FALSE
    return

ForceDestruction_Encounter::
    lockall
    goto_if_set FLAG_FORCE_STADIUM_CAUGHT_DESTRUCTION, ForceDestruction_AfterCatch
    msgbox ForceDestruction_Speech, MSGBOX_DEFAULT
    msgbox ForceStadium_Challenge, MSGBOX_YESNO
    goto_if_ne VAR_RESULT, YES, ForceStadium_Release
    closemessage
    setwildbattle SPECIES_FORCE_DESTRUCTION, 100, ITEM_NONE
    dowildbattle
    specialvar VAR_RESULT, GetBattleOutcome
    goto_if_eq VAR_RESULT, B_OUTCOME_CAUGHT, ForceDestruction_Caught
    goto_if_eq VAR_RESULT, B_OUTCOME_LOST, ForceStadium_PlayerLost
    goto_if_eq VAR_RESULT, B_OUTCOME_DREW, ForceStadium_PlayerLost
    goto_if_eq VAR_RESULT, B_OUTCOME_WON, ForceStadium_ForceFainted
    goto ForceStadium_Release

ForceDestruction_Caught:
    setflag FLAG_FORCE_STADIUM_CAUGHT_DESTRUCTION
    call ForceDestruction_DrawCaptured
    special DrawWholeMapView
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
