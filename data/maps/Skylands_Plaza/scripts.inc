Skylands_Plaza_MapScripts::
    map_script MAP_SCRIPT_ON_FRAME_TABLE, Skylands_Plaza_OnFrame
    .byte 0
Skylands_Plaza_OnFrame:
    map_script_2 VAR_TEMP_1, 0, Skylands_PlazaArrival
    .2byte 0
Skylands_ToPlaza::
    warp MAP_SKYLANDS_PLAZA, 10, 10
    waitstate
    end
Skylands_PlazaArrival:
    setvar VAR_TEMP_1, 1
    goto_if_set FLAG_SKYLANDS_CONFRONTED, Skylands_Quiet
    lockall
    applymovement LOCALID_SKY_BOTHANIE, Skylands_FoesApproach
    applymovement LOCALID_SKY_LEO, Skylands_FoesApproach
    waitmovement 0
    msgbox Skylands_BothanieArrival, MSGBOX_DEFAULT
    msgbox Skylands_LeoArrival, MSGBOX_DEFAULT
    msgbox Skylands_KingRefuse, MSGBOX_DEFAULT
    msgbox Skylands_BothanieTaunt, MSGBOX_DEFAULT
    msgbox Skylands_BothanieSees, MSGBOX_DEFAULT
    msgbox Skylands_LeoSees, MSGBOX_DEFAULT
    msgbox Skylands_BothanieLaugh, MSGBOX_DEFAULT
    msgbox Skylands_QueenWarning, MSGBOX_DEFAULT
    msgbox Skylands_BothanieDoubt, MSGBOX_DEFAULT
    msgbox Skylands_LeoChallenge, MSGBOX_DEFAULT
    msgbox Skylands_BothanieChallenge, MSGBOX_DEFAULT
    setflag FLAG_SKYLANDS_CONFRONTED
    goto Skylands_Battle

Skylands_Boss::
    lockall
    goto Skylands_Battle
Skylands_Battle:
    special HealPlayerParty
    specialvar VAR_RESULT, SkylandsPrepareDoubles
    goto_if_eq VAR_RESULT, 0, Skylands_NeedSecond
    goto_if_ne VAR_RESULT, 2, Skylands_StartBattle
    msgbox Skylands_Loan, MSGBOX_DEFAULT
Skylands_StartBattle:
    closemessage
    special SkylandsStartBattle
    waitstate
    specialvar VAR_RESULT, GetBattleOutcome
    goto_if_eq VAR_RESULT, B_OUTCOME_WON, Skylands_Won
    special HealPlayerParty
    msgbox Skylands_Retry, MSGBOX_YESNO
    goto_if_eq VAR_RESULT, YES, Skylands_Battle
    goto Skylands_Release
Skylands_NeedSecond:
    msgbox Skylands_TwoNeeded, MSGBOX_DEFAULT
    goto Skylands_Release

Skylands_Won:
    msgbox Skylands_BothanieLoss, MSGBOX_DEFAULT
    msgbox Skylands_LeoLoss, MSGBOX_DEFAULT
    msgbox Skylands_BothanieSnaps, MSGBOX_DEFAULT
    msgbox Skylands_LeoLeaves, MSGBOX_DEFAULT
    msgbox Skylands_BothanieLeaves, MSGBOX_DEFAULT
    closemessage
    applymovement LOCALID_SKY_BOTHANIE, Skylands_FoesDepart
    applymovement LOCALID_SKY_LEO, Skylands_FoesDepart
    waitmovement 0
    removeobject LOCALID_SKY_BOTHANIE
    removeobject LOCALID_SKY_LEO
    applymovement LOCALID_SKY_PLAZA_KING, Skylands_KingApproach
    applymovement LOCALID_SKY_PLAZA_QUEEN, Skylands_QueenApproach
    waitmovement 0
    msgbox Skylands_KingVictory, MSGBOX_DEFAULT
    msgbox Skylands_QueenVictory, MSGBOX_DEFAULT
    msgbox Skylands_KingThanks, MSGBOX_DEFAULT
    msgbox Skylands_QueenRepairs, MSGBOX_DEFAULT
    setflag FLAG_SKYLANDS_LIBERATED
    closemessage
    fadescreen FADE_TO_BLACK
    special SkylandsDaysLater
    waitstate
    goto Skylands_WarpPalace

Skylands_LeavePlaza::
    lockall
    goto Skylands_ExitPalace

Skylands_FoesApproach:
    walk_down
    walk_down
    step_end
Skylands_FoesDepart:
    walk_fast_up
    walk_fast_up
    walk_fast_up
    step_end
Skylands_KingApproach:
    walk_right
    step_end
Skylands_QueenApproach:
    walk_left
    step_end

Skylands_BothanieArrival:
    .string "AHAHAHA! Still refusing to\n"
    .string "surrender your precious little\p"
    .string "kingdom?$"

Skylands_LeoArrival:
    .string "Just hand it over already! You’re\n"
    .string "only making things worse for\p"
    .string "yourselves!$"

Skylands_KingRefuse:
    .string "We shall never surrender our\n"
    .string "kingdom to the likes of you!$"

Skylands_BothanieTaunt:
    .string "Oh, how unfortunate!$"

Skylands_BothanieSees:
    .string "Huh? Who’s this little thing?$"

Skylands_LeoSees:
    .string "Seriously? You’ve brought a CHILD\n"
    .string "to defend your kingdom?!$"

Skylands_BothanieLaugh:
    .string "AHAHAHAHA! How pathetic!$"

Skylands_QueenWarning:
    .string "You would be wise not to\n"
    .string "underestimate {PLAYER}.$"

Skylands_BothanieDoubt:
    .string "Oh, really?$"

Skylands_LeoChallenge:
    .string "Come on, then! Let’s see what this\n"
    .string "kid can do!$"

Skylands_BothanieChallenge:
    .string "Prepare to face us BOTH!$"

Skylands_BothanieLoss:
    .string "WHAT?! HOW DID WE LOSE TO A\n"
    .string "CHILD?!$"

Skylands_LeoLoss:
    .string "I TOLD YOU WE SHOULD’VE LEFT\n"
    .string "EARLIER!$"

Skylands_BothanieSnaps:
    .string "SHUT UP, LEO!$"

Skylands_LeoLeaves:
    .string "COME ON! LET’S GET OUT OF HERE!$"

Skylands_BothanieLeaves:
    .string "THIS ISN’T OVER, YOU LITTLE BRAT!$"

Skylands_KingVictory:
    .string "You have done it!$"

Skylands_QueenVictory:
    .string "Our kingdom has been saved!$"

Skylands_KingThanks:
    .string "On behalf of every inhabitant of\n"
    .string "the Skylands, we offer you our\p"
    .string "sincerest gratitude.$"

Skylands_QueenRepairs:
    .string "We shall begin restoring our\n"
    .string "kingdom immediately.$"

Skylands_Retry:
    .string "Your team has been restored. Try\n"
    .string "again?$"

Skylands_Loan:
    .string "A Noble Sprit will join you for\n"
    .string "this battle.$"

Skylands_TwoNeeded:
    .string "You need two ROBOMON for the\n"
    .string "battle. You can return once your\p"
    .string "team is ready.$"
