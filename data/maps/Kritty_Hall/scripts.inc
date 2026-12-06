Kritty_Hall_MapScripts::
    map_script MAP_SCRIPT_ON_TRANSITION, Kritty_Hall_UpdateCast
    map_script MAP_SCRIPT_ON_FRAME_TABLE, Kritty_Hall_OnFrame
    .byte 0

Kritty_Hall_UpdateCast:
    clearflag FLAG_HIDE_KRITTY_HALL_JULIET
    setflag FLAG_HIDE_KRITTY_ELDER
    goto_if_set FLAG_KRITTY_LIBERATED, Kritty_Hall_ShowServant
    goto_if_unset FLAG_KRITTY_JULIET_BEATEN, Kritty_End
    setflag FLAG_HIDE_KRITTY_HALL_JULIET
    end

Kritty_Hall_ShowServant:
    clearflag FLAG_HIDE_KRITTY_ELDER
    end

Kritty_Hall_OnFrame:
    map_script_2 VAR_TEMP_1, 0, Kritty_Hall_CheckEscape
    .2byte 0

Kritty_Hall_CheckEscape:
    setvar VAR_TEMP_1, 1
    goto_if_unset FLAG_KRITTY_ESCAPED, Kritty_End
    goto_if_set FLAG_KRITTY_LIBERATED, Kritty_End
    goto_if_set FLAG_KRITTY_JULIET_BEATEN, Kritty_Hall_ShadowWhining
    lockall
    applymovement LOCALID_KRITTY_HALL_SHADOW, Kritty_Hall_ShadowFindsPlayer
    waitmovement LOCALID_KRITTY_HALL_SHADOW
    msgbox Kritty_Hall_ShadowFindsText, MSGBOX_DEFAULT
    goto Kritty_Hall_JulietApproaches

Kritty_Hall_Juliet::
    lockall
    goto_if_set FLAG_KRITTY_LIBERATED, Kritty_Hall_Maid
    goto_if_set FLAG_KRITTY_JULIET_BEATEN, Kritty_Hall_ShadowWhining
Kritty_Hall_JulietApproaches:
    setobjectxy LOCALID_KRITTY_HALL_JULIET, 7, 9
    applymovement LOCALID_KRITTY_HALL_JULIET, Kritty_Hall_JulietMoves
    waitmovement LOCALID_KRITTY_HALL_JULIET
    setvar VAR_LAST_TALKED, LOCALID_KRITTY_HALL_JULIET
    trainerbattle_single TRAINER_KRITTY_JULIET, Kritty_Hall_JulietChallenge, Kritty_Hall_JulietLoss, Kritty_Hall_JulietResult, FALSE
    goto Kritty_Release

Kritty_Hall_JulietResult::
    specialvar VAR_RESULT, GetBattleOutcome
    goto_if_eq VAR_RESULT, B_OUTCOME_WON, Kritty_Hall_CompleteJuliet
    special HealPlayerParty
    msgbox Kritty_Hall_Retry, MSGBOX_YESNO
    goto_if_eq VAR_RESULT, YES, Kritty_Hall_JulietApproaches
    goto Kritty_Release
Kritty_Hall_CompleteJuliet:
    setflag FLAG_KRITTY_JULIET_BEATEN
    call Kritty_BufferPronouns
    msgbox Kritty_Hall_JulietCries, MSGBOX_DEFAULT
    closemessage
    applymovement LOCALID_KRITTY_HALL_JULIET, Kritty_Hall_JulietLeaves
    waitmovement LOCALID_KRITTY_HALL_JULIET
    removeobject LOCALID_KRITTY_HALL_JULIET
    setflag FLAG_HIDE_KRITTY_HALL_JULIET
Kritty_Hall_ShadowWhining:
    lockall
    setvar VAR_LAST_TALKED, LOCALID_KRITTY_HALL_SHADOW
    trainerbattle_single TRAINER_KRITTY_SHADOW, Kritty_Hall_ShadowChallenge, Kritty_Hall_ShadowLoss, Kritty_Hall_ShadowResult, FALSE
    goto Kritty_Release

Kritty_Hall_ShadowResult::
    specialvar VAR_RESULT, GetBattleOutcome
    goto_if_eq VAR_RESULT, B_OUTCOME_WON, Kritty_Hall_Liberate
    special HealPlayerParty
    msgbox Kritty_Hall_Retry, MSGBOX_YESNO
    goto_if_eq VAR_RESULT, YES, Kritty_Hall_ShadowWhining
    goto Kritty_Release
Kritty_Hall_Liberate:
    msgbox Kritty_Hall_ShadowRusted, MSGBOX_DEFAULT
    closemessage
    fadescreen FADE_TO_BLACK
    setflag FLAG_KRITTY_LIBERATED
    removeobject LOCALID_KRITTY_HALL_SHADOW
    removeobject LOCALID_KRITTY_HALL_GUARD_LEFT
    removeobject LOCALID_KRITTY_HALL_GUARD_RIGHT
    clearflag FLAG_HIDE_KRITTY_HALL_JULIET
    addobject LOCALID_KRITTY_HALL_JULIET
    clearflag FLAG_HIDE_KRITTY_ELDER
    addobject LOCALID_KRITTY_ELDER
    fadescreen FADE_FROM_BLACK
    msgbox Kritty_Hall_GotMaid, MSGBOX_DEFAULT
    goto Kritty_Release
Kritty_Hall_Maid:
    msgbox Kritty_Hall_GotMaid, MSGBOX_DEFAULT
    goto Kritty_Release

Kritty_Hall_ShadowFindsPlayer:
    jump_in_place_left
    walk_left
    face_up
    step_end
Kritty_Hall_JulietMoves:
    walk_fast_left
    walk_fast_left
    face_left
    step_end

Kritty_Hall_ShadowCell:
    .string "King Shadow VI: What do you mean\n"
    .string "a ghost? YOU NINCOMPOOPS! OUR\p"
    .string "PRISONER ESCAPED!!!!$"

Kritty_Hall_GuardsSaw:
    .string "Guards: WE SAW IT! WE REALLY\n"
    .string "DID!$"

Kritty_Hall_Fooled:
    .string "King Shadow VI: THERES NOT EVEN\n"
    .string "ENOUGH SPACE FOR THE REALM TO\p"
    .string "OPEN! YOU GUYS GOT FOOLED! UGH!\n"
    .string "FIND THIS PRISONE-$"

Kritty_Hall_ShadowFindsText:
    .string "King Shadow VI: WELL, WELL,\n"
    .string "WELL. IF IT ISN’T {PLAYER}.\p"
    .string "SNOOPING AROUND MY CASTLE HUH?!$"

Kritty_Hall_JulietChallenge:
    .string "Juliet: DADDY! I CAN’T BELIEVE\n"
    .string "YOU MADE ME GET UP! I’VE ONLY\p"
    .string "HAD 73 BOXES OF DONUTS TODAY! IS\n"
    .string "THIS BEING THE CAUSE! THAT’S IT!\p"
    .string "YOU WILL FACE ME IN BATTLE,\n"
    .string "PEASANT!!!$"

Kritty_Hall_JulietLoss:
    .string "…$"

Kritty_Hall_JulietCries:
    .string "Juliet: (Cries) DADDY!\n"
    .string "{STR_VAR_3} BEAT ALL MY ROBOMON!\p"
    .string "WAAAAAAAAAAAAAAA!!!!!!$"

Kritty_Hall_ShadowChallenge:
    .string "King Shadow VI: HOW DARE YOU!$"

Kritty_Hall_ShadowLoss:
    .string "…$"

Kritty_Hall_ShadowRusted:
    .string "King Shadow VI: NO! THE RUSTY\n"
    .string "REALM?!!! PLEASE NOOOOOOO!$"

Kritty_Hall_GotMaid:
    .string "Princess Juliet is now the\nmaid for Kritty!$"

Kritty_Hall_Retry:
    .string "Try the battle again?$"

Kritty_ExitCastle::
    lockall
    warp MAP_KRITTY_DOCKS, 10, 3
    waitstate
    end

Kritty_EnterDungeon::
    lockall
    warp MAP_KRITTY_DUNGEON, 7, 10
    waitstate
    end

Kritty_EnterBedroom::
    lockall
    warp MAP_KRITTY_JULIET_ROOM, 7, 9
    waitstate
    end

Kritty_EnterTraining::
    lockall
    warp MAP_KRITTY_TRAINING_STATION, 6, 7
    waitstate
    end

Kritty_Hall_JulietLeaves:
    walk_fast_right
    walk_fast_right
    walk_fast_up
    step_end

Kritty_ElderlyServant::
    msgbox Kritty_ElderlyServantText, MSGBOX_NPC
    end

Kritty_ElderlyServantText:
    .string "Elderly Servant: King Shadow VI\n"
    .string "was a kind king once.\p"
    .string "After losing his wife, he became\n"
    .string "fiercely protective of Juliet.\p"
    .string "His fear grew until he could no\n"
    .string "longer think clearly.\p"
    .string "What happened to his wife\n"
    .string "remains a mystery.$"
