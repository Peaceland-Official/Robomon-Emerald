Etty_Rouse_1F_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, Rouse_ResetExitTrigger
	.byte 0

Rouse_ResetExitTrigger::
	setvar VAR_TEMP_0, 0
	end

@ Return to the outdoor tile in front of the Rouse.
Rouse_Exit::
    lockall
    @ Keep player input locked until the warp completes. Releasing before
    @ the warp can leave the walk-on exit trigger in an inconsistent state.
    warp MAP_ETTY, 14, 9
    waitstate
    end

Rouse_LivingRoom::
	msgbox Rouse_LivingRoom_Text, MSGBOX_SIGN
	end

Rouse_Dining::
	msgbox Rouse_Dining_Text, MSGBOX_SIGN
	end

Rouse_Kitchen::
	msgbox Rouse_Kitchen_Text, MSGBOX_SIGN
	end

Rouse_Painting::
	msgbox Rouse_Painting_Text, MSGBOX_SIGN
	end

Rouse_LivingRoom_Text:
	.string "A comfy sofa faces the TV.$"

Rouse_Dining_Text:
	.string "A dining table with chairs.$"

Rouse_Kitchen_Text:
	.string "The kitchen smells delicious!$"

Rouse_Painting_Text:
	.string "A colourful painting area!$"

Rouse_StairsUp::
    warp MAP_ETTY_ROUSE_2F, 7, 2
    waitstate
    end
