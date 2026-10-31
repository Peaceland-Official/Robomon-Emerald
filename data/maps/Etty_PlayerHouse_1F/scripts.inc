Etty_PlayerHouse_1F_MapScripts::
	.byte 0

Etty_PlayerHouse_1F_EventScript_Mom::
	lock
	faceplayer
	goto_if_ge VAR_LITTLEROOT_INTRO_STATE, 8, Etty_PlayerHouse_1F_EventScript_MomRepeat
	msgbox Etty_PlayerHouse_1F_Text_MomWelcome, MSGBOX_DEFAULT
	giveitem ITEM_TOWN_MAP, 1
	setvar VAR_LITTLEROOT_INTRO_STATE, 8
	release
	end

Etty_PlayerHouse_1F_EventScript_MomRepeat::
	msgbox Etty_PlayerHouse_1F_Text_MomRepeat, MSGBOX_DEFAULT
	release
	end

Etty_PlayerHouse_1F_Text_MomWelcome:
	.string "MOM: Welcome home, {PLAYER}!\\p"
	.string "PROF. WEM is waiting for you\\n"
	.string "at his laboratory.\\p"
	.string "Take this TOWN MAP with you!$"

Etty_PlayerHouse_1F_Text_MomRepeat:
	.string "MOM: Be safe, {PLAYER}!\\n"
	.string "Visit PROF. WEM's laboratory.$"
