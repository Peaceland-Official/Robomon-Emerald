Skylands_Palace_MapScripts::
    map_script MAP_SCRIPT_ON_TRANSITION, Skylands_PreparePalace
    map_script MAP_SCRIPT_ON_FRAME_TABLE, Skylands_Palace_OnFrame
    .byte 0
Skylands_PreparePalace:
    setflag FLAG_SKYLANDS_HIDE_MESSENGER
    end
Skylands_Palace_OnFrame:
    map_script_2 VAR_TEMP_1, 0, Skylands_PalaceArrival
    .2byte 0
Skylands_PalaceArrival:
    setvar VAR_TEMP_1, 1
    goto_if_set FLAG_SKYLANDS_LIBERATED, Skylands_AudienceOnArrival
    goto_if_set FLAG_SKYLANDS_PALACE_BRIEFED, Skylands_Quiet
    lockall
    msgbox Skylands_KingOrders, MSGBOX_DEFAULT
    msgbox Skylands_QueenOrders, MSGBOX_DEFAULT
    applymovement LOCALID_PLAYER, Skylands_ApproachRoyals
    waitmovement 0
    msgbox Skylands_EscortAnnounces, MSGBOX_DEFAULT
    msgbox Skylands_KingGreeting, MSGBOX_DEFAULT
    msgbox Skylands_QueenGreeting, MSGBOX_DEFAULT
    msgbox Skylands_KingCrisis, MSGBOX_DEFAULT
    msgbox Skylands_QueenDefence, MSGBOX_DEFAULT
    msgbox Skylands_KingFear, MSGBOX_DEFAULT
    msgbox Skylands_QueenRequest, MSGBOX_DEFAULT
    clearflag FLAG_SKYLANDS_HIDE_MESSENGER
    addobject LOCALID_SKY_MESSENGER
    applymovement LOCALID_SKY_MESSENGER, Skylands_MessengerRush
    waitmovement 0
    msgbox Skylands_NobleAlert, MSGBOX_DEFAULT
    msgbox Skylands_KingAlarm, MSGBOX_DEFAULT
    msgbox Skylands_NobleReport, MSGBOX_DEFAULT
    msgbox Skylands_QueenPrepare, MSGBOX_DEFAULT
    setflag FLAG_SKYLANDS_PALACE_BRIEFED
    goto Skylands_ToPlaza

Skylands_ApproachRoyals:
    walk_up
    walk_up
    walk_up
    step_end
Skylands_MessengerRush:
    walk_fast_left
    walk_fast_up
    walk_fast_up
    step_end

Skylands_King::
    lockall
    goto_if_set FLAG_SKYLANDS_LIBERATED, Skylands_CheckAudience
    goto Skylands_ToPlaza
Skylands_Queen::
    goto Skylands_King

Skylands_ExitPalace::
    lockall
    goto_if_set FLAG_SKYLANDS_LIBERATED, Skylands_WarpRestored
    warp MAP_SKYLANDS_DESTROYED, 16, 7
    waitstate
    end

Skylands_AudienceOnArrival:
    goto_if_set FLAG_SKYLANDS_REWARD_GEARS, Skylands_Quiet
    goto Skylands_CheckAudience

Skylands_CheckAudience:
    goto_if_set FLAG_SKYLANDS_REWARD_MONEY, Skylands_CheckGiftItems
    lockall
    msgbox Skylands_RestoredKing, MSGBOX_DEFAULT
    msgbox Skylands_RestoredQueen, MSGBOX_DEFAULT
    msgbox Skylands_KingGifts, MSGBOX_DEFAULT
    addmoney 35000
    setflag FLAG_SKYLANDS_REWARD_MONEY
    msgbox Skylands_MoneyReward, MSGBOX_DEFAULT
Skylands_CheckGiftItems:
    lockall
    goto_if_set FLAG_SKYLANDS_REWARD_BOARDS, Skylands_CheckGearReward
    checkitemspace ITEM_POKE_BALL, 20
    goto_if_eq VAR_RESULT, FALSE, Skylands_GiftsFull
    additem ITEM_POKE_BALL, 20
    setflag FLAG_SKYLANDS_REWARD_BOARDS
    msgbox Skylands_BoardsReward, MSGBOX_DEFAULT
Skylands_CheckGearReward:
    goto_if_set FLAG_SKYLANDS_REWARD_GEARS, Skylands_RepeatTravel
    checkitemspace ITEM_RARE_CANDY, 5
    goto_if_eq VAR_RESULT, FALSE, Skylands_GiftsFull
    additem ITEM_RARE_CANDY, 5
    setflag FLAG_SKYLANDS_REWARD_GEARS
    msgbox Skylands_GearsReward, MSGBOX_DEFAULT
Skylands_RepeatTravel:
    msgbox Skylands_QueenTravel, MSGBOX_DEFAULT
    goto Skylands_Release
Skylands_GiftsFull:
    msgbox Skylands_BagFull, MSGBOX_DEFAULT
    goto Skylands_RepeatTravel

Skylands_KingOrders:
    .string "King Sprit: Guard the remaining\n"
    .string "residences! We cannot permit any\p"
    .string "further destruction!$"

Skylands_QueenOrders:
    .string "Queen Sprit: Ensure that every\n"
    .string "citizen remains within the\p"
    .string "safety of their home!$"

Skylands_EscortAnnounces:
    .string "Sprit: Your Majesties, {PLAYER}\n"
    .string "has arrived.$"

Skylands_KingGreeting:
    .string "King Sprit: Ah! You have\n"
    .string "answered our request. We are\p"
    .string "immensely grateful for your\n"
    .string "arrival.$"

Skylands_QueenGreeting:
    .string "Queen Sprit: Please forgive the\n"
    .string "dreadful state of our kingdom.\p"
    .string "Bothanie and Leo have caused\n"
    .string "devastation beyond anything we\p"
    .string "could have anticipated.$"

Skylands_KingCrisis:
    .string "King Sprit: They seek control\n"
    .string "over the Skylands. We have\p"
    .string "refused to surrender our kingdom\n"
    .string "to them, and they have responded\p"
    .string "with destruction.$"

Skylands_QueenDefence:
    .string "Queen Sprit: Our Noble Sprits\n"
    .string "are doing everything within\p"
    .string "their power to protect our\n"
    .string "citizens.$"

Skylands_KingFear:
    .string "King Sprit: However, I fear that\n"
    .string "our defences shall not withstand\p"
    .string "another assault.$"

Skylands_QueenRequest:
    .string "Queen Sprit: {PLAYER}, we humbly\n"
    .string "ask that you assist us in\p"
    .string "defending our kingdom.$"

Skylands_NobleAlert:
    .string "Noble Sprit: YOUR MAJESTIES!\n"
    .string "THEY HAVE RETURNED!$"

Skylands_KingAlarm:
    .string "King Sprit: What?!$"

Skylands_NobleReport:
    .string "Noble Sprit: Bothanie and Leo!\n"
    .string "They are approaching the royal\p"
    .string "palace!$"

Skylands_QueenPrepare:
    .string "Queen Sprit: All guards, prepare\n"
    .string "yourselves immediately!$"

Skylands_RestoredKing:
    .string "King Sprit: Thanks to your\n"
    .string "remarkable efforts, our kingdom\p"
    .string "has finally been restored.$"

Skylands_RestoredQueen:
    .string "Queen Sprit: Our citizens may\n"
    .string "once again live without fear.$"

Skylands_KingGifts:
    .string "King Sprit: Please accept these\n"
    .string "gifts as a token of our\p"
    .string "gratitude.$"

Skylands_MoneyReward:
    .string "You received 35,000 in prize\n"
    .string "money!$"

Skylands_BoardsReward:
    .string "You received 20 Roboboards!$"

Skylands_GearsReward:
    .string "You received 5 Gears!$"

Skylands_BagFull:
    .string "Queen Sprit: We shall keep your\n"
    .string "remaining gifts until you have\p"
    .string "space.$"

Skylands_QueenTravel:
    .string "Queen Sprit: Should you wish to\n"
    .string "return, speak to the Sprit\p"
    .string "stationed next to the noble soul\n"
    .string "who brought you to MiningVille.$"
