ForceDeathStadium_MapScripts::
    .byte 0

ForceDeath_Encounter::
    lockall
    goto_if_set FLAG_FORCE_STADIUM_CAUGHT_DEATH, ForceDeath_AfterCatch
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
    msgbox ForceStadium_AllCaughtText, MSGBOX_DEFAULT
    goto ForceStadium_Release

ForceDeath_AfterCatch:
    msgbox ForceStadium_AllCaughtText, MSGBOX_DEFAULT
    goto ForceStadium_Release

ForceDeath_Speech:
    .string "Welcome, {PLAYER}. I've watched\n"
    .string "you conquer the realms,\l"
    .string "stop a team bent on taking over\l"
    .string "the world, and capture nine\l"
    .string "of the ten Forces.\p"
    .string "It's time for your most dangerous\l"
    .string "challenge. Face me and catch me!$"
