FoodRealm_MapScripts::
    map_script MAP_SCRIPT_ON_LOAD, FoodRealm_OnLoad
    map_script MAP_SCRIPT_ON_FRAME_TABLE, FoodRealm_IntroOnFrame
    .byte 0

FoodRealm_IntroOnFrame:
    map_script_2 VAR_TEMP_2, 0, FoodRealm_CheckWelcome
    .2byte 0

FoodRealm_CheckWelcome:
    setvar VAR_TEMP_2, 1
    goto_if_set FLAG_FOOD_JUDGE_WELCOMED, FoodRealm_EndWelcome
    getplayerxy VAR_0x8004, VAR_0x8005
    goto_if_ne VAR_0x8004, 16, FoodRealm_EndWelcome
    goto_if_ne VAR_0x8005, 23, FoodRealm_EndWelcome
    lockall
    applymovement OBJ_EVENT_ID_PLAYER, FoodRealm_FaceJudge
    applymovement 3, FoodRealm_JudgeApproach
    waitmovement 3
    goto FoodRealm_WelcomeDialogue

FoodRealm_EndWelcome:
    end

FoodRealm_WelcomeJudge::
    lockall
    faceplayer
FoodRealm_WelcomeDialogue:
    goto_if_set FLAG_FOOD_MARKET_EXPOSED, FoodRealm_WelcomeDone
    msgbox FoodRealm_Missing, MSGBOX_DEFAULT
FoodRealm_WelcomeDone:
    closemessage
    applymovement 3, FoodRealm_JudgeLeaves
    waitmovement 3
    setflag FLAG_FOOD_JUDGE_WELCOMED
    removeobject 3
    goto FoodRealm_Release

FoodRealm_FaceJudge:
    face_up
    step_end

FoodRealm_JudgeApproach:
    walk_down
    walk_down
    walk_down
    step_end

FoodRealm_JudgeLeaves:
    walk_up
    walk_up
    walk_up
    walk_up
    walk_up
    walk_up
    step_end

FoodRealm_OnLoad:
    call_if_set FLAG_FOOD_PASSAGE, FoodRealm_ChangeWall
    end

FoodRealm_ChangeWall:
    setmetatile 4, 17, 524, TRUE
    setmetatile 5, 17, 524, TRUE
    return

FoodRealm_Enter::
    lockall
    goto_if_set FLAG_RUSTY_UNLOCKED, FoodRealm_FindRitty
    goto_if_unset FLAG_CHIBI_LIBERATED, FoodRealm_PortalLocked
FoodRealm_FindRitty:
    setvar VAR_0x8004, 0
FoodRealm_CheckRitty:
    specialvar VAR_RESULT, ScriptGetPartyMonSpecies
    goto_if_eq VAR_RESULT, SPECIES_RITTY, FoodRealm_Offer
    addvar VAR_0x8004, 1
    goto_if_lt VAR_0x8004, 6, FoodRealm_CheckRitty
    msgbox FoodRealm_NeedRitty, MSGBOX_DEFAULT
    goto FoodRealm_Release

FoodRealm_PortalLocked:
    msgbox FoodRealm_PortalLockedText, MSGBOX_DEFAULT
    goto FoodRealm_Release

FoodRealm_Offer:
    msgbox FoodRealm_PortalQuestion, MSGBOX_YESNO
    goto_if_ne VAR_RESULT, YES, FoodRealm_Release
    warp MAP_FOOD_REALM, 16, 23
    waitstate
    end

FoodRealm_Return::
    lockall
    warp MAP_REALM_VOID, VOID_FOOD_X, VOID_FOOD_RETURN_Y
    waitstate
    end

FoodRealm_Investigation::
    lockall
    warp MAP_FOOD_INVESTIGATION, 7, 9
    waitstate
    end
FoodRealm_ExitInvestigation::
    lockall
    warp MAP_FOOD_REALM, 6, 8
    waitstate
    end
FoodRealm_Mansion::
    lockall
    warp MAP_FOOD_MANSION, 9, 13
    waitstate
    end
FoodRealm_ExitMansion::
    lockall
    warp MAP_FOOD_REALM, 24, 8
    waitstate
    end
FoodRealm_Court::
    lockall
    warp MAP_FOOD_COURT, 9, 13
    waitstate
    end
FoodRealm_ExitCourt::
    lockall
    warp MAP_FOOD_REALM, 16, 8
    waitstate
    end
FoodRealm_ExitMarket::
    lockall
    warp MAP_FOOD_REALM, 4, 18
    waitstate
    end

FoodRealm_Citizen::
    msgbox FoodRealm_CitizenText, MSGBOX_SIGN
    closemessage
    end

FoodRealm_Evidence::
    lockall
    goto_if_set FLAG_FOOD_EVIDENCE, FoodRealm_EvidenceFound
    msgbox FoodRealm_UseMon, MSGBOX_YESNO
    goto_if_ne VAR_RESULT, YES, FoodRealm_Release
    msgbox FoodRealm_ChooseMon, MSGBOX_DEFAULT
    closemessage
    special ChoosePartyMon
    waitstate
    goto_if_ge VAR_0x8004, 6, FoodRealm_Release
    specialvar VAR_RESULT, ScriptGetPartyMonSpecies
    goto_if_ne VAR_RESULT, SPECIES_RITTY, FoodRealm_WrongMon
    setflag FLAG_FOOD_EVIDENCE
FoodRealm_EvidenceFound:
    msgbox FoodRealm_EvidenceText, MSGBOX_DEFAULT
    goto FoodRealm_Release
FoodRealm_WrongMon:
    msgbox FoodRealm_CantUse, MSGBOX_DEFAULT
    goto FoodRealm_Release

FoodRealm_FindKey::
    lockall
    goto_if_set FLAG_FOOD_KEY_FOUND, FoodRealm_KeyLocation
    goto_if_unset FLAG_FOOD_EVIDENCE, FoodRealm_Plant
    additem ITEM_MYSTERIOUS_KEY, 1
    goto_if_eq VAR_RESULT, FALSE, FoodRealm_BagFull
    setflag FLAG_FOOD_KEY_FOUND
    playse SE_SELECT
    msgbox FoodRealm_GotKey, MSGBOX_DEFAULT
FoodRealm_KeyLocation:
    msgbox FoodRealm_KeyLocationText, MSGBOX_DEFAULT
    goto FoodRealm_Release
FoodRealm_Plant:
    msgbox FoodRealm_PlantText, MSGBOX_DEFAULT
    goto FoodRealm_Release

FoodRealm_Wall::
    lockall
    goto_if_set FLAG_FOOD_PASSAGE, FoodRealm_EnterMarket
    goto_if_set FLAG_FOOD_KEY_FOUND, FoodRealm_PromptUseKey
    checkitem ITEM_MYSTERIOUS_KEY, 1
    goto_if_eq VAR_RESULT, FALSE, FoodRealm_NoKey
FoodRealm_PromptUseKey:
    msgbox FoodRealm_UseKey, MSGBOX_YESNO
    goto_if_ne VAR_RESULT, YES, FoodRealm_Release
    setflag FLAG_FOOD_PASSAGE
    call FoodRealm_ChangeWall
    special DrawWholeMapView
    msgbox FoodRealm_Opened, MSGBOX_DEFAULT
FoodRealm_EnterMarket:
    closemessage
    warp MAP_FOOD_MARKET, 8, 13
    waitstate
    end
FoodRealm_NoKey:
    msgbox FoodRealm_NeedKey, MSGBOX_DEFAULT
    goto FoodRealm_Release

FoodRealm_ExposeMarket::
    lockall
    setflag FLAG_FOOD_MARKET_EXPOSED
    msgbox FoodRealm_MarketText, MSGBOX_DEFAULT
    goto FoodRealm_Release

FoodRealm_Judge::
    lockall
    goto_if_set FLAG_FOOD_CRIME_DEFEATED, FoodRealm_JudgeDone
    goto_if_set FLAG_FOOD_MARKET_EXPOSED, FoodRealm_CrimeSteak
    msgbox FoodRealm_Missing, MSGBOX_DEFAULT
    goto FoodRealm_Release

FoodRealm_CrimeSteak::
    lockall
    goto_if_set FLAG_FOOD_CRIME_DEFEATED, FoodRealm_JudgeDone
    goto_if_unset FLAG_FOOD_MARKET_EXPOSED, FoodRealm_Release
    msgbox FoodRealm_Confrontation, MSGBOX_DEFAULT
    trainerbattle_single TRAINER_CRIME_STEAK, FoodRealm_Challenge, FoodRealm_Admits, FoodRealm_BattleResult, FALSE
    goto FoodRealm_Release

FoodRealm_BattleResult::
    specialvar VAR_RESULT, GetBattleOutcome
    goto_if_eq VAR_RESULT, B_OUTCOME_WON, FoodRealm_Victory
    special HealPlayerParty
    msgbox FoodRealm_Retry, MSGBOX_DEFAULT
    goto FoodRealm_Release
FoodRealm_Victory:
    setflag FLAG_FOOD_CRIME_DEFEATED
    goto FoodRealm_Police
FoodRealm_JudgeDone:
    msgbox FoodRealm_Rescued, MSGBOX_DEFAULT
    goto FoodRealm_Release

FoodRealm_Police::
    lockall
    goto_if_unset FLAG_FOOD_CRIME_DEFEATED, FoodRealm_Release
    goto_if_set FLAG_FOOD_STONE_GIVEN, FoodRealm_JudgeDone
    msgbox FoodRealm_PoliceText, MSGBOX_DEFAULT
    additem ITEM_COSMIC_STONE, 1
    goto_if_eq VAR_RESULT, FALSE, FoodRealm_BagFull
    setflag FLAG_FOOD_STONE_GIVEN
    playse SE_SELECT
    msgbox FoodRealm_GotStone, MSGBOX_DEFAULT
    goto FoodRealm_Release
FoodRealm_BagFull:
    msgbox FoodRealm_Full, MSGBOX_DEFAULT
FoodRealm_Release:
    closemessage
    releaseall
    end

FoodRealm_PortalLockedText:
    .string "Food Realm portal.\n"
    .string "Opens after you help the ChibiVerse.$"
FoodRealm_PortalQuestion:
    .string "Enter the Food Realm?$"
FoodRealm_NeedRitty:
    .string "I’m pretty sure you need a specific\n"
    .string "cat ROBOMON to enter this realm.$"
FoodRealm_CitizenText:
    .string "Resident: Our food citizens are\n"
    .string "people. Eating them is illegal.\p"
    .string "Fish don’t speak like we do.\n"
    .string "They’re the exception.$"
FoodRealm_UseMon:
    .string "Would you like to use a ROBOMON\n"
    .string "on this?$"
FoodRealm_ChooseMon:
    .string "Which ROBOMON would you like\n"
    .string "to use?$"
FoodRealm_CantUse:
    .string "This ROBOMON can’t interact\n"
    .string "with it!$"
FoodRealm_EvidenceText:
    .string "Ritty recognises the scent. A label\n"
    .string "reads: ONE DOLLAR HOUSE.\p"
    .string "The note underneath says the key\n"
    .string "was left by a plant pot.$"
FoodRealm_PlantText:
    .string "A well-kept plant in a gold pot.$"
FoodRealm_GotKey:
    .string "You found the Mysterious Key!$"
FoodRealm_KeyLocationText:
    .string "The key has a tag: “Cracked wall,\n"
    .string "southwest of the courthouse.”$"
FoodRealm_NeedKey:
    .string "A key is needed for this.$"
FoodRealm_UseKey:
    .string "Use the key on this?$"
FoodRealm_Opened:
    .string "The wall slides aside.$"
FoodRealm_MarketText:
    .string "The ledger lists missing residents\n"
    .string "as stock for the Food Market.\p"
    .string "The orders carry Crime Steak’s seal.\n"
    .string "Take the evidence to Pizza Judge.$"
FoodRealm_Missing:
    .string "Pizza Judge: People are going\n"
    .string "missing without warning.\p"
    .string "Some are close friends of mine. A\n"
    .string "man and his sister lived in the\l"
    .string "One Billion Dollar House.\p"
    .string "It’s the run-down one. Look there\n"
    .string "for a clue, please.$"
FoodRealm_Confrontation:
    .string "Pizza Judge: This ledger proves you\n"
    .string "ran the illegal Food Market.\p"
    .string "Crime Steak: You should have kept\n"
    .string "your nose out of my business!\p"
    .string "{PLAYER}: Hey, be nice to him.$"
FoodRealm_Challenge:
    .string "Crime Steak: Oh, what are you going\n"
    .string "to do about it? Come fight me if\l"
    .string "you’re that strong.$"
FoodRealm_Admits:
    .string "Crime Steak: It’s over…$"
FoodRealm_Retry:
    .string "Your party recovered. Speak to\n"
    .string "Crime Steak when you’re ready.$"
FoodRealm_Rescued:
    .string "Pizza Judge: My friends are safe.\n"
    .string "The Food Market is closed.$"
FoodRealm_PoliceText:
    .string "Donut Police: Crime Steak dropped\n"
    .string "this strange stone.\p"
    .string "We aren’t sure what it is. Professor\n"
    .string "Wem said only one exists.\p"
    .string "It was recently stolen from his lab.\n"
    .string "We’re sure he’d want you to have it.$"
FoodRealm_GotStone:
    .string "You received the Cosmic Stone!$"
FoodRealm_Full:
    .string "There’s no room in your Bag.$"

FoodRealm_Resident::
    lock
    faceplayer
    msgbox FoodRealm_ResidentText, MSGBOX_DEFAULT
    release
    end

FoodRealm_ResidentText:
    .string "Donut Man: A single dollar buys a\n"
    .string "mansion here. A billion gets you\l"
    .string "a place with holes in the roof.$"
