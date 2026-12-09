Etty_PlayerHouse_1F_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, Etty_PlayerHouse_1F_OnTransition
	map_script MAP_SCRIPT_ON_RESUME, Etty_PlayerHouse_1F_MomOnResume
	map_script MAP_SCRIPT_ON_FRAME_TABLE, Etty_PlayerHouse_1F_OnFrame
	.byte 0

Etty_PlayerHouse_1F_OnFrame:
	map_script_2 VAR_TEMP_1, 1, Etty_PlayerHouse_1F_MomApproaches
	.2byte 0

@ Etty is the player's hometown. Never white out into the original Littleroot map.
Etty_PlayerHouse_1F_OnTransition:
	setrespawn HEAL_LOCATION_ETTY_PLAYER_HOUSE_2F
	call Etty_PlayerHouse_1F_MomVisibility
	goto_if_set FLAG_LEE_DEFEATED, Etty_PlayerHouse_1F_TransitionDone
	@ After the TOWN MAP gift, Mom stays at the kitchen counter on re-entry.
	goto_if_ge VAR_LITTLEROOT_INTRO_STATE, 8, Etty_PlayerHouse_1F_MomAtKitchen
	end

Etty_PlayerHouse_1F_MomAtKitchen:
	setobjectxyperm LOCALID_ETTY_MOM, 2, 3
	setobjectmovementtype LOCALID_ETTY_MOM, MOVEMENT_TYPE_FACE_UP
	goto_if_unset FLAG_ETERNAL_GATE_HUNGRY, Etty_PlayerHouse_1F_TransitionDone
	goto_if_set FLAG_ETERNAL_GATE_OPEN, Etty_PlayerHouse_1F_TransitionDone
	goto_if_set FLAG_ETERNAL_CHICKEN_RECEIVED, Etty_PlayerHouse_1F_TransitionDone
	specialvar VAR_RESULT, EternalDesertMomEnteredFromEtty
	goto_if_eq VAR_RESULT, FALSE, Etty_PlayerHouse_1F_TransitionDone
	setvar VAR_TEMP_1, 1
Etty_PlayerHouse_1F_TransitionDone:
	end

Etty_PlayerHouse_1F_MomOnResume:
	call Etty_PlayerHouse_1F_MomVisibility
	end

Etty_PlayerHouse_1F_MomVisibility:
	setflag FLAG_HIDE_ETTY_MOM_SEATED
	clearflag FLAG_HIDE_ETTY_MOM_STANDING
	goto_if_unset FLAG_LEE_DEFEATED, Etty_PlayerHouse_1F_MomVisibleDone
	setflag FLAG_HIDE_ETTY_MOM_STANDING
	goto_if_unset FLAG_FORCE_WELCOME_FINISHED, Etty_PlayerHouse_1F_MomVisibleDone
	clearflag FLAG_HIDE_ETTY_MOM_SEATED
Etty_PlayerHouse_1F_MomVisibleDone:
	return

Etty_PlayerHouse_1F_SeatedMom::
	lock
	msgbox Etty_PlayerHouse_1F_Text_SeatedMom, MSGBOX_DEFAULT
	release
	end

Etty_PlayerHouse_1F_Text_SeatedMom:
	.string "MOM: Welcome home, {PLAYER}!\n"
	.string "Come and sit with me a while.$"

@ Opening: Mom gives the Town Map once. The gate guard unlocks the chicken later.
Etty_PlayerHouse_1F_EventScript_Mom::
	lock
	faceplayer
	goto_if_ge VAR_LITTLEROOT_INTRO_STATE, 8, Etty_PlayerHouse_1F_EventScript_MomRepeat
	checkplayergender
	goto_if_eq VAR_RESULT, MALE, Etty_PlayerHouse_1F_EventScript_MomSon
	msgbox Etty_PlayerHouse_1F_Text_MomDaughter, MSGBOX_DEFAULT
	goto Etty_PlayerHouse_1F_EventScript_MomGiveMap

Etty_PlayerHouse_1F_EventScript_MomSon::
	msgbox Etty_PlayerHouse_1F_Text_MomSon, MSGBOX_DEFAULT

Etty_PlayerHouse_1F_EventScript_MomGiveMap::
	@ Do not consume the one-time Town Map gift if the Key Items pocket is full.
	@ additem avoids Emerald's musical item-obtained fanfare.
	additem ITEM_TOWN_MAP, 1
	goto_if_eq VAR_RESULT, FALSE, Etty_PlayerHouse_1F_EventScript_MomBagFull
	playse SE_SUCCESS
	msgbox Etty_PlayerHouse_1F_Text_MomReceivedMap, MSGBOX_DEFAULT
	setvar VAR_LITTLEROOT_INTRO_STATE, 8
	msgbox Etty_PlayerHouse_1F_Text_MomStaySafe, MSGBOX_DEFAULT
	@ A player speaking from Mom's LEFT stands on (1,6). Avoid walking
	@ into the player: take the north-first path instead of the left-first path.
	@ Both routes avoid the solid TV at (2,4) and reach the approved (2,3).
	specialvar VAR_RESULT, GetPlayerFacingDirection
	goto_if_eq VAR_RESULT, DIR_EAST, Etty_PlayerHouse_1F_MomWalkNorthFirst
	applymovement LOCALID_ETTY_MOM, Etty_PlayerHouse_1F_MomWalkToKitchen
	goto Etty_PlayerHouse_1F_MomWalkFinish

Etty_PlayerHouse_1F_MomWalkNorthFirst:
	applymovement LOCALID_ETTY_MOM, Etty_PlayerHouse_1F_MomWalkToKitchenNorthFirst

Etty_PlayerHouse_1F_MomWalkFinish:
	waitmovement 0
	setobjectxyperm LOCALID_ETTY_MOM, 2, 3
	setobjectmovementtype LOCALID_ETTY_MOM, MOVEMENT_TYPE_FACE_UP
	release
	end

Etty_PlayerHouse_1F_EventScript_MomBagFull::
	msgbox Etty_PlayerHouse_1F_Text_MomBagFull, MSGBOX_DEFAULT
	release
	end

Etty_PlayerHouse_1F_EventScript_MomRepeat::
	goto_if_set FLAG_ETERNAL_GATE_OPEN, Etty_PlayerHouse_1F_MomAfterChicken
	goto_if_set FLAG_ETERNAL_CHICKEN_RECEIVED, Etty_PlayerHouse_1F_MomAfterChicken
	goto_if_set FLAG_ETERNAL_GATE_HUNGRY, Etty_PlayerHouse_1F_MomGiveChicken
	msgbox Etty_PlayerHouse_1F_Text_MomChickenCooking, MSGBOX_DEFAULT
	release
	end

Etty_PlayerHouse_1F_MomWalkToKitchen:
	walk_left
	walk_up
	walk_up
	walk_up
	walk_right
	face_up
	step_end

Etty_PlayerHouse_1F_MomWalkToKitchenNorthFirst:
	walk_up
	walk_left
	walk_up
	walk_up
	walk_right
	face_up
	step_end

Etty_PlayerHouse_1F_Text_MomSon:
	.string "Awww, I can't believe my son\n"
	.string "is getting his first ROBOMON!\p"
	.string "Take this, {PLAYER}! It'll help\n"
	.string "you become the ultimate\p"
	.string "ROBOMON Trainer!$"

Etty_PlayerHouse_1F_Text_MomDaughter:
	.string "Awww, my daughter is getting\n"
	.string "her first ROBOMON!\p"
	.string "Take this, {PLAYER}! It'll help\n"
	.string "you become the ultimate\p"
	.string "ROBOMON Trainer!$"

Etty_PlayerHouse_1F_Text_MomStaySafe:
	.string "Stay safe, {PLAYER}!$"

Etty_PlayerHouse_1F_Text_MomReceivedMap:
	.string "MOM gave you the TOWN MAP!$"

Etty_PlayerHouse_1F_Text_MomBagFull:
	.string "Your BAG is full! Come back\n"
	.string "when you've made room.$"

Etty_PlayerHouse_1F_Text_MomChickenCooking:
	.string "This chicken will take long\n"
	.string "to cook…$"

Etty_PlayerHouse_1F_MomApproaches:
	lockall
	setvar VAR_TEMP_1, 0
	getplayerxy VAR_0x8004, VAR_0x8005
	applywaitmovement LOCALID_ETTY_MOM, Etty_PlayerHouse_1F_MomWalkFromKitchen
	goto_if_eq VAR_0x8004, 9, Etty_PlayerHouse_1F_MomStandEast
	goto_if_eq VAR_0x8005, 7, Etty_PlayerHouse_1F_MomFaceEast
	applywaitmovement LOCALID_ETTY_MOM, Etty_PlayerHouse_1F_MomStandAtEight
	goto Etty_PlayerHouse_1F_MomGiveChicken
Etty_PlayerHouse_1F_MomStandEast:
	applywaitmovement LOCALID_ETTY_MOM, Etty_PlayerHouse_1F_MomStandAtEight
	goto_if_eq VAR_0x8005, 7, Etty_PlayerHouse_1F_MomFaceEast
	applywaitmovement LOCALID_ETTY_MOM, Etty_PlayerHouse_1F_MomStandAtEight
	goto Etty_PlayerHouse_1F_MomGiveChicken
Etty_PlayerHouse_1F_MomFaceEast:
	applywaitmovement LOCALID_ETTY_MOM, Etty_PlayerHouse_1F_MomFaceRight
Etty_PlayerHouse_1F_MomGiveChicken:
	additem ITEM_CHICKEN, 1
	goto_if_eq VAR_RESULT, FALSE, Etty_PlayerHouse_1F_EventScript_MomBagFull
	setflag FLAG_ETERNAL_CHICKEN_RECEIVED
	msgbox Etty_PlayerHouse_1F_Text_MomChickenReady, MSGBOX_DEFAULT
	playse SE_SUCCESS
	msgbox Etty_PlayerHouse_1F_Text_MomChickenObtained, MSGBOX_DEFAULT
	msgbox Etty_PlayerHouse_1F_Text_PlayerThankYou, MSGBOX_DEFAULT
	releaseall
	end

Etty_PlayerHouse_1F_MomAfterChicken:
	msgbox Etty_PlayerHouse_1F_Text_MomChickenAfter, MSGBOX_DEFAULT
	release
	end

Etty_PlayerHouse_1F_MomWalkFromKitchen:
	walk_right
	walk_right
	walk_right
	walk_right
	walk_right
	walk_down
	walk_down
	walk_down
	walk_down
	step_end

Etty_PlayerHouse_1F_MomStandAtEight:
	walk_right
	face_down
	step_end

Etty_PlayerHouse_1F_MomFaceRight:
	face_right
	step_end

Etty_PlayerHouse_1F_Text_MomChickenReady:
	.string "Hey, just in time.\n"
	.string "I cooked this chicken for you.$"

Etty_PlayerHouse_1F_Text_MomChickenObtained:
	.string "{PLAYER} received the CHICKEN!$"

Etty_PlayerHouse_1F_Text_PlayerThankYou:
	.string "{PLAYER}: Thank you!$"

Etty_PlayerHouse_1F_Text_MomChickenAfter:
	.string "Hope you enjoyed that chicken!$"
