OldaleTown_House1_MapScripts::
	.byte 0

@ Eree's laboratory scene. Eree faces his workbench until approached.
Etty_EreeLab_EventScript_Eree::
	lock
	faceplayer
	msgbox Etty_EreeLab_Text_Confrontation, MSGBOX_DEFAULT
	release
	end

Etty_EreeLab_Text_Confrontation:
	.string "EREE: How did you find my lab?!\p"
	.string "I was working at my table!\p"
	.string "You think you can stop me?\p"
	.string "WATCHEREE! Get ready to battle!$"

Etty_EreeLab_EventScript_Sign::
	msgbox Etty_EreeLab_Text_Sign, MSGBOX_SIGN
	end

Etty_EreeLab_Text_Sign:
	.string "DEFINITELY NOT EREE'S LAIR$"

