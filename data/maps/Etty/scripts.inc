Etty_MapScripts::
    map_script MAP_SCRIPT_ON_TRANSITION, Etty_OnTransition
    map_script MAP_SCRIPT_ON_RESUME, Etty_ForceWelcomeOnResume
	map_script MAP_SCRIPT_ON_FRAME_TABLE, Etty_OnFrame
	.byte 0

Etty_OnFrame:
	map_script_2 VAR_LITTLEROOT_INTRO_STATE, 6, Etty_EventScript_WemWelcome
    map_script_2 VAR_TEMP_0, 0, Etty_ForceWelcomeOnFrame
	.2byte 0

Etty_PlayersHouseSign::
    msgbox Etty_PlayersHouseSign_Text, MSGBOX_SIGN
    closemessage
    end

Etty_PlayersHouseSign_Text:
    .string "{PLAYER}'s House$"

Etty_EventScript_WemWelcome::
	lockall
	clearflag FLAG_HIDE_LITTLEROOT_TOWN_BIRCH
	addobject LOCALID_ETTY_WEM
	applywaitmovement LOCALID_ETTY_WEM, Etty_WemApproach
	msgbox Etty_WemWelcomeText, MSGBOX_DEFAULT
	msgbox Etty_WemHouseText, MSGBOX_DEFAULT
	setvar VAR_LITTLEROOT_INTRO_STATE, 7
	setflag FLAG_HIDE_LITTLEROOT_TOWN_BIRCH
	removeobject LOCALID_ETTY_WEM
	releaseall
	end

Etty_WemApproach:
	face_left
	step_end

Etty_WemWelcomeText:
	.string "PROF. WEM: {PLAYER}!\n"
	.string "Welcome to Etty!$"

Etty_WemHouseText:
	.string "PROF. WEM: Your house is to\n"
	.string "the northwest of here.\p"
	.string "Look for the sign outside!\n"
	.string "Go in and speak to Mom.\p"
	.string "Then visit my ROBOMON laboratory.$"

Etty_RandomPersonsHouseSign::
    goto_if_set FLAG_SKYLANDS_LIBERATED, Etty_ChibiEnterKeeper
    msgbox Etty_RandomPersonsHouseText, MSGBOX_SIGN
    closemessage
    end

Etty_OldLadysHouseSign::
    msgbox Etty_OldLadysHouseText, MSGBOX_SIGN
    closemessage
    end

Etty_ProfessionalNappersHouseSign::
    msgbox Etty_ProfessionalNappersHouseText, MSGBOX_SIGN
    closemessage
    end

Etty_BreadEnthusiastsHouseSign::
    msgbox Etty_BreadEnthusiastsHouseText, MSGBOX_SIGN
    closemessage
    end

Etty_RetiredRobotsHouseSign::
    msgbox Etty_RetiredRobotsHouseText, MSGBOX_SIGN
    closemessage
    end

Etty_MissingSockCollectorsHouseSign::
    msgbox Etty_MissingSockCollectorsHouseText, MSGBOX_SIGN
    closemessage
    end

Etty_WemsLabSign::
    msgbox Etty_WemsLabText, MSGBOX_SIGN
    closemessage
    end

Etty_RoboMartSign::
    msgbox Etty_RoboMartText, MSGBOX_SIGN
    closemessage
    end

Etty_FactorySign::
    msgbox Etty_FactoryText, MSGBOX_SIGN
    closemessage
    end

Etty_EreesLairSign::
    msgbox Etty_EreesLairText, MSGBOX_SIGN
    closemessage
    end

Etty_RandomPersonsHouseText:
    .string "Random Person's House$"

Etty_OldLadysHouseText:
    .string "Old Lady's House$"

Etty_ProfessionalNappersHouseText:
    .string "Professional Napper's House$"

Etty_BreadEnthusiastsHouseText:
    .string "Bread Enthusiast's House$"

Etty_RetiredRobotsHouseText:
    .string "Retired Robot's House$"

Etty_MissingSockCollectorsHouseText:
    .string "Missing Sock Collector's House$"

Etty_WemsLabText:
    .string "PROF. WEM's\n"
    .string "Laboratory$"

Etty_RoboMartText:
    .string "RoboMart$"

Etty_FactoryText:
    .string "The Factory$"

Etty_EreesLairText:
    .string "Definitely NOT\n"
    .string "Eree's Lair$"

@ Guard dialogue, ready to be connected to the entrance event.
Etty_EreeGuardNoStarterText:
    .string "DO NOT. DO NOT. DO NOT GO IN\n"
    .string "THERE WITHOUT A ROBOMON!\p"
    .string "It's wayyy too dangerous!$"

Etty_EreeGuardOfferOilText:
    .string "Uhh, please be careful...\p"
    .string "Take this Normal Oil to heal\n"
    .string "your Robomon if they get low\n"
    .string "on health!$"

Etty_EreeGuardAfterOilText:
    .string "Please be careful, I want\n"
    .string "you to stay safe.$"

@ Eree's boss dialogue, awaiting battle trainer and NPC events.
Etty_EreeStartBattleText:
    .string "ARGH! YOU STARTLED ME!\p"
    .string "NO ONE STARTLES ME!\p"
    .string "YOU'LL PAY FOR THAT!$"

Etty_EreeDefeatedText:
    .string "NO! HOW DID I LOSE?!$"

Etty_EreeDroppedItemText:
    .string "Eree ran away. He seems to\n"
    .string "have dropped something...$"

Etty_EreeFireStoneText:
    .string "You got a Fire Stone!$"

@ Rouse: separate from Eree's Lair. A-button entrance checks the party
@ for any ROBOMON before entering; no unconditional door warp.
Etty_RouseSign::
    msgbox Etty_RouseSignText, MSGBOX_SIGN
    closemessage
    end

Etty_RouseSignText:
    .string "The Rouse$"

Etty_RouseDoor::
    lockall
    getpartysize
    goto_if_eq VAR_RESULT, 0, Etty_RouseDoor_NoRobomon
    @ Keep controls locked through the warp, as with the indoor exits.
    warp MAP_ETTY_ROUSE_1F, 8, 7
    waitstate
    end

Etty_RouseDoor_NoRobomon:
    msgbox Etty_RouseRequiresRobomonText, MSGBOX_DEFAULT
    releaseall
    end

Etty_RouseRequiresRobomonText:
    .string "You must have at least one\n"
    .string "ROBOMON to enter The Rouse!$"

@ Random encounters planned for The Rouse: SCIENTIST, LILY, RITTY.
@ THE CONTROLLER (#96) is a unique A-button interaction beside the upstairs game console,
@ never a random encounter; see docs/rouse_controller_encounter.md.
@ The supplied front/back artwork must be converted into native
@ 64x64 GBA battle graphics and species must be registered before
@ encounter tables can reference them.


@ Eree's Lair is a separate building east of Wem's laboratory.
@ The door checks for any starter and awards the guard's Normal Oil once.
Etty_EreeLabDoor::
	lockall
	getpartysize
	goto_if_eq VAR_RESULT, 0, Etty_EreeLabDoor_NoRobomon
	goto_if_set FLAG_ETTY_EREE_GUARD_OIL_GIVEN, Etty_EreeLabDoor_Enter
	msgbox Etty_EreeGuardOfferOilText, MSGBOX_DEFAULT
	@ Award the same real Normal Oil item without Emerald's musical fanfare.
	additem ITEM_POTION, 1
	goto_if_eq VAR_RESULT, FALSE, Etty_EreeLabDoor_BagFull
	setflag FLAG_ETTY_EREE_GUARD_OIL_GIVEN
	playse SE_SUCCESS
	msgbox Etty_EreeGuardObtainedOilText, MSGBOX_DEFAULT

Etty_EreeLabDoor_Enter::
	@ Do not release controls before entering the lab.
	warp MAP_ETTY_EREE_LAB, 6, 11
	waitstate
	end

Etty_EreeLabDoor_NoRobomon::
	msgbox Etty_EreeGuardNoStarterText, MSGBOX_DEFAULT
	releaseall
	end

Etty_EreeLabDoor_BagFull::
	msgbox Etty_EreeLabDoor_BagFullText, MSGBOX_DEFAULT
	releaseall
	end

@ The guard must actually give Normal Oil when spoken to, not merely
@ claim the player already received it. The entrance awards the same item
@ only if this flag remains unset, preventing duplicate gifts.
Etty_EreeGuard::
	lock
	faceplayer
	getpartysize
	goto_if_eq VAR_RESULT, 0, Etty_EreeGuard_BeforeStarter
	goto_if_set FLAG_ETTY_EREE_GUARD_OIL_GIVEN, Etty_EreeGuard_AfterOil
	msgbox Etty_EreeGuardOfferOilText, MSGBOX_DEFAULT
	@ Spoken-to guard and door must share the same one-time reward flag.
	additem ITEM_POTION, 1
	goto_if_eq VAR_RESULT, FALSE, Etty_EreeGuard_BagFull
	setflag FLAG_ETTY_EREE_GUARD_OIL_GIVEN
	playse SE_SUCCESS
	msgbox Etty_EreeGuardObtainedOilText, MSGBOX_DEFAULT
	release
	end

Etty_EreeGuard_AfterOil::
	msgbox Etty_EreeGuardAfterOilText, MSGBOX_DEFAULT
	release
	end

Etty_EreeGuard_BagFull::
	msgbox Etty_EreeLabDoor_BagFullText, MSGBOX_DEFAULT
	release
	end

Etty_EreeGuard_BeforeStarter::
	msgbox Etty_EreeGuardNoStarterText, MSGBOX_DEFAULT
	release
	end

Etty_EreeLabDoor_BagFullText:
	.string "Your BAG is full!\n"
	.string "Make room for the NORMAL OIL.$"

@ The dock repairman and boat share the same interactive first step.
@ Civilian is registered, but the selector is not implemented yet.
@ Until selection is implemented, never fake a selection,
@ remove a ROBOMON or warp to MiningVille before the PC/party selector exists.
Etty_Dock_BoatRepairman::
    lock
    faceplayer
    call Etty_Dock_OfferChoice
    release
    end

Etty_Dock_Boat::
    lockall
    call Etty_Dock_OfferChoice
    releaseall
    end

Etty_Dock_OfferChoice:
    goto_if_set FLAG_ETTY_BOAT_REPAIRED, Etty_Dock_TravelOffer
    msgbox Etty_Dock_BoatRepairmanIntro, MSGBOX_DEFAULT
    multichoice 2, 6, MULTI_ETTY_DOCK_CHOOSE, FALSE
    goto_if_eq VAR_RESULT, MULTI_B_PRESSED, Etty_Dock_OfferChoiceLater
    goto_if_eq VAR_RESULT, 1, Etty_Dock_OfferChoiceLater
    getpartysize
    copyvar VAR_0x8005, VAR_RESULT
    setvar VAR_0x8004, 0
Etty_Dock_CheckParty:
    goto_if_ge VAR_0x8004, VAR_0x8005, Etty_Dock_NoEligibleParty
    specialvar VAR_RESULT, ScriptGetPartyMonSpecies
    goto_if_eq VAR_RESULT, SPECIES_CIVILLIAN, Etty_Dock_FoundPartyCivillian
    addvar VAR_0x8004, 1
    goto Etty_Dock_CheckParty

Etty_Dock_NoEligibleParty:
    msgbox Etty_Dock_NoCivillianText, MSGBOX_DEFAULT
    msgbox Etty_Dock_NoSpareText, MSGBOX_DEFAULT
    return

Etty_Dock_FoundPartyCivillian:
    getpartysize
    goto_if_le VAR_RESULT, 1, Etty_Dock_OnlyOneMon
    msgbox Etty_Dock_SelectCivillianText, MSGBOX_DEFAULT
    special ChoosePartyMon
    waitstate
    goto_if_ge VAR_0x8004, 6, Etty_Dock_OfferChoiceLater
    specialvar VAR_RESULT, ScriptGetPartyMonSpecies
    goto_if_ne VAR_RESULT, SPECIES_CIVILLIAN, Etty_Dock_WrongSpecies
    specialvar VAR_RESULT, EttySelectedCivillianIsShiny
    goto_if_eq VAR_RESULT, FALSE, Etty_Dock_ConfirmHandover
    msgbox Etty_Dock_ShinyWarningText, MSGBOX_DEFAULT
    multichoice 2, 6, MULTI_ETTY_SHINY_CONFIRM, FALSE
    goto_if_ne VAR_RESULT, 0, Etty_Dock_OfferChoiceLater

Etty_Dock_ConfirmHandover:
    specialvar VAR_RESULT, EttyGiveSpareCivillian
    goto_if_eq VAR_RESULT, FALSE, Etty_Dock_OnlyOneMon
    setflag FLAG_ETTY_BOAT_REPAIRED
    msgbox Etty_Dock_RepairAcceptedText, MSGBOX_YESNO
    goto_if_eq VAR_RESULT, YES, Etty_Dock_Travel
    return

Etty_Dock_TravelOffer:
    msgbox Etty_Dock_TravelText, MSGBOX_YESNO
    goto_if_eq VAR_RESULT, YES, Etty_Dock_Travel
    return

Etty_Dock_Travel:
    closemessage
    fadescreen FADE_TO_BLACK
    applymovement LOCALID_PLAYER, Etty_Dock_HidePassenger
    applymovement 3, Etty_Dock_HidePassenger
    waitmovement LOCALID_PLAYER
    waitmovement 3
    hideobjectat OBJ_EVENT_ID_PLAYER, MAP_ETTY
    hideobjectat 3, MAP_ETTY
    special SpawnCameraObject
    fadescreen FADE_FROM_BLACK
    applymovement 4, Etty_Dock_BoatDepart
    applymovement LOCALID_CAMERA, Etty_Dock_BoatDepart
    waitmovement 4
    waitmovement LOCALID_CAMERA
    fadescreen FADE_TO_BLACK
    special RemoveCameraObject
    applymovement LOCALID_PLAYER, Etty_Dock_ShowPassenger
    waitmovement LOCALID_PLAYER
    showobjectat OBJ_EVENT_ID_PLAYER, MAP_ETTY
    setflag FLAG_MININGVILLE_ARRIVED_BY_BOAT
    warp MAP_MINING_VILLE_ARRIVAL, 16, 14
    waitstate
    return

Etty_Dock_HidePassenger:
    set_invisible
    step_end

Etty_Dock_ShowPassenger:
    set_visible
    step_end

Etty_Dock_BoatDepart:
    walk_slow_right
    walk_slow_right
    walk_right
    walk_right
    walk_right
    walk_right
    walk_right
    walk_right
    walk_right
    walk_right
    walk_right
    walk_right
    walk_right
    walk_right
    step_end

Etty_Dock_ShinyWarningText:
    .string "Wha- Hey! Y-you caught this?!\p"
    .string "I can’t take a shiny Civilian!\p"
    .string "Are you sure you want to give\n"
    .string "this to me?$"

Etty_Dock_TravelText:
    .string "Ready to go to MiningVille?$"

Etty_Dock_OnlyOneMon:
    msgbox Etty_Dock_OnlyOneMonText, MSGBOX_DEFAULT
    return

Etty_Dock_WrongSpecies:
    msgbox Etty_Dock_WrongSpeciesText, MSGBOX_DEFAULT
    return

Etty_Dock_SelectCivillianText:
    .string "Choose a spare Civilian.$"

Etty_Dock_OnlyOneMonText:
    .string "Keep your only ROBOMON!$"

Etty_Dock_WrongSpeciesText:
    .string "I need a Civilian ROBOMON!$"

Etty_Dock_FoundPartyCivillianText:
    .string "You have a Civilian!\p"
    .string "Keep it safe for now.$"

Etty_Dock_OfferChoiceLater:
    msgbox Etty_Dock_ComeBackText, MSGBOX_DEFAULT
    return

Etty_Dock_BoatRepairmanIntro:
    .string "Man, this is extremely\n"
    .string "difficult!\p"
    .string "If only I had a Civilian\n"
    .string "ROBOMON to help me repair\p"
    .string "this boat! Hey! You wouldn’t\n"
    .string "happen to have a spare\p"
    .string "Civilian ROBOMON lying\n"
    .string "around?!$"

@ No-eligible dialogue is active. The repair-accepted and travel lines below
@ must stay hidden until a real party/PC Civilian selection is implemented.
Etty_Dock_NoCivillianText:
    .string "You don’t have a Civilian!$"

Etty_Dock_NoSpareText:
    .string "Don’t have any spare? No\n"
    .string "worries! I heard they spawn\p"
    .string "on the paths near the dock!$"

Etty_Dock_RepairAcceptedText:
    .string "What? You WILL help me?!\p"
    .string "Oh thank you! Thank you so\n"
    .string "much! Just for that, I’m\p"
    .string "gonna give you a ride!\p"
    .string "Where you off to?\n"
    .string "MiningVille?! Uhh, okay!\p"
    .string "Should we go now?$"

Etty_Dock_ComeBackText:
    .string "See you again soon!$"

Etty_EreeGuardObtainedOilText:
    .string "Obtained the NORMAL OIL!$"

Etty_PracticeBeginner::
    lock
    faceplayer
    getpartysize
    goto_if_eq VAR_RESULT, 0, Etty_PracticeNeedsStarter
    msgbox Etty_PracticeBeginnerOffer, MSGBOX_YESNO
    goto_if_eq VAR_RESULT, NO, Etty_PracticeFinished
    cleartrainerflag TRAINER_ETTY_PRACTICE_BEGINNER
    trainerbattle_single TRAINER_ETTY_PRACTICE_BEGINNER, Etty_PracticeReady, Etty_PracticeDefeated, Etty_PracticeFinished, FALSE
    release
    end

Etty_PracticeBeginnerOffer:
    .string "Want to practise against my\n"
    .string "level 4 Civilian?$"

Etty_PracticeRegular::
    lock
    faceplayer
    getpartysize
    goto_if_eq VAR_RESULT, 0, Etty_PracticeNeedsStarter
    msgbox Etty_PracticeRegularOffer, MSGBOX_YESNO
    goto_if_eq VAR_RESULT, NO, Etty_PracticeFinished
    cleartrainerflag TRAINER_ETTY_PRACTICE_REGULAR
    trainerbattle_single TRAINER_ETTY_PRACTICE_REGULAR, Etty_PracticeReady, Etty_PracticeDefeated, Etty_PracticeFinished, FALSE
    release
    end

Etty_PracticeRegularOffer:
    .string "Want to practise against my\n"
    .string "level 8 Civilian?$"

Etty_PracticeVeteran::
    lock
    faceplayer
    getpartysize
    goto_if_eq VAR_RESULT, 0, Etty_PracticeNeedsStarter
    msgbox Etty_PracticeVeteranOffer, MSGBOX_YESNO
    goto_if_eq VAR_RESULT, NO, Etty_PracticeFinished
    cleartrainerflag TRAINER_ETTY_PRACTICE_VETERAN
    trainerbattle_single TRAINER_ETTY_PRACTICE_VETERAN, Etty_PracticeReady, Etty_PracticeDefeated, Etty_PracticeFinished, FALSE
    release
    end

Etty_PracticeVeteranOffer:
    .string "Want to practise against my\n"
    .string "level 12 Civilian?$"

Etty_PracticeFinished:
    release
    end

Etty_PracticeNeedsStarter:
    msgbox Etty_PracticeGetStarter, MSGBOX_DEFAULT
    release
    end

Etty_PracticeGetStarter:
    .string "Come back once you have a ROBOMON\n"
    .string "of your own!$"

Etty_PracticeReady:
    .string "Let’s practise!$"

Etty_PracticeDefeated:
    .string "Good match! Come back any time.$"

Etty_ChibiMayor::
    lockall
    goto_if_unset FLAG_SKYLANDS_LIBERATED, Etty_ChibiClosed
    goto_if_set FLAG_CHIBI_MAYOR_MET, Etty_ChibiMayorDirections
    msgbox Etty_ChibiMayorText, MSGBOX_DEFAULT
    setflag FLAG_CHIBI_MAYOR_MET
    releaseall
    end
Etty_ChibiMayorDirections:
    msgbox Etty_ChibiMayorDirectionsText, MSGBOX_DEFAULT
    releaseall
    end
Etty_ChibiEnterKeeper::
    lockall
    goto_if_unset FLAG_SKYLANDS_LIBERATED, Etty_ChibiClosed
    warp MAP_REALM_KEEPER, 6, 8
    waitstate
    end
Etty_ChibiClosed:
    msgbox Etty_ChibiClosedText, MSGBOX_DEFAULT
    releaseall
    end
Etty_ChibiClosedText:
    .string "The Realm Keeper is away.$"
Etty_ChibiMayorText:
    .string "Mayor: Ah! {PLAYER}! Just the robot\n"
    .string "I was looking for!\p"
    .string "Word of your adventures has spread\n"
    .string "throughout Etty!\p"
    .string "I have recently hired a Realm Keeper.\n"
    .string "He can transport you to realms\l"
    .string "beyond our own!\p"
    .string "Why don’t you pay him a visit?$"

Etty_ChibiMayorDirectionsText:
    .string "Mayor: The Realm Keeper lives\n"
    .string "in the house just east of here.$"

Etty_OnTransition:
    setflag FLAG_FORCE_WELCOME_HIDDEN
    call Etty_ForceWelcomeVisibility
    setflag FLAG_HIDE_ETTY_JADEN
    goto_if_set FLAG_LEE_DEFEATED, Skylands_SetEttySprits
    goto_if_set FLAG_FORCE_FINALE_SEEN, Etty_ShowJaden
    goto_if_set FLAG_POSTGAME_JADEN_FAREWELL, Skylands_SetEttySprits
    goto_if_set FLAG_ETERNAL_SANDS_CAUGHT, Etty_ShowJaden
    goto_if_set FLAG_CORRUPTED_BOSS_CAUGHT, Etty_ShowJaden
    goto_if_unset FLAG_ETERNAL_NORTH_LEAD, Skylands_SetEttySprits
Etty_ShowJaden:
    clearflag FLAG_HIDE_ETTY_JADEN
    goto Skylands_SetEttySprits


Etty_TalkJaden::
    lock
    faceplayer
    goto_if_set FLAG_FORCE_FINALE_SEEN, LeeCastle_JadenMap
    goto_if_set FLAG_ETERNAL_SANDS_CAUGHT, Postgame_Jaden
    msgbox Etty_JadenDesertText, MSGBOX_DEFAULT
    release
    end

Etty_JadenDesertText:
    .string "JADEN: Wow, you've almost\n"
    .string "conquered every known realm!\p"
    .string "But there's just one left.\p"
    .string "I heard if you go north from Etty,\n"
    .string "you'll find a gate.\p"
    .string "There's a very strong guard.\n"
    .string "He's notorious for destroying\l"
    .string "anyone who trespasses to do harm.\p"
    .string "I don't think he lets anyone\n"
    .string "through. That realm is very,\l"
    .string "very dangerous.\p"
    .string "You can try, but I doubt\n"
    .string "you'll get through.$"

@ Persist disbanding separately from the old one-time jump flag. Players
@ who already saw the old greeting can still see this new farewell.
Etty_ForceWelcomeVisibility:
    clearflag FLAG_FORCE_WELCOME_WORKERS_AWAY
    goto_if_unset FLAG_LEE_DEFEATED, Etty_ForceWelcomeHide
    goto_if_set FLAG_FORCE_WELCOME_FINISHED, Etty_ForceWelcomeHide
    setflag FLAG_FORCE_WELCOME_WORKERS_AWAY
    setvar VAR_TEMP_2, 0
    clearflag FLAG_FORCE_WELCOME_HIDDEN
    return

Etty_ForceWelcomeHide:
    setvar VAR_TEMP_2, 1
    setflag FLAG_FORCE_WELCOME_HIDDEN
    return

Etty_ForceWelcomeOnResume:
    call Etty_ForceWelcomeVisibility
    end

Etty_ForceWelcomeOnFrame:
    setvar VAR_TEMP_0, 1
    getplayerxy VAR_0x8004, VAR_0x8005
    goto_if_lt VAR_0x8004, 5, Etty_ForceWelcomeEnd
    goto_if_gt VAR_0x8004, 8, Etty_ForceWelcomeEnd
    goto_if_eq VAR_0x8005, 10, Etty_ForceWelcomeTrigger
    goto_if_eq VAR_0x8004, 5, Etty_ForceWelcomeEnd
    goto_if_ne VAR_0x8005, 9, Etty_ForceWelcomeEnd

Etty_ForceWelcomeTrigger::
    goto_if_unset FLAG_LEE_DEFEATED, Etty_ForceWelcomeEnd
    goto_if_set FLAG_FORCE_WELCOME_FINISHED, Etty_ForceWelcomeEnd
    lockall
    playse SE_PIN
    applymovement LOCALID_FORCE_WELCOME_NEIGHBOR, Etty_ForceWelcomeJumpUp
    applymovement LOCALID_FORCE_WELCOME_WEM, Etty_ForceWelcomeJumpLeft
    applymovement LOCALID_FORCE_WELCOME_GIRL, Etty_ForceWelcomeJumpLeft
    delay 26
    msgbox Etty_ForceWelcomeTogether, MSGBOX_DEFAULT
    closemessage

    @ Mom's steps go to the house; Wem heads south toward the lab.
    @ The other four peel away from the plaza before hiding the extras.
    applymovement LOCALID_FORCE_WELCOME_MOM, Etty_ForceWelcomeMomHome
    applymovement LOCALID_FORCE_WELCOME_NEIGHBOR, Etty_ForceWelcomeNeighborHome
    applymovement LOCALID_FORCE_WELCOME_WEM, Etty_ForceWelcomeWemLab
    applymovement LOCALID_FORCE_WELCOME_GIRL, Etty_ForceWelcomeGirlTown
    applymovement LOCALID_FORCE_WELCOME_BOY, Etty_ForceWelcomeBoyTown
    applymovement LOCALID_FORCE_WELCOME_SAILOR, Etty_ForceWelcomeSailorDock
    waitmovement LOCALID_FORCE_WELCOME_MOM
    removeobject LOCALID_FORCE_WELCOME_MOM
    waitmovement LOCALID_FORCE_WELCOME_WEM
    removeobject LOCALID_FORCE_WELCOME_WEM
    waitmovement LOCALID_FORCE_WELCOME_NEIGHBOR
    waitmovement LOCALID_FORCE_WELCOME_GIRL
    waitmovement LOCALID_FORCE_WELCOME_BOY
    waitmovement LOCALID_FORCE_WELCOME_SAILOR
    removeobject LOCALID_FORCE_WELCOME_NEIGHBOR
    removeobject LOCALID_FORCE_WELCOME_GIRL
    removeobject LOCALID_FORCE_WELCOME_BOY
    removeobject LOCALID_FORCE_WELCOME_SAILOR
    setflag FLAG_FORCE_WELCOME_SEEN
    setflag FLAG_FORCE_WELCOME_FINISHED
    setvar VAR_TEMP_2, 1
    setflag FLAG_FORCE_WELCOME_HIDDEN
    clearflag FLAG_FORCE_WELCOME_WORKERS_AWAY
    releaseall
Etty_ForceWelcomeEnd:
    end

Etty_ForceWelcomeTogether:
    .string "WELL DONE {PLAYER}\n"
    .string "WE KNEW WE COULD COUNT ON YOU {COLOR RED}{EMOJI_HEART}{EMOJI_HEART}$"

Etty_ForceWelcomeMomHome:
    walk_right
    walk_right
    walk_up
    step_end

Etty_ForceWelcomeNeighborHome:
    walk_left
    walk_left
    walk_left
    walk_left
    walk_left
    step_end

Etty_ForceWelcomeWemLab:
    walk_down
    walk_left
    walk_down
    walk_down
    .byte MOVEMENT_ACTION_WALK_NORMAL_DIAGONAL_DOWN_RIGHT @ Past the mayor, not through him.
    walk_down
    walk_down
    walk_down
    walk_down
    walk_left
    walk_left
    walk_left
    walk_up
    step_end

Etty_ForceWelcomeGirlTown:
    walk_right
    walk_right
    walk_right
    walk_right
    walk_right
    step_end

Etty_ForceWelcomeBoyTown:
    walk_up
    walk_up
    walk_up
    walk_right
    walk_right
    walk_right
    step_end

Etty_ForceWelcomeSailorDock:
    walk_down
    walk_right
    walk_right
    walk_right
    walk_right
    walk_right
    walk_right
    walk_right
    walk_right
    walk_right
    walk_right
    step_end

Etty_ForceWelcomeJumpUp:
    jump_in_place_up
    step_end

Etty_ForceWelcomeJumpLeft:
    jump_in_place_left
    step_end

Etty_ForceWelcome_MOM::
    lock
    faceplayer
    msgbox Etty_ForceWelcomeText_MOM, MSGBOX_DEFAULT
    release
    end

Etty_ForceWelcomeText_MOM:
    .string "Mom: Welcome home, {PLAYER}!\nI knew you could do it!$"

Etty_ForceWelcome_NEIGHBOR::
    lock
    faceplayer
    msgbox Etty_ForceWelcomeText_NEIGHBOR, MSGBOX_DEFAULT
    release
    end

Etty_ForceWelcomeText_NEIGHBOR:
    .string "You stopped Lee, {PLAYER}!\nEtty is proud of you.$"

Etty_ForceWelcome_WEM::
    lock
    faceplayer
    msgbox Etty_ForceWelcomeText_WEM, MSGBOX_DEFAULT
    release
    end

Etty_ForceWelcomeText_WEM:
    .string "Prof. Wem: Incredible work,\n{PLAYER}. All ten Forces!$"

Etty_ForceWelcome_GIRL::
    lock
    faceplayer
    msgbox Etty_ForceWelcomeText_GIRL, MSGBOX_DEFAULT
    release
    end

Etty_ForceWelcomeText_GIRL:
    .string "Thank you, {PLAYER}!\nYou're our hero!$"

Etty_ForceWelcome_BOY::
    lock
    faceplayer
    msgbox Etty_ForceWelcomeText_BOY, MSGBOX_DEFAULT
    release
    end

Etty_ForceWelcomeText_BOY:
    .string "That's {PLAYER}!\nEtty's very own champion!$"

Etty_ForceWelcome_SAILOR::
    lock
    faceplayer
    msgbox Etty_ForceWelcomeText_SAILOR, MSGBOX_DEFAULT
    release
    end

Etty_ForceWelcomeText_SAILOR:
    .string "Three cheers for {PLAYER}!\nWord of what you did has reached\levery last dock.$"
