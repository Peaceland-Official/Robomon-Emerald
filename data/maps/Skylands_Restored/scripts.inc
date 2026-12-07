Skylands_Restored_MapScripts::
    map_script MAP_SCRIPT_ON_TRANSITION, FalsePrincess_PrepareTown
    map_script MAP_SCRIPT_ON_FRAME_TABLE, FalsePrincess_TownOnFrame
    .byte 0

Skylands_Return::
    lock
    faceplayer
    msgbox Skylands_ReturnPrompt, MSGBOX_YESNO
    goto_if_ne VAR_RESULT, YES, Skylands_Release
    warp MAP_ETTY, 87, 22
    waitstate
    end
Skylands_ReturnPrompt:
    .string "Sprit: Shall I take you back to\n"
    .string "the Etty dock?$"

Skylands_Citizen::
    msgbox Skylands_CitizenText, MSGBOX_NPC
    end
Skylands_CitizenText:
    .string "Sprit: It is good to fly outside\n"
    .string "again.$"

Skylands_WarpRestored::
    warp MAP_SKYLANDS_RESTORED, 16, 19
    waitstate
    end
Skylands_WarpDestroyed::
    warp MAP_SKYLANDS_DESTROYED, 16, 21
    waitstate
    end
Skylands_Release::
    releaseall
    end

Skylands_Guard::
    goto_if_set FLAG_SKYLANDS_LIBERATED, Skylands_GuardPeaceful
    msgbox Skylands_GuardAlert, MSGBOX_NPC
    end
Skylands_GuardPeaceful:
    msgbox Skylands_GuardRestored, MSGBOX_NPC
    end
Skylands_GuardAlert:
    .string "Noble Sprit: Please stay on the\n"
    .string "sound paths.$"
Skylands_GuardRestored:
    .string "Noble Sprit: The streets are\n"
    .string "safe again.$"

Skylands_SetEttySprits::
    setflag FLAG_HIDE_ETTY_CHIBI_MAYOR
    setflag FLAG_HIDE_ETTY_SKY_MESSENGER
    setflag FLAG_HIDE_ETTY_SKY_FERRY
    goto_if_set FLAG_SKYLANDS_LIBERATED, Skylands_ShowFerry
    goto_if_unset FLAG_SKYLANDS_LETTER_RECEIVED, Skylands_Quiet
    clearflag FLAG_HIDE_ETTY_SKY_MESSENGER
    end
Skylands_ShowFerry:
    clearflag FLAG_HIDE_ETTY_CHIBI_MAYOR
    clearflag FLAG_HIDE_ETTY_SKY_FERRY
    end

Skylands_DepartRouse::
    lockall
    goto_if_unset FLAG_SKYLANDS_LETTER_RECEIVED, Skylands_Release
    msgbox Skylands_Coming, MSGBOX_DEFAULT
    closemessage
    setvar VAR_0x8004, LOCALID_ETTY_SKY_MESSENGER
    special SkylandsAscent
    waitstate
    setflag FLAG_SKYLANDS_ARRIVED
    goto Skylands_WarpDestroyed
Skylands_DepartDock::
    lockall
    goto_if_unset FLAG_SKYLANDS_LIBERATED, Skylands_Release
    msgbox Skylands_Revisit, MSGBOX_YESNO
    goto_if_ne VAR_RESULT, YES, Skylands_Release
    closemessage
    setvar VAR_0x8004, LOCALID_ETTY_SKY_FERRY
    special SkylandsAscent
    waitstate
    goto Skylands_WarpRestored
Skylands_Coming:
    .string "Sprit: Thank you for coming.$"
Skylands_Revisit:
    .string "Sprit: Would you like to return\n"
    .string "to the Skylands?$"
