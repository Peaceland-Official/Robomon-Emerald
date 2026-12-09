LeeThrone_MapScripts::
    map_script MAP_SCRIPT_ON_TRANSITION, LeeThrone_SetAppearance
    map_script MAP_SCRIPT_ON_FRAME_TABLE, LeeThrone_OnFrame
    .byte 0

LeeThrone_SetAppearance:
    setflag FLAG_HIDE_LEE_REVEALED
    setflag FLAG_HIDE_LEE_JADEN
    goto_if_set FLAG_LEE_DEFEATED, LeeThrone_TransitionDone
    goto_if_set FLAG_LEE_RETRY, LeeThrone_ShowLee
    clearflag FLAG_HIDE_LEE_JADEN
    end
LeeThrone_ShowLee:
    clearflag FLAG_HIDE_LEE_REVEALED
LeeThrone_TransitionDone:
    end

LeeThrone_OnFrame:
    map_script_2 VAR_TEMP_0, 0, LeeThrone_Reveal
    .2byte 0

LeeThrone_Reveal:
    setvar VAR_TEMP_0, 1
    goto_if_set FLAG_LEE_DEFEATED, LeeThrone_TransitionDone
    lockall
    goto_if_set FLAG_LEE_RETRY, LeeThrone_Retry
    special ResetLeeBattle
    applywaitmovement LOCALID_PLAYER, LeeThrone_Approach
    msgbox LeeThrone_BetrayalText, MSGBOX_DEFAULT
    msgbox LeeThrone_PlayerText, MSGBOX_DEFAULT
    closemessage
    setflag FLAG_HIDE_LEE_JADEN
    removeobject LOCALID_LEE_JADEN
    clearflag FLAG_HIDE_LEE_REVEALED
    addobject LOCALID_LEE_REVEALED
    delay 16
    applywaitmovement LOCALID_LEE_REVEALED, LeeThrone_Turn
    msgbox LeeThrone_IdentityText, MSGBOX_DEFAULT
    goto LeeThrone_Battle
LeeThrone_Retry:
    clearflag FLAG_LEE_RETRY
    applymovement LOCALID_LEE_REVEALED, LeeThrone_Turn
    applywaitmovement LOCALID_PLAYER, LeeThrone_FaceNorth
    msgbox LeeThrone_RetryText, MSGBOX_DEFAULT
LeeThrone_Battle:
    closemessage
    setvar VAR_LAST_TALKED, LOCALID_LEE_REVEALED
    trainerbattle_single TRAINER_TRAITOR_LEE, LeeThrone_ChallengeText, LeeThrone_BattleEndText, LeeThrone_Result, NO_MUSIC
    end

LeeThrone_Result:
    lockall
    specialvar VAR_RESULT, GetBattleOutcome
    goto_if_ne VAR_RESULT, B_OUTCOME_WON, LeeThrone_Loss
    setflag FLAG_LEE_DEFEATED
    special ResetLeeBattle
    msgbox LeeThrone_VictoryText, MSGBOX_DEFAULT
    call LeeThrone_ClaimCharm
    msgbox LeeThrone_ThreatText, MSGBOX_DEFAULT
    closemessage
    applywaitmovement LOCALID_LEE_REVEALED, LeeThrone_Leave
    removeobject LOCALID_LEE_REVEALED
    setflag FLAG_HIDE_LEE_REVEALED
    msgbox LeeThrone_RanAwayText, MSGBOX_DEFAULT
    closemessage
    fadescreen FADE_TO_BLACK
    delay 20
    fadescreen FADE_FROM_BLACK
    goto LeeThrone_ClaimAfterVictory

LeeThrone_ClaimAfterVictory::
    lockall
    goto_if_unset FLAG_LEE_DEFEATED, ForceStadium_Release
    goto_if_set FLAG_FORCE_TIME_RIFT_OPEN, LeeThrone_GoHome
    goto_if_set FLAG_FORCE_FINALE_GOT_CHARM, LeeThrone_RevealRift
    call LeeThrone_ClaimCharm
    goto_if_unset FLAG_FORCE_FINALE_GOT_CHARM, ForceStadium_Release
LeeThrone_RevealRift:
    msgbox LeeThrone_ForceRiftText, MSGBOX_DEFAULT
    setflag FLAG_FORCE_TIME_RIFT_OPEN
LeeThrone_GoHome:
    msgbox LeeThrone_TravelText, MSGBOX_YESNO
    goto_if_ne VAR_RESULT, YES, ForceStadium_Release
    closemessage
    warp MAP_LITTLEROOT_TOWN_PROFESSOR_BIRCHS_LAB, 9, 2
    waitstate
    end

LeeThrone_ClaimCharm:
    goto_if_set FLAG_FORCE_FINALE_GOT_CHARM, LeeThrone_ClaimDone
    checkitem ITEM_SHINY_CHARM, 1
    goto_if_eq VAR_RESULT, TRUE, LeeThrone_CharmOwned
    additem ITEM_SHINY_CHARM, 1
    goto_if_eq VAR_RESULT, FALSE, LeeThrone_BagFull
    playse SE_SUCCESS
    msgbox LeeThrone_CharmText, MSGBOX_DEFAULT
LeeThrone_CharmOwned:
    setflag FLAG_FORCE_FINALE_GOT_CHARM
LeeThrone_ClaimDone:
    return

LeeThrone_BagFull:
    msgbox LeeThrone_BagFullText, MSGBOX_DEFAULT
    return

LeeThrone_Loss:
    closemessage
    warp MAP_LEE_BLACKOUT, 7, 4
    waitstate
    end

LeeThrone_ReturnToEntrance::
    lockall
    warp MAP_LEE_CASTLE_ENTRANCE, 4, 5
    waitstate
    end

LeeThrone_Approach:
    walk_up
    walk_up
    walk_up
    LeeThrone_FaceNorth:
    face_up
    step_end
LeeThrone_Turn:
    face_down
    step_end
LeeThrone_Leave:
    walk_fast_right
    walk_fast_right
    walk_fast_right
    walk_fast_right
    walk_fast_right
    walk_fast_down
    walk_fast_down
    walk_fast_down
    walk_fast_right
    step_end

LeeThrone_BetrayalText:
    .string "Jaden: I can't believe you\n"
    .string "actually did it.. got every force..\p"
    .string "your gullibility was perfect for\n"
    .string "my plan. Now you'll be handing\l"
    .string "those over to me.$"
LeeThrone_PlayerText:
    .string "{PLAYER}: What? What do you\n"
    .string "mean, Jaden?$"
LeeThrone_IdentityText:
    .string "???: There never was a Jaden -\n"
    .string "there was only ever… LEE!$"
LeeThrone_ChallengeText:
    .string "$"
LeeThrone_BattleEndText:
    .string "What? No?!$"
LeeThrone_RetryText:
    .string "Lee: ARGH YOU NEVER FALL,\n"
    .string "DO YOU?!$"
LeeThrone_VictoryText:
    .string "Lee: What? No?! How is this\n"
    .string "possible! I've never been beat!\p"
    .string "How could I lose to - a simple\n"
    .string "child! No.. I refuse.\p"
    .string "Fine. Take it.\n"
    .string "My most prized possession.$"
LeeThrone_CharmText:
    .string "Lee gave you a SHINY CHARM!$"
LeeThrone_ThreatText:
    .string "Lee: But mark my wor- my words.\n"
    .string "I will return. And I will\p"
    .string "(coughs) reshape this world\n"
    .string "to how I want it to be$"
LeeThrone_RanAwayText:
    .string "Lee ran away.$"
LeeThrone_ForceRiftText:
    .string "Light: You have done something\n"
    .string "for all realms in need.\p"
    .string "Yet you do not have all ROBOMON.\n"
    .string "We will give you something$"
LeeThrone_TravelText:
    .string "The Forces opened up a Time Rift\n"
    .string "at the back door of Prof. Wem's\l"
    .string "lab!\p"
    .string "Travel there now?$"
LeeThrone_BagFullText:
    .string "Your Key Items pocket is full.\n"
    .string "Make room and check the throne\l"
    .string "to collect your SHINY CHARM.$"
