ForceFinale_MapScripts::
    map_script MAP_SCRIPT_ON_FRAME_TABLE, ForceFinale_OnFrame
    .byte 0

ForceFinale_OnFrame:
    map_script_2 VAR_TEMP_0, 0, ForceFinale_Ceremony
    .2byte 0

@ Both Death and the hub can start the ceremony for older completed saves.
ForceFinale_Offer::
    call ForceFinale_CheckAllCaught
    goto_if_ne VAR_RESULT, TRUE, ForceStadium_Release
    goto_if_unset FLAG_FORCE_FINALE_SEEN, ForceFinale_Enter
    goto_if_set FLAG_LEE_DEFEATED, ForceFinale_AllDone
    msgbox ForceFinale_JadenHint, MSGBOX_DEFAULT
    goto ForceStadium_Release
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

ForceFinale_Enter:
    closemessage
    warp MAP_FORCE_FINALE, 7, 4
    waitstate
    end

ForceFinale_Ceremony:
    setvar VAR_TEMP_0, 1
    lockall
    delay 48
    msgbox ForceFinale_LightText, MSGBOX_DEFAULT
    msgbox ForceFinale_NatureText, MSGBOX_DEFAULT
    setflag FLAG_FORCE_FINALE_SEEN
    msgbox ForceFinale_JadenHint, MSGBOX_DEFAULT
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

ForceFinale_JadenHint:
    .string "Jaden is waiting for you in Etty.$"
