Underworld_Enter::
    lockall
    goto_if_set FLAG_RUSTY_UNLOCKED, Underworld_WarpFromVoid
    goto_if_unset FLAG_FALSE_DONE, Underworld_Locked
Underworld_WarpFromVoid:
    warp MAP_UNDERWORLD, UNDERWORLD_ARRIVAL_X, UNDERWORLD_ARRIVAL_Y
    waitstate
    end

Underworld_Locked:
    msgbox Underworld_LockedText, MSGBOX_DEFAULT
    goto Underworld_Release

Underworld_ReturnVoid::
    warp MAP_REALM_VOID, VOID_UNDERWORLD_X, VOID_UNDERWORLD_RETURN_Y
    waitstate
    end

Underworld_EnterCastle::
    warp MAP_UNDERWORLD_CASTLE, 12, 17
    waitstate
    end

Underworld_ExitCastle::
    warp MAP_UNDERWORLD, 22, 9
    waitstate
    end

Underworld_EnterPrison::
    warp MAP_UNDERWORLD_PRISON, 12, 16
    waitstate
    end

Underworld_ExitPrison::
    warp MAP_UNDERWORLD, 9, 18
    waitstate
    end

Underworld_Arrival::
    setvar VAR_TEMP_0, 1
    goto_if_set FLAG_UNDERWORLD_INTRO, Underworld_End
    lockall
    applymovement LOCALID_PLAYER, Underworld_FaceNorth
    waitmovement 0
    msgbox Underworld_ArrivalText, MSGBOX_DEFAULT
    closemessage
    setflag FLAG_UNDERWORLD_INTRO
    goto Underworld_Release

Underworld_FaceNorth:
    face_up
    step_end

Underworld_BoneKing::
    lockall
    goto_if_set FLAG_UNDERWORLD_DONE, Underworld_KingAfter
    goto Underworld_Council

Underworld_Underqueen::
    lockall
    goto_if_set FLAG_UNDERWORLD_DONE, Underworld_QueenAfter
    goto Underworld_Council

Underworld_Council:
    goto_if_set FLAG_UNDERWORLD_CHALLENGE_KING, Underworld_BattleKing
    goto_if_set FLAG_UNDERWORLD_CHALLENGE_QUEEN, Underworld_BattleQueen
    msgbox Underworld_CouncilText, MSGBOX_DEFAULT
    multichoice 14, 2, MULTI_UNDERWORLD_CROWN, FALSE
    goto_if_eq VAR_RESULT, 0, Underworld_SupportKing
    goto_if_eq VAR_RESULT, 1, Underworld_SupportQueen
    goto Underworld_Release

Underworld_SupportKing:
    setflag FLAG_UNDERWORLD_CHALLENGE_QUEEN
    msgbox Underworld_SupportKingText, MSGBOX_DEFAULT
Underworld_BattleQueen:
    closemessage
    setwildbattle SPECIES_UNDERQUEEN, 70, ITEM_NONE
    dowildbattle
    specialvar VAR_RESULT, GetBattleOutcome
    goto_if_ne VAR_RESULT, B_OUTCOME_WON, Underworld_Retry
    msgbox Underworld_QueenDefeatText, MSGBOX_DEFAULT
    goto Underworld_Peace

Underworld_SupportQueen:
    setflag FLAG_UNDERWORLD_CHALLENGE_KING
    msgbox Underworld_SupportQueenText, MSGBOX_DEFAULT
Underworld_BattleKing:
    closemessage
    setwildbattle SPECIES_BONE_KING, 70, ITEM_NONE
    dowildbattle
    specialvar VAR_RESULT, GetBattleOutcome
    goto_if_ne VAR_RESULT, B_OUTCOME_WON, Underworld_Retry
    msgbox Underworld_KingDefeatText, MSGBOX_DEFAULT

Underworld_Peace:
    msgbox Underworld_PeaceText, MSGBOX_DEFAULT
    setflag FLAG_UNDERWORLD_DONE
    setflag FLAG_RUSTY_UNLOCKED
    goto Underworld_Reward

Underworld_Retry:
    special HealPlayerParty
    msgbox Underworld_RetryText, MSGBOX_DEFAULT
    goto Underworld_Release

Underworld_KingAfter:
    msgbox Underworld_KingAfterText, MSGBOX_DEFAULT
    goto Underworld_Reward

Underworld_QueenAfter:
    msgbox Underworld_QueenAfterText, MSGBOX_DEFAULT

Underworld_Reward:
    goto_if_set FLAG_UNDERWORLD_REWARD_MONEY, Underworld_RewardBoard
    addmoney 200000
    setflag FLAG_UNDERWORLD_REWARD_MONEY
    msgbox Underworld_RewardMoneyText, MSGBOX_DEFAULT
Underworld_RewardBoard:
    goto_if_set FLAG_UNDERWORLD_REWARD_BOARD, Underworld_RewardGears
    additem ITEM_MOTHERBOARD, 1
    goto_if_eq VAR_RESULT, FALSE, Underworld_RewardBagFull
    setflag FLAG_UNDERWORLD_REWARD_BOARD
    msgbox Underworld_RewardBoardText, MSGBOX_DEFAULT
Underworld_RewardGears:
    goto_if_set FLAG_UNDERWORLD_REWARD_GEARS, Underworld_Release
    additem ITEM_RARE_CANDY, 20
    goto_if_eq VAR_RESULT, FALSE, Underworld_RewardBagFull
    setflag FLAG_UNDERWORLD_REWARD_GEARS
    msgbox Underworld_RewardGearsText, MSGBOX_DEFAULT
    goto Underworld_Release

Underworld_RewardBagFull:
    msgbox Underworld_RewardBagFullText, MSGBOX_DEFAULT

Underworld_Release:
    releaseall
Underworld_End:
    end

Underworld_Intro::
    map_script_2 VAR_TEMP_0, 0, Underworld_Arrival
    .2byte 0

Underworld_BoneResident::
    lockall
    goto_if_set FLAG_UNDERWORLD_DONE, Underworld_BoneResidentAfter
    msgbox Underworld_BoneResidentText, MSGBOX_DEFAULT
    goto Underworld_Release

Underworld_BoneResidentAfter:
    msgbox Underworld_BoneResidentAfterText, MSGBOX_DEFAULT
    goto Underworld_Release

Underworld_SnakeResident::
    lockall
    goto_if_set FLAG_UNDERWORLD_DONE, Underworld_SnakeResidentAfter
    msgbox Underworld_SnakeResidentText, MSGBOX_DEFAULT
    goto Underworld_Release

Underworld_SnakeResidentAfter:
    msgbox Underworld_SnakeResidentAfterText, MSGBOX_DEFAULT
    goto Underworld_Release

Underworld_PrisonResident::
    lockall
    goto_if_set FLAG_UNDERWORLD_DONE, Underworld_PrisonResidentAfter
    msgbox Underworld_PrisonResidentText, MSGBOX_DEFAULT
    goto Underworld_Release

Underworld_PrisonResidentAfter:
    msgbox Underworld_PrisonResidentAfterText, MSGBOX_DEFAULT
    goto Underworld_Release

Underworld_HomeResident::
    lockall
    goto_if_set FLAG_UNDERWORLD_DONE, Underworld_HomeResidentAfter
    msgbox Underworld_HomeResidentText, MSGBOX_DEFAULT
    goto Underworld_Release

Underworld_HomeResidentAfter:
    msgbox Underworld_HomeResidentAfterText, MSGBOX_DEFAULT
    goto Underworld_Release

Underworld_FrustratedResident::
    lockall
    goto_if_set FLAG_UNDERWORLD_DONE, Underworld_FrustratedResidentAfter
    msgbox Underworld_FrustratedResidentText, MSGBOX_DEFAULT
    goto Underworld_Release

Underworld_FrustratedResidentAfter:
    msgbox Underworld_FrustratedResidentAfterText, MSGBOX_DEFAULT
    goto Underworld_Release

Underworld_LockedText:
    .string "The portal is dormant. The\n"
    .string "Skylands chapter must be\l"
    .string "completed first.$"

Underworld_ArrivalText:
    .string "BONE PERSON: The Bone King has\n"
    .string "protected our prison and our\l"
    .string "people for years! HE deserves\l"
    .string "the crown!\p"
    .string "UNDERSNAKE: The Underqueen\n"
    .string "protects our homes! Why should\l"
    .string "the Bone King rule over us?\p"
    .string "BONE PERSON: Because he is\n"
    .string "clearly the better leader!\p"
    .string "UNDERSNAKE: THAT’S NOT TRUE!\p"
    .string "BONE PERSON: Wait! You’re not\n"
    .string "from around here, are you?\p"
    .string "UNDERSNAKE: Perfect! Someone\n"
    .string "who isn’t on either side!\p"
    .string "BONE PERSON: Go to the castle!\n"
    .string "Perhaps you can finally settle\l"
    .string "this argument.$"

Underworld_CouncilText:
    .string "BONE KING: I have guarded this\n"
    .string "realm for YEARS!\p"
    .string "UNDERQUEEN: And who do you\n"
    .string "think has been protecting\l"
    .string "everyone outside your precious\l"
    .string "prison?!\p"
    .string "BONE KING: ENOUGH!\p"
    .string "BONE KING: An outsider?\n"
    .string "Excellent! Perhaps YOU can\l"
    .string "settle this ridiculous\l"
    .string "argument.\p"
    .string "UNDERQUEEN: For once, I agree\n"
    .string "with you.\p"
    .string "BONE KING: Tell us. Who\n"
    .string "deserves to rule the\l"
    .string "Underworld?$"

Underworld_SupportKingText:
    .string "BONE KING: HA! A wise decision!\p"
    .string "UNDERQUEEN: WHAT?! You think HE\n"
    .string "is a better leader than ME?!\p"
    .string "UNDERQUEEN: I’ll show you\n"
    .string "exactly why you’re wrong!\p"
    .string "UNDERQUEEN: FACE ME IN BATTLE!$"

Underworld_SupportQueenText:
    .string "UNDERQUEEN: Finally! Someone\n"
    .string "with some sense!\p"
    .string "BONE KING: WHAT?! After\n"
    .string "everything I have done for this\l"
    .string "realm?!\p"
    .string "BONE KING: I refuse to accept\n"
    .string "this!\p"
    .string "BONE KING: VERY WELL! FACE ME\n"
    .string "IN BATTLE!$"

Underworld_KingDefeatText:
    .string "BONE KING: I wanted to prove I\n"
    .string "could lead. I let my people\l"
    .string "down.$"

Underworld_QueenDefeatText:
    .string "UNDERQUEEN: I thought winning\n"
    .string "would prove I was right. I let\l"
    .string "my people down.$"

Underworld_PeaceText:
    .string "BONE KING: Perhaps we have\n"
    .string "spent too much time fighting\l"
    .string "over a crown.\p"
    .string "UNDERQUEEN: Our people are\n"
    .string "divided because WE are divided.\p"
    .string "BONE KING: Then perhaps the\n"
    .string "Underworld does not need one\l"
    .string "ruler.\p"
    .string "UNDERQUEEN: It needs two!\p"
    .string "BONE KING: You protect your\n"
    .string "people, and I shall protect\l"
    .string "mine.\p"
    .string "UNDERQUEEN: And together, we\n"
    .string "protect the Underworld!\p"
    .string "BONE PERSON: Alhamdulilah! The\n"
    .string "argument is finally over!\p"
    .string "UNDERSNAKE: Wait… does that\n"
    .string "mean we can finally stop\l"
    .string "arguing?\p"
    .string "BONE PERSON: YES!$"

Underworld_RetryText:
    .string "Your ROBOMON have been\n"
    .string "repaired. Speak to either\l"
    .string "leader when you are ready for a\l"
    .string "rematch.$"

Underworld_KingAfterText:
    .string "BONE KING: I’ll keep the prison\n"
    .string "safe. The Underqueen and I now\l"
    .string "make decisions together.$"

Underworld_QueenAfterText:
    .string "UNDERQUEEN: I’ll look after our\n"
    .string "homes. The Bone King and I now\l"
    .string "share the crown.$"

Underworld_RewardMoneyText:
    .string "You received ¥200,000!$"

Underworld_RewardBoardText:
    .string "You obtained 1 Motherboard!$"

Underworld_RewardGearsText:
    .string "You obtained 20 Gears!$"

Underworld_RewardBagFullText:
    .string "Your BAG is full. Make room and\n"
    .string "speak to either leader to\l"
    .string "collect the rest of your\l"
    .string "reward.$"

Underworld_BoneResidentText:
    .string "The Bone King has never let us\n"
    .string "down. I want him to keep the\l"
    .string "crown!$"

Underworld_BoneResidentAfterText:
    .string "Alhamdulilah! Both leaders can\n"
    .string "help us now.$"

Underworld_SnakeResidentText:
    .string "The Underqueen looks after us.\n"
    .string "She has my support!$"

Underworld_SnakeResidentAfterText:
    .string "We can finally stop arguing and\n"
    .string "get back to our lives!$"

Underworld_PrisonResidentText:
    .string "The WARDENS train in the grey\n"
    .string "grass inside the prison.$"

Underworld_PrisonResidentAfterText:
    .string "The prison is peaceful again.\n"
    .string "The WARDENS still train in the\l"
    .string "grey grass.$"

Underworld_HomeResidentText:
    .string "UNDERSNAKES like the grey grass\n"
    .string "beside the castle. That’s where\l"
    .string "I go to get away from the\l"
    .string "shouting.$"

Underworld_HomeResidentAfterText:
    .string "The castle path is quiet again.\n"
    .string "UNDERSNAKES still like the grey\l"
    .string "grass nearby.$"

Underworld_FrustratedResidentText:
    .string "All this arguing is wearing me\n"
    .string "out. I wish they’d just talk to\l"
    .string "each other.$"

Underworld_FrustratedResidentAfterText:
    .string "I’m glad they finally talked.\n"
    .string "Now we can get along again.$"
