RealmVoid_MapScripts::
    map_script MAP_SCRIPT_ON_LOAD, RealmVoid_Load
    .byte 0

RealmVoid_Load:
    call_if_set FLAG_UNDERWORLD_DONE, RealmVoid_UnlockRusty
    call_if_set FLAG_RUSTY_UNLOCKED, RealmVoid_DrawRusty
    call RealmVoid_CheckCorrupted
RealmVoid_CheckRift:
    goto_if_unset FLAG_SYS_GAME_CLEAR, RealmVoid_LoadDone
    goto_if_unset FLAG_FALSE_DONE, RealmVoid_LoadDone
    setmetatile VOID_RIFT_X, VOID_RIFT_Y, VOID_METATILE_RIFT_ACTIVE, TRUE
RealmVoid_LoadDone:
    end

RealmVoid_UnlockRusty:
    setflag FLAG_RUSTY_UNLOCKED
    return

RealmVoid_DrawRusty:
    setmetatile VOID_RUSTY_X, VOID_RUSTY_Y, VOID_METATILE_RUSTY_ACTIVE, TRUE
    return

RealmVoid_CheckCorrupted:
    goto_if_set FLAG_RUSTY_MACHINE_CAUGHT, RealmVoid_DrawCorrupted
    goto_if_set FLAG_CORRUPTED_TP_ACCESS, RealmVoid_DrawCorrupted
    return

RealmVoid_DrawCorrupted:
    setmetatile VOID_CORRUPTED_X, VOID_CORRUPTED_Y, VOID_METATILE_CORRUPTED_ACTIVE, TRUE
    return

RealmVoid_EnterChibi::
    lockall
    msgbox RealmVoid_ChibiQuestion, MSGBOX_YESNO
    goto_if_ne VAR_RESULT, YES, ChibiVerse_Release
    warp MAP_CHIBI_VERSE, 12, 15
    waitstate
    end

RealmVoid_Locked::
    msgbox RealmVoid_LockedText, MSGBOX_SIGN
    closemessage
    end

RealmVoid_Return::
    lockall
    warp MAP_REALM_KEEPER, 6, 4
    waitstate
    end

RealmVoid_ChibiQuestion:
    .string "Would you like to enter this realm?$"
RealmVoid_LockedText:
    .string "You can’t go in here yet.\n"
    .string "You are not strong enough.$"

RealmVoid_SandReserved::
    msgbox RealmVoid_SandReservedText, MSGBOX_SIGN
    closemessage
    end

RealmVoid_SandReservedText:
    .string "The sand realm is not open yet.$"
