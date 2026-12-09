@ The False Princess begins only after Skylands and the Food Realm are resolved.
FalsePrincess_PrepareTown::
    setflag FLAG_TEMP_2
    setflag FLAG_TEMP_3
    setflag FLAG_TEMP_4
    goto_if_set FLAG_FALSE_DONE, FalsePrincess_TownRestored
    goto_if_unset FLAG_FOOD_CRIME_DEFEATED, FalsePrincess_End
    setflag FLAG_TEMP_1
    goto_if_unset FLAG_FALSE_BRIEFED, FalsePrincess_ShowMessenger
    clearflag FLAG_TEMP_3
    end

FalsePrincess_ShowMessenger:
    clearflag FLAG_TEMP_2
    end

FalsePrincess_TownRestored:
    goto_if_set FLAG_FALSE_REWARD_GEARS, FalsePrincess_End
    clearflag FLAG_TEMP_4
    end

FalsePrincess_TownOnFrame::
    map_script_2 VAR_TEMP_1, 0, FalsePrincess_CheckArrival
    .2byte 0

FalsePrincess_CheckArrival:
    setvar VAR_TEMP_1, 1
    goto_if_set FLAG_FALSE_DONE, FalsePrincess_End
    goto_if_unset FLAG_FOOD_CRIME_DEFEATED, FalsePrincess_End
    goto_if_set FLAG_FALSE_BRIEFED, FalsePrincess_End
    getplayerxy VAR_0x8004, VAR_0x8005
    goto_if_ne VAR_0x8004, 16, FalsePrincess_End
    goto_if_ne VAR_0x8005, 19, FalsePrincess_End
    lockall
    applymovement LOCALID_FALSE_MESSENGER, FalsePrincess_Approach
    applymovement LOCALID_PLAYER, FalsePrincess_FaceNorth
    waitmovement 0
    goto FalsePrincess_Briefing

FalsePrincess_Alert::
    lockall
    faceplayer
FalsePrincess_Briefing:
    msgbox FalsePrincess_BriefingText, MSGBOX_DEFAULT
    closemessage
    setflag FLAG_FALSE_BRIEFED
    setflag FLAG_TEMP_2
    removeobject LOCALID_FALSE_MESSENGER
    clearflag FLAG_TEMP_3
    addobject LOCALID_FALSE_LOYAL_GUARD
    addobject LOCALID_FALSE_PANEL_5
    goto FalsePrincess_Release

FalsePrincess_Approach:
    walk_down
    walk_down
    step_end
FalsePrincess_FaceNorth:
    face_up
    step_end

FalsePrincess_FrontDoor::
    goto_if_set FLAG_FALSE_DONE, Skylands_EnterPalace
    goto_if_unset FLAG_FOOD_CRIME_DEFEATED, Skylands_EnterPalace
    lockall
    msgbox FalsePrincess_LockedText, MSGBOX_DEFAULT
    goto FalsePrincess_Release

FalsePrincess_Guard::
    lockall
    faceplayer
    goto_if_set FLAG_FALSE_CARD, FalsePrincess_GuardRepeat
    msgbox FalsePrincess_GuardText, MSGBOX_DEFAULT
    additem ITEM_PALACE_ACCESS_CARD, 1
    goto_if_eq VAR_RESULT, FALSE, FalsePrincess_InventoryFull
    setflag FLAG_FALSE_CARD
    playse SE_SELECT
    msgbox FalsePrincess_CardText, MSGBOX_DEFAULT
    goto FalsePrincess_Release
FalsePrincess_GuardRepeat:
    msgbox FalsePrincess_SideText, MSGBOX_DEFAULT
    goto FalsePrincess_Release

FalsePrincess_SideDoor::
    lockall
    goto_if_set FLAG_FALSE_DONE, Skylands_WarpPalace
    goto_if_unset FLAG_FALSE_CARD, FalsePrincess_Locked
    warp MAP_FALSE_PRINCESS_CORRIDOR, 8, 11
    waitstate
    end
FalsePrincess_Locked:
    msgbox FalsePrincess_LockedText, MSGBOX_DEFAULT
    goto FalsePrincess_Release

FalsePrincess_BattleGuardA::
    lockall
    faceplayer
    getpartysize
    goto_if_eq VAR_RESULT, 0, FalsePrincess_Release
    msgbox FalsePrincess_InterceptText, MSGBOX_DEFAULT
    setwildbattle SPECIES_NOBLE_SPRIT, 54
    dowildbattle
    specialvar VAR_RESULT, GetBattleOutcome
    goto_if_ne VAR_RESULT, B_OUTCOME_WON, FalsePrincess_BattleRetry
    setflag FLAG_FALSE_GUARD_A
    removeobject LOCALID_FALSE_CORR_A
    goto FalsePrincess_Release

FalsePrincess_BattleGuardB::
    lockall
    faceplayer
    getpartysize
    goto_if_eq VAR_RESULT, 0, FalsePrincess_Release
    msgbox FalsePrincess_InterceptText, MSGBOX_DEFAULT
    setwildbattle SPECIES_NOBLE_SPRIT, 56
    dowildbattle
    specialvar VAR_RESULT, GetBattleOutcome
    goto_if_ne VAR_RESULT, B_OUTCOME_WON, FalsePrincess_BattleRetry
    setflag FLAG_FALSE_GUARD_B
    removeobject LOCALID_FALSE_CORR_B
    goto FalsePrincess_Release

FalsePrincess_BattleRetry:
    special HealPlayerParty
    msgbox FalsePrincess_RetryText, MSGBOX_DEFAULT
    goto FalsePrincess_Release

FalsePrincess_TerminalA::
    lockall
    goto_if_unset FLAG_FALSE_GUARD_A, FalsePrincess_Guarded
    goto_if_unset FLAG_FALSE_GUARD_B, FalsePrincess_Guarded
    setflag FLAG_FALSE_TERMINAL_A
    playse SE_SELECT
    msgbox FalsePrincess_TerminalTextA, MSGBOX_DEFAULT
    goto FalsePrincess_Release
FalsePrincess_TerminalB::
    lockall
    goto_if_unset FLAG_FALSE_TERMINAL_A, FalsePrincess_TerminalOrder
    setflag FLAG_FALSE_TERMINAL_B
    playse SE_SELECT
    msgbox FalsePrincess_TerminalTextB, MSGBOX_DEFAULT
    goto FalsePrincess_Release
FalsePrincess_TerminalC::
    lockall
    goto_if_unset FLAG_FALSE_TERMINAL_B, FalsePrincess_TerminalOrder
    setflag FLAG_FALSE_TERMINAL_C
    playse SE_SELECT
    msgbox FalsePrincess_TerminalTextC, MSGBOX_DEFAULT
    goto FalsePrincess_Release
FalsePrincess_Guarded:
    msgbox FalsePrincess_GuardedText, MSGBOX_DEFAULT
    goto FalsePrincess_Release
FalsePrincess_TerminalOrder:
    msgbox FalsePrincess_OrderText, MSGBOX_DEFAULT
    goto FalsePrincess_Release

FalsePrincess_DungeonDoor::
    lockall
    goto_if_unset FLAG_FALSE_TERMINAL_C, FalsePrincess_Locked
    warp MAP_FALSE_PRINCESS_DUNGEON, 7, 9
    waitstate
    end
FalsePrincess_ThroneDoor::
    lockall
    goto_if_unset FLAG_FALSE_RESCUED, FalsePrincess_Locked
    warp MAP_FALSE_PRINCESS_THRONE, 8, 11
    waitstate
    end
FalsePrincess_ExitDungeon::
    lockall
    warp MAP_FALSE_PRINCESS_CORRIDOR, 7, 4
    waitstate
    end
FalsePrincess_ExitThrone::
    lockall
    warp MAP_FALSE_PRINCESS_CORRIDOR, 9, 4
    waitstate
    end
FalsePrincess_ExitCorridor::
    lockall
    warp MAP_SKYLANDS_RESTORED, 20, 8
    waitstate
    end

FalsePrincess_Rescue::
    lockall
    msgbox FalsePrincess_PrisonersText, MSGBOX_DEFAULT
    closemessage
    setflag FLAG_FALSE_RESCUED
    removeobject LOCALID_FALSE_DUNGEON_KING
    removeobject LOCALID_FALSE_DUNGEON_QUEEN
    playse SE_PIN
    msgbox FalsePrincess_AlarmText, MSGBOX_DEFAULT
    goto FalsePrincess_Release

FalsePrincess_SetThroneForm::
    call_if_set FLAG_FALSE_DONE, FalsePrincess_HideVillain
    setvar VAR_OBJ_GFX_ID_0, OBJ_EVENT_GFX_EVIL_PRINCESS
    goto_if_unset FLAG_FALSE_UPGRADED, FalsePrincess_End
    setvar VAR_OBJ_GFX_ID_0, OBJ_EVENT_GFX_EVIL_QUEEN
    end

FalsePrincess_HideVillain:
    setflag FLAG_TEMP_1
    return

FalsePrincess_Royals::
    lockall
    goto_if_set FLAG_FALSE_DONE, FalsePrincess_RewardLocked
    msgbox FalsePrincess_RoyalsText, MSGBOX_DEFAULT
    goto FalsePrincess_Release

FalsePrincess_Villain::
    lockall
    goto_if_set FLAG_FALSE_DONE, FalsePrincess_RewardLocked
    getpartysize
    goto_if_eq VAR_RESULT, 0, FalsePrincess_Release
    goto_if_set FLAG_FALSE_UPGRADED, FalsePrincess_BattleQueen
    msgbox FalsePrincess_ThroneText, MSGBOX_DEFAULT
    setflag FLAG_FALSE_PRINCESS_SEEN
    setwildbattle SPECIES_EVIL_PRINCESS, 60
    dowildbattle
    specialvar VAR_RESULT, GetBattleOutcome
    goto_if_ne VAR_RESULT, B_OUTCOME_WON, FalsePrincess_BattleRetry
    setflag FLAG_FALSE_UPGRADED
    msgbox FalsePrincess_UpgradeText, MSGBOX_DEFAULT
    closemessage
    setvar VAR_0x8004, 1
    setvar VAR_0x8005, 1
    setvar VAR_0x8006, 8
    setvar VAR_0x8007, 3
    special ShakeCamera
    waitstate
    playse SE_EXP
    dofieldeffectsparkle 8, 4, 0
    waitfieldeffect FLDEFF_SPARKLE
    fadescreen FADE_TO_WHITE
    removeobject LOCALID_FALSE_VILLAIN
    clearflag FLAG_TEMP_1
    setvar VAR_OBJ_GFX_ID_0, OBJ_EVENT_GFX_EVIL_QUEEN
    addobject LOCALID_FALSE_VILLAIN
    fadescreen FADE_FROM_WHITE
    msgbox FalsePrincess_QueenText, MSGBOX_DEFAULT
FalsePrincess_BattleQueen:
    special HealPlayerParty
    setflag FLAG_FALSE_QUEEN_SEEN
    setwildbattle SPECIES_EVIL_QUEEN, 65
    dowildbattle
    specialvar VAR_RESULT, GetBattleOutcome
    goto_if_ne VAR_RESULT, B_OUTCOME_WON, FalsePrincess_BattleRetry
    msgbox FalsePrincess_FarewellText, MSGBOX_DEFAULT
    closemessage
    applymovement LOCALID_FALSE_VILLAIN, FalsePrincess_EmergencyExit
    waitmovement 0
    removeobject LOCALID_FALSE_VILLAIN
    setflag FLAG_FALSE_DONE
    msgbox FalsePrincess_ThanksText, MSGBOX_DEFAULT
    goto FalsePrincess_RewardLocked

FalsePrincess_EmergencyExit:
    walk_fast_right
    walk_fast_right
    walk_fast_right
    walk_fast_right
    walk_fast_right
    walk_fast_right
    step_end

FalsePrincess_Reward::
    lockall
FalsePrincess_RewardLocked:
    goto_if_set FLAG_FALSE_REWARD_MONEY, FalsePrincess_RewardBoard
    addmoney 150000
    setflag FLAG_FALSE_REWARD_MONEY
    msgbox FalsePrincess_MoneyText, MSGBOX_DEFAULT
FalsePrincess_RewardBoard:
    goto_if_set FLAG_FALSE_REWARD_BOARD, FalsePrincess_RewardGears
    additem ITEM_MOTHERBOARD, 1
    goto_if_eq VAR_RESULT, FALSE, FalsePrincess_InventoryFull
    setflag FLAG_FALSE_REWARD_BOARD
    msgbox FalsePrincess_BoardText, MSGBOX_DEFAULT
FalsePrincess_RewardGears:
    goto_if_set FLAG_FALSE_REWARD_GEARS, FalsePrincess_RewardFinish
    additem ITEM_RARE_CANDY, 15
    goto_if_eq VAR_RESULT, FALSE, FalsePrincess_InventoryFull
    setflag FLAG_FALSE_REWARD_GEARS
    msgbox FalsePrincess_GearText, MSGBOX_DEFAULT
FalsePrincess_RewardFinish:
    goto FalsePrincess_Release

FalsePrincess_InventoryFull:
    msgbox FalsePrincess_BagText, MSGBOX_DEFAULT
    goto FalsePrincess_Release

FalsePrincess_EnterRift::
    goto_if_unset FLAG_SYS_GAME_CLEAR, FalsePrincess_End
    lockall
    goto_if_unset FLAG_FALSE_DONE, FalsePrincess_RiftLocked
    msgbox FalsePrincess_RiftText, MSGBOX_YESNO
    goto_if_ne VAR_RESULT, YES, FalsePrincess_Release
    clearflag FLAG_FORCE_RIFT_FROM_WEM_RESEARCH
    warp MAP_TIME_RIFT, 9, 11
    waitstate
    end
FalsePrincess_RiftLocked:
    msgbox RealmVoid_LockedText, MSGBOX_DEFAULT
    goto FalsePrincess_Release
FalsePrincess_ExitRift::
    lockall
    goto_if_set FLAG_FORCE_RIFT_FROM_WEM_RESEARCH, TimeRift_ExitToWemResearch
    warp MAP_REALM_VOID, VOID_RIFT_X, VOID_RIFT_RETURN_Y
    waitstate
    end

FalsePrincess_Release:
    closemessage
    releaseall
FalsePrincess_End:
    end

FalsePrincess_BriefingText:
    .string "SPRIT: You’re back! Alhamdulilah!\p"
    .string "A strange robot arrived while you\n"
    .string "were away. She calls herself the\l"
    .string "Evil Princess!\p"
    .string "She demanded that everyone obey\n"
    .string "her, but the King refused!\p"
    .string "She took over the palace and\n"
    .string "imprisoned the royal family!\p"
    .string "One of our guards escaped. He’s\n"
    .string "hiding behind the palace!$"
FalsePrincess_GuardText:
    .string "GUARD: Shhh! Her guards are\n"
    .string "everywhere!\p"
    .string "That ridiculous Princess isn’t\n"
    .string "even royalty!\p"
    .string "She hacked our security system\n"
    .string "and stole the Royal Power Core!\p"
    .string "She’s planning to use it to upgrade\n"
    .string "herself into something much stronger.\p"
    .string "Take this access card. You can\n"
    .string "enter through the side entrance.$"
FalsePrincess_CardText:
    .string "Obtained the Palace Access Card!$"
FalsePrincess_SideText:
    .string "GUARD: The door beside me leads\n"
    .string "to the palace corridors.$"
FalsePrincess_LockedText:
    .string "The door is locked.$"
FalsePrincess_InterceptText:
    .string "CORRUPTED GUARD: Intruder detected!$"
FalsePrincess_RetryText:
    .string "Your party recovered. You can\n"
    .string "challenge the robot again.$"
FalsePrincess_GuardedText:
    .string "The two corrupted guards still\n"
    .string "control these terminals.$"
FalsePrincess_OrderText:
    .string "Disable the previous terminal first.$"
FalsePrincess_TerminalTextA:
    .string "Security system 1 disabled.$"
FalsePrincess_TerminalTextB:
    .string "Security system 2 disabled.$"
FalsePrincess_TerminalTextC:
    .string "Security system 3 disabled.\n"
    .string "Dungeon unlocked.$"
FalsePrincess_PrisonersText:
    .string "KING: Alhamdulilah! Someone finally\n"
    .string "found us!\p"
    .string "QUEEN: That impostor thinks wearing\n"
    .string "a crown makes her royalty!\p"
    .string "KING: She’s stolen our Royal Power\n"
    .string "Core. If she connects it to herself,\l"
    .string "she’ll become incredibly powerful!$"
FalsePrincess_AlarmText:
    .string "You release the King and Queen.\p"
    .string "The palace alarm sounds!\p"
    .string "EVIL PRINCESS: EXCUSE ME?! WHO\n"
    .string "UNLOCKED MY DUNGEON?!\p"
    .string "GUARDS! GUARDS?!\p"
    .string "Ugh! Do I have to do EVERYTHING\n"
    .string "myself?!\p"
    .string "The throne room unlocks.$"
FalsePrincess_ThroneText:
    .string "EVIL PRINCESS: Oh, look! Another\n"
    .string "one of my loyal subjects!\p"
    .string "Well? Aren’t you going to\n"
    .string "congratulate me?\p"
    .string "KING: Get off my throne!\p"
    .string "EVIL PRINCESS: YOUR throne?! I\n"
    .string "found it, I sat on it, and now\l"
    .string "it’s MINE!\p"
    .string "QUEEN: That’s not how royalty works!\p"
    .string "EVIL PRINCESS: Nobody asked you!\p"
    .string "She turns towards you.\p"
    .string "EVIL PRINCESS: You look strong.\n"
    .string "Defeat me and MAYBE I’ll consider\l"
    .string "leaving.\p"
    .string "Actually, never mind. I’m not leaving!$"
FalsePrincess_UpgradeText:
    .string "EVIL PRINCESS: WHAT?! YOU BEAT ME?!\p"
    .string "Fine! Who needs to be a princess\n"
    .string "anyway?\p"
    .string "She connects the stolen Royal\n"
    .string "Power Core to her power socket.$"
FalsePrincess_QueenText:
    .string "EVIL QUEEN: HAHAHAHA!\p"
    .string "I’ve promoted myself!\p"
    .string "I’m the EVIL QUEEN now!\p"
    .string "KING: That’s even more ridiculous!\p"
    .string "EVIL QUEEN: QUIET! You’re\n"
    .string "interrupting my dramatic entrance!\p"
    .string "NOW LET’S TRY THAT AGAIN!$"
FalsePrincess_FarewellText:
    .string "EVIL QUEEN: WHAT?! AGAIN?!\p"
    .string "Stupid power core!\p"
    .string "The stolen Royal Power Core\n"
    .string "malfunctions and drops to the floor.\p"
    .string "EVIL QUEEN: Fine! Keep your boring\n"
    .string "palace!\p"
    .string "I’ll find a BETTER kingdom!$"
FalsePrincess_ThanksText:
    .string "KING: Alhamdulilah. It’s finally over.\p"
    .string "QUEEN: What a strange robot!\p"
    .string "KING: You’ve saved Skylands once\n"
    .string "again. Please accept this reward.$"
FalsePrincess_MoneyText:
    .string "You received 150,000 in prize money!$"
FalsePrincess_BoardText:
    .string "You received 1 Motherboard!$"
FalsePrincess_GearText:
    .string "You received 15 Gears!$"
FalsePrincess_BagText:
    .string "Your Bag is full. Make room and\n"
    .string "come back for the rest.$"
FalsePrincess_RiftText:
    .string "Enter the Time Rift?$"

FalsePrincess_RoyalsText:
    .string "The impostor is waiting on the throne.$"
