ForceNatureStadium_MapScripts::
    map_script MAP_SCRIPT_ON_LOAD, ForceNature_RestoreCaptured
    .byte 0

ForceNature_RestoreCaptured:
    call_if_set FLAG_FORCE_STADIUM_CAUGHT_NATURE, ForceNature_DrawCaptured
    end

@ Captured tiles installed by tools/build_force_capture_portals.py.
ForceNature_DrawCaptured:
    setmetatile 7, 0, 542, TRUE
    setmetatile 8, 0, 542, TRUE
    setmetatile 9, 0, 543, TRUE
    setmetatile 7, 1, 544, FALSE
    setmetatile 8, 1, 545, FALSE
    setmetatile 9, 1, 546, FALSE
    setmetatile 7, 2, 547, FALSE
    setmetatile 8, 2, 548, FALSE
    setmetatile 9, 2, 549, FALSE
    setmetatile 7, 3, 550, FALSE
    setmetatile 8, 3, 551, TRUE
    setmetatile 9, 3, 552, FALSE
    return

ForceNature_Encounter::
    lockall
    goto_if_set FLAG_FORCE_STADIUM_CAUGHT_NATURE, ForceNature_AfterCatch
    msgbox ForceNature_Speech, MSGBOX_DEFAULT
    msgbox ForceStadium_Challenge, MSGBOX_YESNO
    goto_if_ne VAR_RESULT, YES, ForceStadium_Release
    closemessage
    setwildbattle SPECIES_FORCE_NATURE, 100, ITEM_NONE
    dowildbattle
    specialvar VAR_RESULT, GetBattleOutcome
    goto_if_eq VAR_RESULT, B_OUTCOME_CAUGHT, ForceNature_Caught
    goto_if_eq VAR_RESULT, B_OUTCOME_LOST, ForceStadium_PlayerLost
    goto_if_eq VAR_RESULT, B_OUTCOME_DREW, ForceStadium_PlayerLost
    goto_if_eq VAR_RESULT, B_OUTCOME_WON, ForceStadium_ForceFainted
    goto ForceStadium_Release

ForceNature_Caught:
    setflag FLAG_FORCE_STADIUM_CAUGHT_NATURE
    call ForceNature_DrawCaptured
    special DrawWholeMapView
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
