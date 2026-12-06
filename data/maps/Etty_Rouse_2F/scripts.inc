Etty_Rouse_2F_MapScripts::
    map_script MAP_SCRIPT_ON_TRANSITION, Rouse_LetterTransition
    map_script MAP_SCRIPT_ON_FRAME_TABLE, Rouse_LetterOnFrame
    .byte 0

Rouse_LetterTransition:
    setflag FLAG_HIDE_ROUSE_LETTER_MOM
    setvar VAR_TEMP_1, 0
    goto_if_unset FLAG_KRITTY_LIBERATED, Rouse_LetterTransitionEnd
    goto_if_set FLAG_SKYLANDS_LETTER_RECEIVED, Rouse_LetterTransitionEnd
    setvar VAR_TEMP_1, 1
Rouse_LetterTransitionEnd:
    end

Rouse_LetterOnFrame:
    map_script_2 VAR_TEMP_1, 1, Rouse_GiveSkylandsLetter
    .2byte 0

Rouse_GiveSkylandsLetter:
    lockall
    setvar VAR_TEMP_1, 0
    checkitemspace ITEM_VERY_IMPORTANT_LETTER, 1
    goto_if_eq VAR_RESULT, FALSE, Rouse_LetterBagFull
    clearflag FLAG_HIDE_ROUSE_LETTER_MOM
    addobject LOCALID_ROUSE_LETTER_MOM
    applymovement LOCALID_ROUSE_LETTER_MOM, Rouse_LetterMomApproach
    waitmovement 0
    applymovement LOCALID_PLAYER, Common_Movement_FaceUp
    waitmovement 0
    checkplayergender
    goto_if_eq VAR_RESULT, FEMALE, Rouse_LetterMei
    msgbox Rouse_LetterRikuText, MSGBOX_DEFAULT
    goto Rouse_LetterHandover
Rouse_LetterMei:
    msgbox Rouse_LetterMeiText, MSGBOX_DEFAULT
Rouse_LetterHandover:
    additem ITEM_VERY_IMPORTANT_LETTER, 1
    setflag FLAG_SKYLANDS_LETTER_RECEIVED
    msgbox Rouse_LetterReceivedText, MSGBOX_DEFAULT
    applymovement LOCALID_ROUSE_LETTER_MOM, Rouse_LetterMomDepart
    waitmovement 0
    removeobject LOCALID_ROUSE_LETTER_MOM
    setflag FLAG_HIDE_ROUSE_LETTER_MOM
    releaseall
    end
Rouse_LetterBagFull:
    msgbox Rouse_LetterBagFullText, MSGBOX_DEFAULT
    releaseall
    end

Rouse_LetterMomApproach:
    walk_down
    step_end
Rouse_LetterMomDepart:
    walk_up
    step_end

Rouse_LetterRikuText:
    .string "Mom: Hey! Son, someone gave you\n"
    .string "a letter!$"
Rouse_LetterMeiText:
    .string "Mom: Hey! Sweetie, someone gave\n"
    .string "you a letter!$"
Rouse_LetterReceivedText:
    .string "MOM gave you a Very Important\nLetter!$"
Rouse_LetterBagFullText:
    .string "Your Key Items pocket is full.\pCome back to your room after\nmaking some space.$"

Rouse_GameConsole::
    lockall
    goto_if_set FLAG_ETTY_CONTROLLER_RESOLVED, Rouse_GameConsole_Completed
    msgbox Rouse_ControllerInspectText, MSGBOX_DEFAULT
    msgbox Rouse_GameConsole_Text, MSGBOX_YESNO
    goto_if_eq VAR_RESULT, NO, Rouse_GameConsole_Leave
    msgbox Rouse_GameConsole_ApproachText, MSGBOX_DEFAULT
    getpartysize
    goto_if_eq VAR_RESULT, 0, Rouse_GameConsole_NoRobomon
    msgbox Rouse_GameConsole_ChallengeText, MSGBOX_DEFAULT
    @ Existing saves may still have the original Littleroot whiteout location.
    @ Set the Etty home respawn immediately before this optional battle.
    setrespawn HEAL_LOCATION_ETTY_PLAYER_HOUSE_2F
    setwildbattle SPECIES_THE_CONTROLLER, 30
    dowildbattle
    specialvar VAR_RESULT, GetBattleOutcome
    goto_if_eq VAR_RESULT, B_OUTCOME_WON, Rouse_GameConsole_Resolved
    goto_if_eq VAR_RESULT, B_OUTCOME_CAUGHT, Rouse_GameConsole_Resolved
    @ Running away or teleporting leaves the encounter available.
    releaseall
    end

Rouse_GameConsole_Resolved:
    setflag FLAG_ETTY_CONTROLLER_RESOLVED
    msgbox Rouse_GameConsole_ResolvedText, MSGBOX_DEFAULT
    releaseall
    end

Rouse_GameConsole_Completed:
    msgbox Rouse_GameConsole_CompletedText, MSGBOX_DEFAULT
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
    .string "THE\n"
    .string "CONTROLLER challenges you!$"

Rouse_GameConsole_ResolvedText:
    .string "The gaming console falls silent.$"

Rouse_GameConsole_CompletedText:
    .string "The gaming console is quiet.\n"
    .string "THE CONTROLLER is gone.$"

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
