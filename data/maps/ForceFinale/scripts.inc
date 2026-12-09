ForceFinale_MapScripts::
    map_script MAP_SCRIPT_ON_FRAME_TABLE, ForceFinale_OnFrame
    .byte 0

ForceFinale_OnFrame:
    map_script_2 VAR_TEMP_0, 0, ForceFinale_Ceremony
    .2byte 0

@ Catching the final Force sends the player to Jaden, not into the ceremony.
ForceFinale_Offer::
    call ForceFinale_CheckAllCaught
    goto_if_ne VAR_RESULT, TRUE, ForceStadium_Release
    goto_if_set FLAG_LEE_DEFEATED, ForceFinale_AllDone
    closemessage
    fadescreen FADE_TO_BLACK
    delay 20
    goto ForceFinale_LeaveForEtty
ForceFinale_AllDone:
    msgbox ForceStadium_AllCaughtText, MSGBOX_DEFAULT
    goto ForceStadium_Release

@ Use the actual stadium results, not the ceremony or Lee's victory.
ForceFinale_CheckAllCaught::
    goto_if_unset FLAG_FORCE_STADIUM_CAUGHT_LIGHT, ForceFinale_NotAllCaught
    goto_if_unset FLAG_FORCE_STADIUM_CAUGHT_DARKNESS, ForceFinale_NotAllCaught
    goto_if_unset FLAG_FORCE_STADIUM_CAUGHT_NATURE, ForceFinale_NotAllCaught
    goto_if_unset FLAG_FORCE_STADIUM_CAUGHT_TECHNOLOGY, ForceFinale_NotAllCaught
    goto_if_unset FLAG_FORCE_STADIUM_CAUGHT_CHAOS, ForceFinale_NotAllCaught
    goto_if_unset FLAG_FORCE_STADIUM_CAUGHT_PEACE, ForceFinale_NotAllCaught
    goto_if_unset FLAG_FORCE_STADIUM_CAUGHT_CREATION, ForceFinale_NotAllCaught
    goto_if_unset FLAG_FORCE_STADIUM_CAUGHT_DESTRUCTION, ForceFinale_NotAllCaught
    goto_if_unset FLAG_FORCE_STADIUM_CAUGHT_LIFE, ForceFinale_NotAllCaught
    goto_if_unset FLAG_FORCE_STADIUM_CAUGHT_DEATH, ForceFinale_NotAllCaught
    setvar VAR_RESULT, TRUE
    return
ForceFinale_NotAllCaught:
    setvar VAR_RESULT, FALSE
    return

ForceFinale_Enter::
    closemessage
    fadescreen FADE_TO_BLACK
    delay 20
    warp MAP_FORCE_FINALE, 7, 4
    waitstate
    end

ForceFinale_Ceremony:
    setvar VAR_TEMP_0, 1
    lockall
    @ Saves made in the old pre-Lee ceremony can still continue to Jaden.
    goto_if_unset FLAG_LEE_DEFEATED, ForceFinale_LeaveForEtty
    delay 48
    msgbox ForceFinale_LightText, MSGBOX_DEFAULT
    msgbox ForceFinale_NatureText, MSGBOX_DEFAULT
    msgbox LeeThrone_ForceRiftText, MSGBOX_DEFAULT
    setflag FLAG_FORCE_TIME_RIFT_OPEN
    msgbox LeeThrone_TravelText, MSGBOX_YESNO
    goto_if_ne VAR_RESULT, YES, ForceFinale_ReturnToCastle
    closemessage
    warp MAP_WEM_RESEARCH, 9, 3
    waitstate
    end

ForceFinale_ReturnToCastle:
    closemessage
    warp MAP_LEE_THRONE, 6, 7
    waitstate
    end

ForceFinale_LeaveForEtty:
    @ This legacy flag unlocks Jaden's map dialogue, including old saves.
    setflag FLAG_FORCE_FINALE_SEEN
    closemessage
    warp MAP_ETTY, 6, 10
    waitstate
    end

ForceFinale_LightText:
    .string "Light: You are the strongest\n"
    .string "ROBOMON trainer in existence$"

ForceFinale_NatureText:
    .string "Nature: The flowers all bloom\n"
    .string "towards you.$"
