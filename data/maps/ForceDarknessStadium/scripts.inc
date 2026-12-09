ForceDarknessStadium_MapScripts::
    map_script MAP_SCRIPT_ON_LOAD, ForceDarkness_RestoreCaptured
    .byte 0

ForceDarkness_RestoreCaptured:
    call_if_set FLAG_FORCE_STADIUM_CAUGHT_DARKNESS, ForceDarkness_DrawCaptured
    end

@ Captured tiles installed by tools/build_force_capture_portals.py.
ForceDarkness_DrawCaptured:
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

ForceDarkness_Encounter::
    lockall
    goto_if_set FLAG_FORCE_STADIUM_CAUGHT_DARKNESS, ForceDarkness_AfterCatch
    msgbox ForceDarkness_Speech, MSGBOX_DEFAULT
    msgbox ForceStadium_Challenge, MSGBOX_YESNO
    goto_if_ne VAR_RESULT, YES, ForceStadium_Release
    closemessage
    setwildbattle SPECIES_FORCE_DARKNESS, 100, ITEM_NONE
    dowildbattle
    specialvar VAR_RESULT, GetBattleOutcome
    goto_if_eq VAR_RESULT, B_OUTCOME_CAUGHT, ForceDarkness_Caught
    goto_if_eq VAR_RESULT, B_OUTCOME_LOST, ForceStadium_PlayerLost
    goto_if_eq VAR_RESULT, B_OUTCOME_DREW, ForceStadium_PlayerLost
    goto_if_eq VAR_RESULT, B_OUTCOME_WON, ForceStadium_ForceFainted
    goto ForceStadium_Release

ForceDarkness_Caught:
    setflag FLAG_FORCE_STADIUM_CAUGHT_DARKNESS
    call ForceDarkness_DrawCaptured
    special DrawWholeMapView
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
