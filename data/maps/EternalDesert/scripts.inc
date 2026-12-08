    .equ ETERNAL_DESERT_SWIRL, 673
    .equ ETERNAL_DESERT_STORM, 674

EternalDesert_MapScripts::
    map_script MAP_SCRIPT_ON_LOAD, EternalDesert_OnLoad
    .byte 0

EternalDesert_OnLoad:
    goto_if_set FLAG_ETERNAL_SANDS_CAUGHT, EternalDesert_LoadDone
    goto_if_unset FLAG_ETERNAL_SANDS_APPEARED, EternalDesert_LoadDone
    setmetatile 40, 13, ETERNAL_DESERT_STORM, TRUE
EternalDesert_LoadDone:
    end


EternalDesert_ReturnToNorthGate::
    lockall
    warp MAP_ETTY_NORTH_GATE, 15, 5
    waitstate
    end

EternalDesert_Approach::
    goto_if_set FLAG_ETERNAL_SANDS_APPEARED, EternalDesert_EndApproach
    goto_if_unset FLAG_DESERT_DEX_CAUGHT_SAGE_REALM, EternalDesert_EndApproach
    goto EternalDesert_Challenge
EternalDesert_EndApproach:
    end

EternalDesert_Challenge::
    lockall
    goto_if_set FLAG_ETERNAL_SANDS_CAUGHT, EternalDesert_Calm
    goto_if_unset FLAG_DESERT_DEX_CAUGHT_SAGE_REALM, EternalDesert_Still
    goto_if_set FLAG_ETERNAL_SANDS_APPEARED, EternalDesert_ChallengePrompt
    setflag FLAG_ETERNAL_SANDS_APPEARED
    setmetatile 40, 13, ETERNAL_DESERT_STORM, TRUE
    special DrawWholeMapView
    playse SE_M_ROCK_THROW
    msgbox EternalDesert_ArrivalText, MSGBOX_DEFAULT
EternalDesert_ChallengePrompt:
    msgbox EternalDesert_ChallengeText, MSGBOX_YESNO
    goto_if_ne VAR_RESULT, YES, EternalDesert_Release
    closemessage
    setwildbattle SPECIES_SANDS_OF_TIME, 100, ITEM_NONE
    dowildbattle
    specialvar VAR_RESULT, GetBattleOutcome
    goto_if_ne VAR_RESULT, B_OUTCOME_CAUGHT, EternalDesert_Release
    setflag FLAG_ETERNAL_SANDS_CAUGHT
    setmetatile 40, 13, ETERNAL_DESERT_SWIRL, TRUE
    special DrawWholeMapView
EternalDesert_Calm:
    msgbox EternalDesert_CalmText, MSGBOX_DEFAULT
    goto EternalDesert_Release
EternalDesert_Still:
    msgbox EternalDesert_StillText, MSGBOX_DEFAULT
EternalDesert_Release:
    closemessage
    releaseall
    end

EternalDesert_ArrivalText:
    .string "The sand swirls and rises!\p"
    .string "The Sands of Time stands before\n"
    .string "you, formed from the desert.$"

EternalDesert_ChallengeText:
    .string "The Sands of Time challenges\nyou!\p"
    .string "Accept the challenge?$"

EternalDesert_CalmText:
    .string "The desert is still again.$"

EternalDesert_StillText:
    .string "The wind stirs the sand.$"
