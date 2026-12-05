MiningVille_Dungeon_MapScripts::
    map_script MAP_SCRIPT_ON_TRANSITION, MiningVille_Dungeon_OnTransition
    .byte 0

MiningVille_Dungeon_OnTransition:
    setvar VAR_TEMP_0, 0
    setvar VAR_OBJ_GFX_ID_0, OBJ_EVENT_GFX_PROWER_ANGRY
    goto_if_unset FLAG_MININGVILLE_PEOPLE_FREED, MiningVille_Dungeon_End
    setvar VAR_OBJ_GFX_ID_0, OBJ_EVENT_GFX_PROWER_WALKING
MiningVille_Dungeon_End:
    end

MiningVille_Dungeon_Discovered::
    setvar VAR_TEMP_0, 1
    goto_if_set FLAG_MININGVILLE_PEOPLE_FREED, MiningVille_Dungeon_End
    goto_if_set FLAG_MININGVILLE_GUARDS_HANDLED, MiningVille_Dungeon_End
    setvar VAR_LAST_TALKED, LOCALID_DUNGEON_PROWER
    goto MiningVille_Dungeon_Confrontation

MiningVille_Dungeon_Prower::
    goto_if_set FLAG_MININGVILLE_PEOPLE_FREED, MiningVille_Dungeon_CatchPrower
    goto_if_set FLAG_MININGVILLE_GUARDS_HANDLED, MiningVille_Dungeon_RetryConfrontation

MiningVille_Dungeon_Confrontation:
    lockall
    faceplayer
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
    removeobject LOCALID_DUNGEON_GUARD_WEST
    removeobject LOCALID_DUNGEON_GUARD_EAST
    goto MiningVille_Dungeon_BeastBattle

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
    removeobject LOCALID_DUNGEON_PROWER
MiningVille_Dungeon_EndCatch:
    release
    end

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
