MiningVille_Dungeon_MapScripts::
    map_script MAP_SCRIPT_ON_TRANSITION, MiningVille_Dungeon_OnTransition
    .byte 0

MiningVille_Dungeon_OnTransition:
    setflag FLAG_HIDE_MININGVILLE_DUNGEON_GUARDS
    setflag FLAG_HIDE_MININGVILLE_DUNGEON_PROWER
    setvar VAR_OBJ_GFX_ID_0, OBJ_EVENT_GFX_PROWER_ANGRY
    goto_if_set FLAG_MININGVILLE_PEOPLE_FREED, MiningVille_Dungeon_AfterLiberation
    goto_if_unset FLAG_MININGVILLE_GUARDS_HANDLED, MiningVille_Dungeon_End
    clearflag FLAG_HIDE_MININGVILLE_DUNGEON_PROWER
    end

MiningVille_Dungeon_AfterLiberation:
    setvar VAR_OBJ_GFX_ID_0, OBJ_EVENT_GFX_PROWER_WALKING
    goto_if_set FLAG_MININGVILLE_PROWER_CAUGHT, MiningVille_Dungeon_End
    clearflag FLAG_HIDE_MININGVILLE_DUNGEON_PROWER
MiningVille_Dungeon_End:
    end

MiningVille_Dungeon_PrisonerWest::
    lockall
    faceplayer
    msgbox MiningVille_Dungeon_PrisonerWestText, MSGBOX_DEFAULT
    setflag FLAG_MININGVILLE_PRISONER_WEST_SPOKEN
    goto MiningVille_Dungeon_CheckPrisoners

MiningVille_Dungeon_PrisonerEast::
    lockall
    faceplayer
    msgbox MiningVille_Dungeon_PrisonerEastText, MSGBOX_DEFAULT
    setflag FLAG_MININGVILLE_PRISONER_EAST_SPOKEN
    goto MiningVille_Dungeon_CheckPrisoners

MiningVille_Dungeon_PrisonerLowerWest::
    lockall
    faceplayer
    msgbox MiningVille_Dungeon_PrisonerLowerWestText, MSGBOX_DEFAULT
    setflag FLAG_MININGVILLE_PRISONER_LOWER_WEST_SPOKEN
    goto MiningVille_Dungeon_CheckPrisoners

MiningVille_Dungeon_PrisonerLowerEast::
    lockall
    faceplayer
    msgbox MiningVille_Dungeon_PrisonerLowerEastText, MSGBOX_DEFAULT
    setflag FLAG_MININGVILLE_PRISONER_LOWER_EAST_SPOKEN
    goto MiningVille_Dungeon_CheckPrisoners

MiningVille_Dungeon_CheckPrisoners:
    goto_if_set FLAG_MININGVILLE_GUARDS_HANDLED, MiningVille_Dungeon_ReleasePrisoner
    goto_if_unset FLAG_MININGVILLE_PRISONER_WEST_SPOKEN, MiningVille_Dungeon_ReleasePrisoner
    goto_if_unset FLAG_MININGVILLE_PRISONER_EAST_SPOKEN, MiningVille_Dungeon_ReleasePrisoner
    goto_if_unset FLAG_MININGVILLE_PRISONER_LOWER_WEST_SPOKEN, MiningVille_Dungeon_ReleasePrisoner
    goto_if_unset FLAG_MININGVILLE_PRISONER_LOWER_EAST_SPOKEN, MiningVille_Dungeon_ReleasePrisoner
    closemessage
    goto MiningVille_Dungeon_ProwerArrival

MiningVille_Dungeon_ReleasePrisoner:
    releaseall
    end

MiningVille_Dungeon_ProwerArrival:
    clearflag FLAG_HIDE_MININGVILLE_DUNGEON_PROWER
    clearflag FLAG_HIDE_MININGVILLE_DUNGEON_GUARDS
    addobject LOCALID_DUNGEON_PROWER
    addobject LOCALID_DUNGEON_GUARD_WEST
    addobject LOCALID_DUNGEON_GUARD_EAST
    setobjectxy LOCALID_DUNGEON_PROWER, 7, 11
    setobjectxy LOCALID_DUNGEON_GUARD_WEST, 6, 10
    setobjectxy LOCALID_DUNGEON_GUARD_EAST, 8, 10
    applymovement LOCALID_DUNGEON_PROWER, MiningVille_Dungeon_ProwerRuns
    applymovement LOCALID_DUNGEON_GUARD_WEST, MiningVille_Dungeon_GuardWestRuns
    applymovement LOCALID_DUNGEON_GUARD_EAST, MiningVille_Dungeon_GuardEastRuns
    waitmovement LOCALID_DUNGEON_PROWER
    waitmovement LOCALID_DUNGEON_GUARD_WEST
    waitmovement LOCALID_DUNGEON_GUARD_EAST
    setvar VAR_LAST_TALKED, LOCALID_DUNGEON_PROWER
    msgbox MiningVille_Dungeon_ProwerConfronts, MSGBOX_DEFAULT
    msgbox MiningVille_Dungeon_ServantsHelp, MSGBOX_DEFAULT
    applymovement LOCALID_DUNGEON_SERVANT_WEST, MiningVille_Dungeon_WestServantApproach
    applymovement LOCALID_DUNGEON_SERVANT_EAST, MiningVille_Dungeon_EastServantApproach
    waitmovement LOCALID_DUNGEON_SERVANT_WEST
    waitmovement LOCALID_DUNGEON_SERVANT_EAST
    applymovement LOCALID_DUNGEON_GUARD_WEST, MiningVille_Dungeon_GuardRetreat
    applymovement LOCALID_DUNGEON_GUARD_EAST, MiningVille_Dungeon_GuardRetreat
    waitmovement LOCALID_DUNGEON_GUARD_WEST
    waitmovement LOCALID_DUNGEON_GUARD_EAST
    setflag FLAG_MININGVILLE_GUARDS_HANDLED
    setflag FLAG_HIDE_MININGVILLE_DUNGEON_GUARDS
    removeobject LOCALID_DUNGEON_GUARD_WEST
    removeobject LOCALID_DUNGEON_GUARD_EAST
    goto MiningVille_Dungeon_BeastBattle

MiningVille_Dungeon_Prower::
    goto_if_set FLAG_MININGVILLE_PEOPLE_FREED, MiningVille_Dungeon_CatchPrower
    goto_if_set FLAG_MININGVILLE_GUARDS_HANDLED, MiningVille_Dungeon_RetryConfrontation
    end

MiningVille_Dungeon_RetryConfrontation:
    lockall
    faceplayer

MiningVille_Dungeon_BeastBattle:
    trainerbattle_single TRAINER_MININGVILLE_PROWER, MiningVille_Dungeon_ProwerChallenge, MiningVille_Dungeon_TrainerDefeatText, MiningVille_Dungeon_BeastResult, FALSE
    releaseall
    end

MiningVille_Dungeon_BeastResult::
    specialvar VAR_RESULT, GetBattleOutcome
    goto_if_eq VAR_RESULT, B_OUTCOME_WON, MiningVille_Dungeon_Liberate
    msgbox MiningVille_Dungeon_ServantsIntervene, MSGBOX_DEFAULT
    special HealPlayerParty
    msgbox MiningVille_Dungeon_PartyRestored, MSGBOX_DEFAULT
    msgbox MiningVille_Dungeon_RetryPrompt, MSGBOX_YESNO
    goto_if_eq VAR_RESULT, YES, MiningVille_Dungeon_BeastBattle
    releaseall
    end

MiningVille_Dungeon_Liberate:
    msgbox MiningVille_Dungeon_ProwerDefeated, MSGBOX_DEFAULT
    closemessage
    fadescreen FADE_TO_BLACK
    setflag FLAG_MININGVILLE_PEOPLE_FREED
    removeobject LOCALID_DUNGEON_SERVANT_WEST
    removeobject LOCALID_DUNGEON_SERVANT_EAST
    removeobject LOCALID_DUNGEON_SERVANT_LOWER_WEST
    removeobject LOCALID_DUNGEON_SERVANT_LOWER_EAST
    removeobject LOCALID_DUNGEON_PROWER
    clearflag FLAG_HIDE_MININGVILLE_DUNGEON_PROWER
    setvar VAR_OBJ_GFX_ID_0, OBJ_EVENT_GFX_PROWER_WALKING
    addobject LOCALID_DUNGEON_PROWER
    fadescreen FADE_FROM_BLACK
    releaseall
    end

MiningVille_Dungeon_CatchPrower:
    lock
    faceplayer
    setwildbattle SPECIES_PROWER, 30
    dowildbattle
    specialvar VAR_RESULT, GetBattleOutcome
    goto_if_ne VAR_RESULT, B_OUTCOME_CAUGHT, MiningVille_Dungeon_EndCatch
    setflag FLAG_MININGVILLE_PROWER_CAUGHT
    setflag FLAG_HIDE_MININGVILLE_DUNGEON_PROWER
    removeobject LOCALID_DUNGEON_PROWER
MiningVille_Dungeon_EndCatch:
    release
    end

MiningVille_Dungeon_ProwerRuns:
    walk_faster_up
    walk_faster_up
    walk_faster_up
    walk_faster_up
    walk_faster_up
    walk_faster_up
    walk_faster_up
    face_down
    step_end

MiningVille_Dungeon_GuardWestRuns:
    walk_faster_up
    walk_faster_up
    walk_faster_up
    walk_faster_up
    walk_faster_up
    walk_faster_up
    walk_faster_left
    face_down
    step_end

MiningVille_Dungeon_GuardEastRuns:
    walk_faster_up
    walk_faster_up
    walk_faster_up
    walk_faster_up
    walk_faster_up
    walk_faster_up
    walk_faster_right
    face_down
    step_end

MiningVille_Dungeon_WestServantApproach:
    walk_right
    face_up
    step_end

MiningVille_Dungeon_EastServantApproach:
    walk_left
    face_up
    step_end

MiningVille_Dungeon_GuardRetreat:
    walk_up
    step_end

MiningVille_Dungeon_PrisonerWestText:
    .string "A guest? Prower makes us mine\n"
    .string "down here every day.$"

MiningVille_Dungeon_PrisonerEastText:
    .string "We tried asking to leave.\n"
    .string "The guards sent us back to work.$"

MiningVille_Dungeon_PrisonerLowerWestText:
    .string "Please talk to the others.\n"
    .string "We have to get out together.$"

MiningVille_Dungeon_PrisonerLowerEastText:
    .string "If Prower comes down here,\n"
    .string "we’ll help you face him.$"

MiningVille_Dungeon_ProwerConfronts:
    .string "WHAT ARE YOU DOING?!\p"
    .string "YOU DISOBEDIENT GUEST?!\p"
    .string "FACE ME IN BATTLE. NOW!$"

MiningVille_Dungeon_ServantsHelp:
    .string "{PLAYER}! We’ll handle the guards!\n"
    .string "You beat Prower!$"

MiningVille_Dungeon_ProwerChallenge:
    .string "YOU! COME HERE YOU LITTLE-$"

MiningVille_Dungeon_TrainerDefeatText:
    .string "$"

MiningVille_Dungeon_ServantsIntervene:
    .string "We’re not letting you die!\n"
    .string "You’ve done so much for us$"

MiningVille_Dungeon_PartyRestored:
    .string "The servants poured Normal Oil\n"
    .string "and threw De-Rusters on your\l"
    .string "ROBOMON!$"

MiningVille_Dungeon_RetryPrompt:
    .string "Continue the battle?$"

MiningVille_Dungeon_ProwerDefeated:
    .string "No! Not the Rusty Realm!$"
