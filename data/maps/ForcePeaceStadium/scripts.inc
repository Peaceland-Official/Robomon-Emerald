ForcePeaceStadium_MapScripts::
    map_script MAP_SCRIPT_ON_LOAD, ForcePeace_RestoreCaptured
    .byte 0

ForcePeace_RestoreCaptured:
    call_if_set FLAG_FORCE_STADIUM_CAUGHT_PEACE, ForcePeace_DrawCaptured
    end

@ Captured tiles installed by tools/build_force_capture_portals.py.
ForcePeace_DrawCaptured:
    setmetatile 8, 0, 535, TRUE
    setmetatile 9, 0, 536, TRUE
    setmetatile 7, 1, 537, FALSE
    setmetatile 8, 1, 538, FALSE
    setmetatile 9, 1, 539, FALSE
    setmetatile 7, 2, 540, FALSE
    setmetatile 8, 2, 541, FALSE
    setmetatile 9, 2, 542, FALSE
    setmetatile 7, 3, 543, FALSE
    setmetatile 8, 3, 544, TRUE
    setmetatile 9, 3, 545, FALSE
    return

ForcePeace_Encounter::
    lockall
    goto_if_set FLAG_FORCE_STADIUM_CAUGHT_PEACE, ForcePeace_AfterCatch
    msgbox ForcePeace_Speech, MSGBOX_DEFAULT
    msgbox ForceStadium_Challenge, MSGBOX_YESNO
    goto_if_ne VAR_RESULT, YES, ForceStadium_Release
    closemessage
    setwildbattle SPECIES_FORCE_PEACE, 100, ITEM_NONE
    dowildbattle
    specialvar VAR_RESULT, GetBattleOutcome
    goto_if_eq VAR_RESULT, B_OUTCOME_CAUGHT, ForcePeace_Caught
    goto_if_eq VAR_RESULT, B_OUTCOME_LOST, ForceStadium_PlayerLost
    goto_if_eq VAR_RESULT, B_OUTCOME_DREW, ForceStadium_PlayerLost
    goto_if_eq VAR_RESULT, B_OUTCOME_WON, ForceStadium_ForceFainted
    goto ForceStadium_Release

ForcePeace_Caught:
    setflag FLAG_FORCE_STADIUM_CAUGHT_PEACE
    call ForcePeace_DrawCaptured
    special DrawWholeMapView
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
