Etty_Rouse_2F_MapScripts::
	.byte 0

Rouse_GameConsole::
    lockall
    msgbox Rouse_GameConsole_Text, MSGBOX_YESNO
    goto_if_eq VAR_RESULT, 0, Rouse_GameConsole_Leave
    msgbox Rouse_GameConsole_ApproachText, MSGBOX_DEFAULT
    releaseall
    end

Rouse_GameConsole_Leave:
    msgbox Rouse_GameConsole_LeaveText, MSGBOX_DEFAULT
    releaseall
    end

Rouse_MasterBedroom::
	msgbox Rouse_MasterBedroom_Text, MSGBOX_DEFAULT
	end

Rouse_ChildrensBedroom::
	msgbox Rouse_ChildrensBedroom_Text, MSGBOX_DEFAULT
	end

Rouse_GameConsole_Text:
	.string "A gaming console!\p"
	.string "THE CONTROLLER seems alive...\p"
	.string "It is watching you!$"

Rouse_MasterBedroom_Text:
	.string "This is the master bedroom.$"

Rouse_ChildrensBedroom_Text:
	.string "Two beds: grey and red,\n"
	.string "yellow and orange.$"

Rouse_StairsDown::
    warp MAP_ETTY_ROUSE_1F, 8, 3
    waitstate
    end
