Etty_EreeLab_MapScripts::
	.byte 0

@ Eree faces his workbench until the player confronts him.
@ The normal trainer-battle whiteout returns to the player's house because
@ the home respawn is set immediately before this mandatory battle.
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
	setrespawn HEAL_LOCATION_LITTLEROOT_TOWN_BRENDANS_HOUSE_2F
	return

Etty_EreeLab_SetHomeFemale::
	setrespawn HEAL_LOCATION_LITTLEROOT_TOWN_MAYS_HOUSE_2F
	return

Etty_EreeLab_EventScript_Victory::
	lock
	applymovement LOCALID_ETTY_EREE, Etty_EreeLab_Movement_Flee
	waitmovement 0
	setflag FLAG_ETTY_EREE_DEFEATED
	removeobject LOCALID_ETTY_EREE
	msgbox Etty_EreeDroppedItemText, MSGBOX_DEFAULT
	release
	end

Etty_EreeLab_Movement_Flee:
	walk_fast_right
	walk_fast_down
	walk_fast_down
	walk_fast_down
	step_end

@ The Fire Stone remains on the table until collected, including if the
@ player's bag was full on the first attempt. No duplicate reward.
Etty_EreeLab_EventScript_Workbench::
	lockall
	goto_if_unset FLAG_ETTY_EREE_DEFEATED, Etty_EreeLab_EventScript_BeforeVictory
	goto_if_set FLAG_ETTY_EREE_FIRE_STONE_TAKEN, Etty_EreeLab_EventScript_EmptyTable
	msgbox Etty_EreeLab_Text_ShinyObject, MSGBOX_DEFAULT
	giveitem ITEM_FIRE_STONE
	goto_if_eq VAR_RESULT, FALSE, Etty_EreeLab_EventScript_BagFull
	setflag FLAG_ETTY_EREE_FIRE_STONE_TAKEN
	releaseall
	end

Etty_EreeLab_EventScript_BeforeVictory::
	msgbox Etty_EreeLab_Text_Experiment, MSGBOX_DEFAULT
	releaseall
	end

Etty_EreeLab_EventScript_EmptyTable::
	msgbox Etty_EreeLab_Text_EmptyTable, MSGBOX_DEFAULT
	releaseall
	end

Etty_EreeLab_EventScript_BagFull::
	msgbox Etty_EreeLab_Text_BagFull, MSGBOX_DEFAULT
	releaseall
	end

Etty_EreeLab_EventScript_Exit::
	lockall
	releaseall
	warp MAP_ETTY, 15, 17
	waitstate
	end

Etty_EreeLab_Text_Experiment:
	.string "Eree's strange experiments\n"
	.string "cover this workbench...$"

Etty_EreeLab_Text_ShinyObject:
	.string "Something shiny is lying on\n"
	.string "Eree's workbench!$"

Etty_EreeLab_Text_EmptyTable:
	.string "Eree's workbench is empty.$"

Etty_EreeLab_Text_BagFull:
	.string "Your BAG is full!\n"
	.string "Come back for the FIRE STONE.$"
