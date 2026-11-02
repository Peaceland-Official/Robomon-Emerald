Etty_Factory_MapScripts::
	.byte 0

Etty_Factory_Scientist::
	lock
	faceplayer
	msgbox Etty_Factory_ScientistText, MSGBOX_DEFAULT
	release
	end

Etty_Factory_Machinery::
	msgbox Etty_Factory_MachineryText, MSGBOX_SIGN
	end

Etty_Factory_ScientistText:
	.string "Welcome to the Factory!\\n"
	.string "We're working on Roboboards.$"

Etty_Factory_MachineryText:
	.string "A humming machine is running.$"
