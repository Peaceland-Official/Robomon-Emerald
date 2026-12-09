ForceDeathStadium_MapScripts::
    map_script MAP_SCRIPT_ON_LOAD, ForceDeath_RestoreCaptured
    .byte 0

ForceDeath_RestoreCaptured:
    call_if_set FLAG_FORCE_STADIUM_CAUGHT_DEATH, ForceDeath_DrawCaptured
    end

@ Captured tiles installed by tools/build_force_capture_portals.py.
ForceDeath_DrawCaptured:
    setmetatile 8, 0, 542, TRUE
    setmetatile 7, 1, 543, FALSE
    setmetatile 8, 1, 544, FALSE
    setmetatile 9, 1, 543, FALSE
    setmetatile 6, 2, 544, FALSE
    setmetatile 7, 2, 545, FALSE
    setmetatile 8, 2, 543, FALSE
    setmetatile 9, 2, 546, FALSE
    setmetatile 10, 2, 544, FALSE
    setmetatile 7, 3, 547, FALSE
    setmetatile 8, 3, 548, FALSE
    setmetatile 9, 3, 549, FALSE
    return

ForceDeath_Encounter::
    lockall
    goto_if_set FLAG_FORCE_STADIUM_CAUGHT_DEATH, ForceStadium_Release
    msgbox ForceDeath_Speech, MSGBOX_DEFAULT
    msgbox ForceStadium_Challenge, MSGBOX_YESNO
    goto_if_ne VAR_RESULT, YES, ForceStadium_Release
    closemessage
    setwildbattle SPECIES_FORCE_DEATH, 100, ITEM_NONE
    dowildbattle
    specialvar VAR_RESULT, GetBattleOutcome
    goto_if_eq VAR_RESULT, B_OUTCOME_CAUGHT, ForceDeath_Caught
    goto_if_eq VAR_RESULT, B_OUTCOME_LOST, ForceStadium_PlayerLost
    goto_if_eq VAR_RESULT, B_OUTCOME_DREW, ForceStadium_PlayerLost
    goto_if_eq VAR_RESULT, B_OUTCOME_WON, ForceStadium_ForceFainted
    goto ForceStadium_Release

ForceDeath_Caught:
    setflag FLAG_FORCE_STADIUM_CAUGHT_DEATH
    goto ForceFinale_Offer

ForceDeath_Speech:
    .string "Welcome, {PLAYER}. I've watched\n"
    .string "you conquer the realms,\l"
    .string "stop teams bent on taking over\l"
    .string "the world, and capture nine\l"
    .string "of the ten Forces.\p"
    .string "It's time for your most dangerous\l"
    .string "challenge. Face me and catch me!$"
