Etty_PlayerHouse_1F_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, Etty_PlayerHouse_1F_OnTransition
	.byte 0

@ Etty is the player's hometown. Never white out into the original Littleroot map.
Etty_PlayerHouse_1F_OnTransition:
	setrespawn HEAL_LOCATION_ETTY_PLAYER_HOUSE_2F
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
	giveitem ITEM_TOWN_MAP, 1
	setvar VAR_LITTLEROOT_INTRO_STATE, 8
	msgbox Etty_PlayerHouse_1F_Text_MomStaySafe, MSGBOX_DEFAULT
	release
	end

Etty_PlayerHouse_1F_EventScript_MomRepeat::
	msgbox Etty_PlayerHouse_1F_Text_MomChickenGuard, MSGBOX_DEFAULT
	release
	end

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

Etty_PlayerHouse_1F_Text_MomChickenCooking:
	.string "This chicken I'm cooking?\\n"
	.string "It smells sooooo good!$"

@ Future quest dialogue (not activated until guard + chicken state exist).
Etty_PlayerHouse_1F_Text_MomChickenReady:
	.string "{PLAYER}! Just in time!\\n"
	.string "I cooked a DELICIOUS\\n"
	.string "chicken drumstick!$"

Etty_PlayerHouse_1F_Text_MomChickenAfter:
	.string "Hope you enjoyed that chicken!$"

@ Repeat dialogue for the upcoming hungry-guard chicken quest.
@ The handoff is not active until the guard, quest item, and state are wired.
Etty_PlayerHouse_1F_Text_MomChickenGuard:
	.string "I heard the guard is hungry!\p"
	.string "I'm cooking some chicken for\n"
	.string "him. Come back soon!$"
