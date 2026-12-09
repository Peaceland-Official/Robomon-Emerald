ForceCreationStadium_MapScripts::
    map_script MAP_SCRIPT_ON_LOAD, ForceCreation_RestoreCaptured
    .byte 0

ForceCreation_RestoreCaptured:
    call_if_set FLAG_FORCE_STADIUM_CAUGHT_CREATION, ForceCreation_DrawCaptured
    end

@ Captured tiles installed by tools/build_force_capture_portals.py.
ForceCreation_DrawCaptured:
    setmetatile 8, 0, 534, TRUE
    setmetatile 9, 0, 535, TRUE
    setmetatile 7, 1, 536, FALSE
    setmetatile 8, 1, 537, FALSE
    setmetatile 9, 1, 538, FALSE
    setmetatile 7, 2, 539, FALSE
    setmetatile 8, 2, 540, FALSE
    setmetatile 9, 2, 541, FALSE
    setmetatile 7, 3, 542, FALSE
    setmetatile 8, 3, 543, TRUE
    setmetatile 9, 3, 544, FALSE
    return

ForceCreation_Encounter::
    lockall
    goto_if_set FLAG_FORCE_STADIUM_CAUGHT_CREATION, ForceCreation_AfterCatch
    msgbox ForceCreation_Speech, MSGBOX_DEFAULT
    msgbox ForceStadium_Challenge, MSGBOX_YESNO
    goto_if_ne VAR_RESULT, YES, ForceStadium_Release
    closemessage
    setwildbattle SPECIES_FORCE_CREATION, 100, ITEM_NONE
    dowildbattle
    specialvar VAR_RESULT, GetBattleOutcome
    goto_if_eq VAR_RESULT, B_OUTCOME_CAUGHT, ForceCreation_Caught
    goto_if_eq VAR_RESULT, B_OUTCOME_LOST, ForceStadium_PlayerLost
    goto_if_eq VAR_RESULT, B_OUTCOME_DREW, ForceStadium_PlayerLost
    goto_if_eq VAR_RESULT, B_OUTCOME_WON, ForceStadium_ForceFainted
    goto ForceStadium_Release

ForceCreation_Caught:
    setflag FLAG_FORCE_STADIUM_CAUGHT_CREATION
    call ForceCreation_DrawCaptured
    special DrawWholeMapView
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
