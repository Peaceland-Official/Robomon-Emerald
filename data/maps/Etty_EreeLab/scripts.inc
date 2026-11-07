Etty_EreeLab_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, Etty_EreeLab_OnTransition
	.byte 0

Etty_EreeLab_OnTransition::
	@ Exit floor triggers use VAR_TEMP_0 == 0; reset on every entry.
	setvar VAR_TEMP_0, 0
	call_if_unset FLAG_ETTY_EREE_DEFEATED, Etty_EreeLab_HideReward
	call_if_set FLAG_ETTY_EREE_DEFEATED, Etty_EreeLab_ShowReward
	call_if_set FLAG_ETTY_EREE_FIRE_STONE_TAKEN, Etty_EreeLab_HideReward
	end

Etty_EreeLab_HideReward::
	setflag FLAG_ETTY_EREE_REWARD_HIDDEN
	return

Etty_EreeLab_ShowReward::
	clearflag FLAG_ETTY_EREE_REWARD_HIDDEN
	return

@ Eree is working at the table. The normal battle whiteout returns home,
@ because the player's own house is set as the heal location beforehand.
Etty_EreeLab_EventScript_Eree::
	lock
	faceplayer
	checkplayergender
	call_if_eq VAR_RESULT, MALE, Etty_EreeLab_SetHomeMale
	call_if_eq VAR_RESULT, FEMALE, Etty_EreeLab_SetHomeFemale
	trainerbattle_single TRAINER_EREE, Etty_EreeStartBattleText, Etty_EreeDefeatedText, Etty_EreeLab_EventScript_Victory, FALSE
	release
	end

Etty_EreeLab_SetHomeMale::
	setrespawn HEAL_LOCATION_ETTY_PLAYER_HOUSE_2F
	return

Etty_EreeLab_SetHomeFemale::
	setrespawn HEAL_LOCATION_ETTY_PLAYER_HOUSE_2F
	return

Etty_EreeLab_EventScript_Victory::
	lock
	@ If the player approached from Eree's right, flee left instead.
	goto_if_eq VAR_FACING, DIR_WEST, Etty_EreeLab_EventScript_FleeLeft
	applymovement LOCALID_ETTY_EREE, Etty_EreeLab_Movement_FleeRight
	goto Etty_EreeLab_EventScript_FleeDone

Etty_EreeLab_EventScript_FleeLeft::
	applymovement LOCALID_ETTY_EREE, Etty_EreeLab_Movement_FleeLeft

Etty_EreeLab_EventScript_FleeDone::
	waitmovement 0
	setflag FLAG_ETTY_EREE_DEFEATED
	removeobject LOCALID_ETTY_EREE
	clearflag FLAG_ETTY_EREE_REWARD_HIDDEN
	addobject LOCALID_ETTY_EREE_REWARD
	msgbox Etty_EreeDroppedItemText, MSGBOX_DEFAULT
	release
	end

Etty_EreeLab_Movement_FleeRight:
	walk_fast_right
	walk_fast_down
	walk_fast_down
	walk_fast_down
	step_end

Etty_EreeLab_Movement_FleeLeft:
	walk_fast_left
	walk_fast_down
	walk_fast_down
	walk_fast_down
	step_end

@ Eree's Fire Stone is a visible object, not an invisible floor interaction.
@ If the bag is full it stays there; if taken it cannot be duplicated.
Etty_EreeLab_EventScript_FireStone::
	lock
	faceplayer
	msgbox Etty_EreeLab_Text_ShinyObject, MSGBOX_DEFAULT
	@ The Fire Stone is a real inventory reward, without item fanfare music.
	additem ITEM_FIRE_STONE, 1
	goto_if_eq VAR_RESULT, FALSE, Etty_EreeLab_EventScript_BagFull
	setflag FLAG_ETTY_EREE_FIRE_STONE_TAKEN
	setflag FLAG_ETTY_EREE_REWARD_HIDDEN
	removeobject LOCALID_ETTY_EREE_REWARD
	playse SE_SUCCESS
	msgbox Etty_EreeFireStoneText, MSGBOX_DEFAULT
	release
	end

Etty_EreeLab_EventScript_BagFull::
	msgbox Etty_EreeLab_Text_BagFull, MSGBOX_DEFAULT
	release
	end

Etty_EreeLab_EventScript_Workbench::
	msgbox Etty_EreeLab_Text_Experiment, MSGBOX_NPC
	end

Etty_EreeLab_EventScript_Exit::
	lockall
	@ Do not release controls until the automatic exit warp has completed.
	warp MAP_ETTY, 15, 17
	waitstate
	end

Etty_EreeLab_Text_Experiment:
	.string "Eree's strange experiments\n"
	.string "cover this workbench...$"

Etty_EreeLab_Text_ShinyObject:
	.string "Eree dropped a shiny stone!$"

Etty_EreeLab_Text_BagFull:
	.string "Your BAG is full!\n"
	.string "Come back for the FIRE STONE.$"


@ The trapped research staff ask for help before Eree is defeated.
@ After victory they acknowledge being freed, while remaining interactable.
Etty_EreeLab_EventScript_Assistant::
    lock
    faceplayer
    goto_if_set FLAG_ETTY_EREE_DEFEATED, Etty_EreeLab_EventScript_AssistantFreed
    msgbox Etty_EreeLab_Text_Assistant, MSGBOX_DEFAULT
    release
    end

Etty_EreeLab_EventScript_AssistantFreed::
    msgbox Etty_EreeLab_Text_AssistantFreed, MSGBOX_DEFAULT
    release
    end

Etty_EreeLab_EventScript_Technician::
    lock
    faceplayer
    goto_if_set FLAG_ETTY_EREE_DEFEATED, Etty_EreeLab_EventScript_TechnicianFreed
    msgbox Etty_EreeLab_Text_Technician, MSGBOX_DEFAULT
    release
    end

Etty_EreeLab_EventScript_TechnicianFreed::
    msgbox Etty_EreeLab_Text_TechnicianFreed, MSGBOX_DEFAULT
    release
    end

Etty_EreeLab_Text_Assistant:
    .string "Please help us!\n"
    .string "Eree has captured us!$"

Etty_EreeLab_Text_Technician:
    .string "Please help us!\n"
    .string "Eree has captured us!$"

Etty_EreeLab_Text_AssistantFreed:
    .string "Thank you! Eree has fled.\n"
    .string "We're safe now!$"

Etty_EreeLab_Text_TechnicianFreed:
    .string "Eree is gone!\n"
    .string "We can breathe again.$"
