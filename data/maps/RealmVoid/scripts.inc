RealmVoid_MapScripts::
    map_script MAP_SCRIPT_ON_LOAD, RealmVoid_Load
    .byte 0

RealmVoid_Load:
    goto_if_unset FLAG_UNDERWORLD_DONE, RealmVoid_CheckRift
    setflag FLAG_RUSTY_UNLOCKED
    setmetatile 14, 3, 523, TRUE
RealmVoid_CheckRift:
    goto_if_unset FLAG_SYS_GAME_CLEAR, RealmVoid_LoadDone
    goto_if_unset FLAG_FALSE_DONE, RealmVoid_LoadDone
    setmetatile 4, 3, 522, TRUE
RealmVoid_LoadDone:
    end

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
