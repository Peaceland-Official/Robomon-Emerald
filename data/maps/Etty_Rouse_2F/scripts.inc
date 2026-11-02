Etty_Rouse_2F_MapScripts::
	.byte 0

Rouse_GameConsole::
    lockall
    msgbox Rouse_ControllerInspectText, MSGBOX_DEFAULT
    msgbox Rouse_GameConsole_Text, MSGBOX_YESNO
    goto_if_eq VAR_RESULT, NO, Rouse_GameConsole_Leave
    msgbox Rouse_GameConsole_ApproachText, MSGBOX_DEFAULT
    getpartysize
    goto_if_eq VAR_RESULT, 0, Rouse_GameConsole_NoRobomon
    msgbox Rouse_GameConsole_ChallengeText, MSGBOX_DEFAULT
    @ The battle is intentionally gated until THE CONTROLLER's approved
    @ species and graphics are installed. Never spawn a placeholder Pokemon.
    msgbox Rouse_GameConsole_NotReadyText, MSGBOX_DEFAULT
    releaseall
    end

Rouse_GameConsole_NoRobomon:
    msgbox Rouse_GameConsole_NoRobomonText, MSGBOX_DEFAULT
    releaseall
    end

Rouse_GameConsole_Leave:
    msgbox Rouse_GameConsole_LeaveText, MSGBOX_DEFAULT
    releaseall
    end

Rouse_MasterBedroom::
	msgbox Rouse_MasterBedroom_Text, MSGBOX_SIGN
	end

Rouse_ChildrensBedroom::
	msgbox Rouse_ChildrensBedroom_Text, MSGBOX_SIGN
	end

Rouse_ControllerInspectText:
    .string "There is a controller on\n"
    .string "the table.\p"
    .string "It seems to be alive.$"

Rouse_GameConsole_Text:
    .string "A gaming console is glowing...\p"
    .string "Investigate THE CONTROLLER?$"

Rouse_GameConsole_ApproachText:
    .string "THE CONTROLLER crackles with\n"
    .string "dark electricity!\p"
    .string "It watches your every move...$"

Rouse_GameConsole_ChallengeText:
    .string "THE CONTROLLER challenges you!$"

Rouse_GameConsole_NotReadyText:
    .string "THE CONTROLLER is charging up...\\n"
    .string "It isn't ready to battle yet.$"

Rouse_GameConsole_NoRobomonText:
    .string "THE CONTROLLER needs a ROBOMON\n"
    .string "to challenge! Come back later.$"

Rouse_GameConsole_LeaveText:
    .string "You leave the strange console\n"
    .string "alone for now.$"

Rouse_MasterBedroom_Text:
	.string "This is the master bedroom.$"

Rouse_ChildrensBedroom_Text:
	.string "Two beds: grey and red,\n"
	.string "yellow and orange.$"

Rouse_StairsDown::
    warp MAP_ETTY_ROUSE_1F, 8, 3
    waitstate
    end
