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
    .string "Guard the remaining residences! We\n"
    .string "cannot permit any further\p"
    .string "destruction!$"

Skylands_QueenOrders:
    .string "Ensure that every citizen remains\n"
    .string "within the safety of their home!$"

Skylands_EscortAnnounces:
    .string "Your Majesties, {PLAYER} has\n"
    .string "arrived.$"

Skylands_KingGreeting:
    .string "Ah! You have answered our request.\n"
    .string "We are immensely grateful for your\p"
    .string "arrival.$"

Skylands_QueenGreeting:
    .string "Please forgive the dreadful state\n"
    .string "of our kingdom. Bothanie and Leo\p"
    .string "have caused devastation beyond\n"
    .string "anything we could have\p"
    .string "anticipated.$"

Skylands_KingCrisis:
    .string "They seek control over the\n"
    .string "Skylands. We have refused to\p"
    .string "surrender our kingdom to them, and\n"
    .string "they have responded with\p"
    .string "destruction.$"

Skylands_QueenDefence:
    .string "Our Noble Sprits are doing\n"
    .string "everything within their power to\p"
    .string "protect our citizens.$"

Skylands_KingFear:
    .string "However, I fear that our defences\n"
    .string "shall not withstand another\p"
    .string "assault.$"

Skylands_QueenRequest:
    .string "{PLAYER}, we humbly ask that you\n"
    .string "assist us in defending our\p"
    .string "kingdom.$"

Skylands_NobleAlert:
    .string "YOUR MAJESTIES! THEY HAVE\n"
    .string "RETURNED!$"

Skylands_KingAlarm:
    .string "What?!$"

Skylands_NobleReport:
    .string "Bothanie and Leo! They are\n"
    .string "approaching the royal palace!$"

Skylands_QueenPrepare:
    .string "All guards, prepare yourselves\n"
    .string "immediately!$"

Skylands_RestoredKing:
    .string "Thanks to your remarkable efforts,\n"
    .string "our kingdom has finally been\p"
    .string "restored.$"

Skylands_RestoredQueen:
    .string "Our citizens may once again live\n"
    .string "without fear.$"

Skylands_KingGifts:
    .string "Please accept these gifts as a\n"
    .string "token of our gratitude.$"

Skylands_MoneyReward:
    .string "You received 35,000 in prize\n"
    .string "money!$"

Skylands_BoardsReward:
    .string "You received 20 Roboboards!$"

Skylands_GearsReward:
    .string "You received 5 Gears!$"

Skylands_BagFull:
    .string "We shall keep your remaining gifts\n"
    .string "until you have space.$"

Skylands_QueenTravel:
    .string "Should you wish to return, speak\n"
    .string "to the Sprit stationed next to the\p"
    .string "noble soul who brought you to\n"
    .string "MiningVille.$"
