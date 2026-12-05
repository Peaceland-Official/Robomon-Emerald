Kritty_Hall_MapScripts::
    map_script MAP_SCRIPT_ON_FRAME_TABLE, Kritty_Hall_OnFrame
    .byte 0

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
Kritty_Hall_ShadowWhining:
    lockall
    call Kritty_BufferPronouns
    msgbox Kritty_Hall_JulietCries, MSGBOX_DEFAULT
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
    .string "What do you mean a ghost? YOU\nNINCOMPOOPS! OUR PRISONER\p"
    .string "ESCAPED!!!!$"

Kritty_Hall_GuardsSaw:
    .string "WE SAW IT! WE REALLY DID!$"

Kritty_Hall_Fooled:
    .string "THERES NOT EVEN ENOUGH SPACE\nFOR THE REALM TO OPEN! YOU\p"
    .string "GUYS GOT FOOLED! UGH! FIND\nTHIS PRISONE-$"

Kritty_Hall_ShadowFindsText:
    .string "WELL, WELL, WELL. IF IT ISN’T\n{PLAYER}. SNOOPING AROUND MY\p"
    .string "CASTLE HUH?!$"

Kritty_Hall_JulietChallenge:
    .string "DADDY! I CAN’T BELIEVE YOU\nMADE ME GET UP! I’VE ONLY HAD\p"
    .string "73 BOXES OF DONUTS TODAY! IS\nTHIS BEING THE CAUSE! THAT’S\p"
    .string "IT! YOU WILL FACE ME IN\nBATTLE, PEASANT!!!$"

Kritty_Hall_JulietLoss:
    .string "…$"

Kritty_Hall_JulietCries:
    .string "(Cries) DADDY! {STR_VAR_3}\nBEAT ALL MY ROBOMON!\p"
    .string "WAAAAAAAAAAAAAAA!!!!!!$"

Kritty_Hall_ShadowChallenge:
    .string "HOW DARE YOU!$"

Kritty_Hall_ShadowLoss:
    .string "…$"

Kritty_Hall_ShadowRusted:
    .string "NO! THE RUSTY REALM?!!!\nPLEASE NOOOOOOO!$"

Kritty_Hall_GotMaid:
    .string "Princess Juliet is now the\nmaid for Kritty!$"

Kritty_Hall_Retry:
    .string "Try the battle again?$"
