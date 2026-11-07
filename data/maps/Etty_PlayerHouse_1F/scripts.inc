Etty_PlayerHouse_1F_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, Etty_PlayerHouse_1F_OnTransition
	.byte 0

@ Etty is the player's hometown. Never white out into the original Littleroot map.
Etty_PlayerHouse_1F_OnTransition:
	setrespawn HEAL_LOCATION_ETTY_PLAYER_HOUSE_2F
	@ After the TOWN MAP gift, Mom stays at the kitchen counter on re-entry.
	goto_if_ge VAR_LITTLEROOT_INTRO_STATE, 8, Etty_PlayerHouse_1F_MomAtKitchen
	end

Etty_PlayerHouse_1F_MomAtKitchen:
	setobjectxyperm LOCALID_ETTY_MOM, 2, 3
	setobjectmovementtype LOCALID_ETTY_MOM, MOVEMENT_TYPE_FACE_UP
	end

@ Opening: Mom gives the Town Map once. Chicken quest stages will be
@ connected to a separate quest flag/variable when the guard map exists.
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
	.string "This chicken I'm cooking?\n"
	.string "It smells sooooo good!$"

@ Future quest dialogue (not activated until guard + chicken state exist).
Etty_PlayerHouse_1F_Text_MomChickenReady:
	.string "{PLAYER}! Just in time!\n"
	.string "I cooked a DELICIOUS\n"
	.string "chicken drumstick!$"

Etty_PlayerHouse_1F_Text_MomChickenAfter:
	.string "Hope you enjoyed that chicken!$"
