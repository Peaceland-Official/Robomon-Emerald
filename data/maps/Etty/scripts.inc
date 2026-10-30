Etty_MapScripts::
	map_script MAP_SCRIPT_ON_FRAME_TABLE, Etty_OnFrame
	.byte 0

Etty_OnFrame:
	map_script_2 VAR_LITTLEROOT_INTRO_STATE, 6, Etty_EventScript_WemWelcome
	.2byte 0

Etty_PlayersHouseSign::
    lockall
    msgbox Etty_PlayersHouseSign_Text, MSGBOX_DEFAULT
    releaseall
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
	checkplayergender
	goto_if_eq VAR_RESULT, MALE, Etty_WemRivalMale
	msgbox Etty_WemRivalFemaleText, MSGBOX_DEFAULT
	goto Etty_WemWelcomeDone

Etty_WemRivalMale::
	msgbox Etty_WemRivalMaleText, MSGBOX_DEFAULT

Etty_WemWelcomeDone::
	setvar VAR_LITTLEROOT_INTRO_STATE, 7
	setflag FLAG_HIDE_LITTLEROOT_TOWN_BIRCH
	removeobject LOCALID_ETTY_WEM
	releaseall
	end

Etty_WemApproach:
	face_left
	step_end

Etty_WemWelcomeText:
	.string "PROF. WEM: {PLAYER}!\\n"
	.string "Come with me!$"

Etty_WemHouseText:
	.string "PROF. WEM: This is your new home!\\n"
	.string "Go inside and speak to Mom.\\p"
	.string "Then visit my ROBOMON laboratory.$"

Etty_WemRivalMaleText:
	.string "I need to talk to you and Yuto\\n"
	.string "about something!$"

Etty_WemRivalFemaleText:
	.string "I need to talk to you and Yuna\\n"
	.string "about something!$"
