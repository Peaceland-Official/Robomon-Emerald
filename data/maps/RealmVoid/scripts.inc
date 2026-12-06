RealmVoid_MapScripts::
    .byte 0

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
