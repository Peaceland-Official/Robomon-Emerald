RealmKeeper_MapScripts::
    .byte 0

RealmKeeper_Talk::
    lock
    faceplayer
    msgbox RealmKeeper_Ask, MSGBOX_YESNO
    goto_if_ne VAR_RESULT, YES, ChibiVerse_Release
    warp MAP_REALM_VOID, VOID_SPAWN_X, VOID_SPAWN_Y
    waitstate
    end

RealmKeeper_Exit::
    lockall
    warp MAP_ETTY, 22, 10
    waitstate
    end

RealmKeeper_Ask:
    .string "Realm Keeper: Ah… So you are the\n"
    .string "young adventurer I have heard\l"
    .string "so much about.\p"
    .string "There are many realms beyond\n"
    .string "the one in which we stand.\p"
    .string "I can transport you to the Void,\n"
    .string "where the entrances to these\l"
    .string "realms reside.\p"
    .string "Would you like to enter the Void?$"
