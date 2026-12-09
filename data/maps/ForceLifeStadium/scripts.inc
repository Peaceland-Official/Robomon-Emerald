ForceLifeStadium_MapScripts::
    map_script MAP_SCRIPT_ON_LOAD, ForceLife_RestoreCaptured
    .byte 0

ForceLife_RestoreCaptured:
    call_if_set FLAG_FORCE_STADIUM_CAUGHT_LIFE, ForceLife_DrawCaptured
    end

@ Captured tiles installed by tools/build_force_capture_portals.py.
ForceLife_DrawCaptured:
    setmetatile 6, 1, 540, FALSE
    setmetatile 7, 1, 541, FALSE
    setmetatile 8, 1, 542, FALSE
    setmetatile 9, 1, 543, FALSE
    setmetatile 10, 1, 540, FALSE
    setmetatile 7, 2, 544, FALSE
    setmetatile 8, 2, 545, FALSE
    setmetatile 9, 2, 546, FALSE
    setmetatile 10, 2, 540, FALSE
    setmetatile 7, 3, 547, FALSE
    setmetatile 8, 3, 548, TRUE
    setmetatile 9, 3, 549, FALSE
    return

ForceLife_Encounter::
    lockall
    goto_if_set FLAG_FORCE_STADIUM_CAUGHT_LIFE, ForceLife_AfterCatch
    bufferstring STR_VAR_1, ForceLife_Boy
    checkplayergender
    call_if_eq VAR_RESULT, FEMALE, ForceLife_UseGirl
    msgbox ForceLife_Speech, MSGBOX_DEFAULT
    msgbox ForceStadium_Challenge, MSGBOX_YESNO
    goto_if_ne VAR_RESULT, YES, ForceStadium_Release
    closemessage
    setwildbattle SPECIES_FORCE_LIFE, 100, ITEM_NONE
    dowildbattle
    specialvar VAR_RESULT, GetBattleOutcome
    goto_if_eq VAR_RESULT, B_OUTCOME_CAUGHT, ForceLife_Caught
    goto_if_eq VAR_RESULT, B_OUTCOME_LOST, ForceStadium_PlayerLost
    goto_if_eq VAR_RESULT, B_OUTCOME_DREW, ForceStadium_PlayerLost
    goto_if_eq VAR_RESULT, B_OUTCOME_WON, ForceStadium_ForceFainted
    goto ForceStadium_Release

ForceLife_Caught:
    setflag FLAG_FORCE_STADIUM_CAUGHT_LIFE
    call ForceLife_DrawCaptured
    special DrawWholeMapView
    msgbox ForceStadium_PathOpenText, MSGBOX_DEFAULT
    goto ForceStadium_Release

ForceLife_AfterCatch:
    msgbox ForceStadium_GoNextText, MSGBOX_YESNO
    goto_if_ne VAR_RESULT, YES, ForceStadium_Release
    warp MAP_FORCE_DEATH_STADIUM, 8, 11
    waitstate
    end

ForceLife_UseGirl:
    bufferstring STR_VAR_1, ForceLife_Girl
    return

ForceLife_Boy:
    .string "The boy$"
ForceLife_Girl:
    .string "The girl$"

ForceLife_Speech:
    .string "{STR_VAR_1} who conquered the\n"
    .string "realms. Come, we'll see if\l"
    .string "you're worthy to face me!$"
