ForceLightStadium_MapScripts::
    map_script MAP_SCRIPT_ON_LOAD, ForceLight_RestoreCaptured
    .byte 0

ForceLight_RestoreCaptured:
    call_if_set FLAG_FORCE_STADIUM_CAUGHT_LIGHT, ForceLight_DrawCaptured
    end

@ Captured tiles installed by tools/build_force_capture_portals.py.
ForceLight_DrawCaptured:
    setmetatile 7, 1, 536, FALSE
    setmetatile 8, 1, 537, FALSE
    setmetatile 9, 1, 538, FALSE
    setmetatile 7, 2, 539, FALSE
    setmetatile 8, 2, 540, FALSE
    setmetatile 9, 2, 541, FALSE
    setmetatile 10, 2, 542, FALSE
    setmetatile 6, 3, 542, FALSE
    setmetatile 7, 3, 543, FALSE
    setmetatile 8, 3, 544, TRUE
    setmetatile 9, 3, 545, FALSE
    return

ForceLight_Encounter::
    lockall
    goto_if_set FLAG_FORCE_STADIUM_CAUGHT_LIGHT, ForceLight_AfterCatch
    msgbox ForceLight_Speech, MSGBOX_DEFAULT
    msgbox ForceStadium_Challenge, MSGBOX_YESNO
    goto_if_ne VAR_RESULT, YES, ForceStadium_Release
    closemessage
    setwildbattle SPECIES_FORCE_LIGHT, 100, ITEM_NONE
    dowildbattle
    specialvar VAR_RESULT, GetBattleOutcome
    goto_if_eq VAR_RESULT, B_OUTCOME_CAUGHT, ForceLight_Caught
    goto_if_eq VAR_RESULT, B_OUTCOME_LOST, ForceStadium_PlayerLost
    goto_if_eq VAR_RESULT, B_OUTCOME_DREW, ForceStadium_PlayerLost
    goto_if_eq VAR_RESULT, B_OUTCOME_WON, ForceStadium_ForceFainted
    goto ForceStadium_Release

ForceLight_Caught:
    setflag FLAG_FORCE_STADIUM_CAUGHT_LIGHT
    call ForceLight_DrawCaptured
    special DrawWholeMapView
    call ForceStadium_ClaimPrizes
    msgbox ForceStadium_PathOpenText, MSGBOX_DEFAULT
    goto ForceStadium_Release

ForceLight_AfterCatch:
    call ForceStadium_ClaimPrizes
    msgbox ForceStadium_GoNextText, MSGBOX_YESNO
    goto_if_ne VAR_RESULT, YES, ForceStadium_Release
    warp MAP_FORCE_DARKNESS_STADIUM, 8, 11
    waitstate
    end

ForceLight_Speech:
    .string "So it's his doing that brought\n"
    .string "you here. Well, I'll welcome you…\l"
    .string "with a battle!$"
