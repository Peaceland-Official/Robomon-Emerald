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
	goto_if_unset FLAG_CHIBI_LIBERATED, Rouse_Lily_Normal
	goto_if_set FLAG_UNUSED_0x8E3, Rouse_Lily_Normal
	lockall
	getpartysize
	goto_if_eq VAR_RESULT, 0, Rouse_Lily_Release
	msgbox Rouse_Lily_Challenge, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, Rouse_Lily_Release
	setrespawn HEAL_LOCATION_ETTY_PLAYER_HOUSE_2F
	setwildbattle SPECIES_LILY, 45
	dowildbattle
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_ne VAR_RESULT, B_OUTCOME_CAUGHT, Rouse_Lily_Release
	setflag FLAG_UNUSED_0x8E3
Rouse_Lily_Release:
	releaseall
	end
Rouse_Lily_Normal:
	msgbox Rouse_LivingRoom_Text, MSGBOX_SIGN
	end

Rouse_Dining::
	msgbox Rouse_Dining_Text, MSGBOX_SIGN
	end

Rouse_Kitchen::
	goto_if_unset FLAG_CHIBI_LIBERATED, Rouse_Ritty_Normal
	goto_if_set FLAG_UNUSED_0x8E6, Rouse_Ritty_Normal
	lockall
	getpartysize
	goto_if_eq VAR_RESULT, 0, Rouse_Ritty_Release
	msgbox Rouse_Ritty_Challenge, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, Rouse_Ritty_Release
	setrespawn HEAL_LOCATION_ETTY_PLAYER_HOUSE_2F
	setwildbattle SPECIES_RITTY, 45
	dowildbattle
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_ne VAR_RESULT, B_OUTCOME_CAUGHT, Rouse_Ritty_Release
	setflag FLAG_UNUSED_0x8E6
Rouse_Ritty_Release:
	releaseall
	end
Rouse_Ritty_Normal:
	msgbox Rouse_Kitchen_Text, MSGBOX_SIGN
	end

Rouse_Painting::
	goto_if_unset FLAG_CHIBI_LIBERATED, Rouse_Riot_Normal
	goto_if_set FLAG_UNUSED_0x8E5, Rouse_Riot_Normal
	lockall
	getpartysize
	goto_if_eq VAR_RESULT, 0, Rouse_Riot_Release
	msgbox Rouse_Riot_Challenge, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, Rouse_Riot_Release
	setrespawn HEAL_LOCATION_ETTY_PLAYER_HOUSE_2F
	setwildbattle SPECIES_MAD_SCIENTIST, 45
	dowildbattle
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_ne VAR_RESULT, B_OUTCOME_CAUGHT, Rouse_Riot_Release
	setflag FLAG_UNUSED_0x8E5
Rouse_Riot_Release:
	releaseall
	end
Rouse_Riot_Normal:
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

Rouse_Lily_Challenge:
	.string "LILY is here! Challenge LILY?$"

Rouse_Riot_Challenge:
	.string "RIOT is here! Challenge RIOT?$"

Rouse_Ritty_Challenge:
	.string "RITTY is here! Challenge RITTY?$"
