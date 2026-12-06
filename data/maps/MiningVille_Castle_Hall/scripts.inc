MiningVille_Castle_Hall_MapScripts::
    map_script MAP_SCRIPT_ON_TRANSITION, MiningVille_Castle_Hall_OnTransition
    map_script MAP_SCRIPT_ON_FRAME_TABLE, MiningVille_Castle_Hall_OnFrame
    .byte 0

MiningVille_Castle_Hall_OnFrame:
    map_script_2 VAR_TEMP_1, 1, MiningVille_Castle_GuardEscort
    .2byte 0

MiningVille_Castle_Hall_OnTransition:
    setvar VAR_TEMP_1, 0
    goto_if_unset FLAG_MININGVILLE_ARRIVED_BY_BOAT, MiningVille_Castle_ResetTemp
    goto_if_set FLAG_MININGVILLE_GUARD_ESCORTED, MiningVille_Castle_ResetTemp
    setvar VAR_TEMP_1, 1

MiningVille_Castle_ResetTemp::
    setvar VAR_TEMP_0, 0
    call MiningVille_Castle_UpdateExitGuard
    @ Jaden must not appear before the people have genuinely been freed.
    goto_if_unset FLAG_MININGVILLE_PEOPLE_FREED, MiningVille_Castle_HideJaden
    goto_if_set FLAG_MININGVILLE_JADEN_BOARDS_GIVEN, MiningVille_Castle_HideJaden
    clearflag FLAG_HIDE_MININGVILLE_JADEN
    call_if_set FLAG_MININGVILLE_JADEN_GIFT_DEFERRED, MiningVille_Castle_JadenSetAside
    goto MiningVille_Castle_UpdateBoatMan

MiningVille_Castle_HideJaden::
    setflag FLAG_HIDE_MININGVILLE_JADEN
    goto MiningVille_Castle_UpdateBoatMan

@ The repairman returns once MiningVille is liberated.
MiningVille_Castle_UpdateBoatMan::
    goto_if_unset FLAG_MININGVILLE_PEOPLE_FREED, MiningVille_Castle_HideBoatMan
    clearflag FLAG_HIDE_MININGVILLE_BOAT_MAN
    end

MiningVille_Castle_HideBoatMan::
    setflag FLAG_HIDE_MININGVILLE_BOAT_MAN
    end

MiningVille_Castle_UpdateExitGuard:
    goto_if_unset FLAG_MININGVILLE_ARRIVED_BY_BOAT, MiningVille_Castle_HideExitGuard
    goto_if_set FLAG_MININGVILLE_PEOPLE_FREED, MiningVille_Castle_HideExitGuard
    clearflag FLAG_HIDE_MININGVILLE_EXIT_GUARD
    return

MiningVille_Castle_HideExitGuard:
    setflag FLAG_HIDE_MININGVILLE_EXIT_GUARD
    return

MiningVille_Castle_GuardEscort:
    setvar VAR_TEMP_1, 0
    getplayerxy VAR_0x8004, VAR_0x8005
    goto_if_ne VAR_0x8004, 32, MiningVille_Castle_GuardEscortEnd
    goto_if_ne VAR_0x8005, 26, MiningVille_Castle_GuardEscortEnd
    lockall
    applymovement LOCALID_PLAYER, MiningVille_Castle_FaceGuard
    waitmovement LOCALID_PLAYER
    msgbox MiningVille_Castle_GuardWelcome, MSGBOX_DEFAULT
    closemessage
    applymovement LOCALID_MININGVILLE_GUARD, MiningVille_Castle_GuardLead
    applymovement LOCALID_PLAYER, MiningVille_Castle_FollowGuard
    waitmovement LOCALID_MININGVILLE_GUARD
    waitmovement LOCALID_PLAYER
    setflag FLAG_MININGVILLE_GUARD_ESCORTED
    removeobject LOCALID_MININGVILLE_GUARD
    applymovement LOCALID_PLAYER, MiningVille_Castle_EnterGuestRoom
    waitmovement LOCALID_PLAYER
    warp MAP_MINING_VILLE_CASTLE_GUEST_ROOM2, 8, 7
    waitstate
MiningVille_Castle_GuardEscortEnd:
    end

MiningVille_Castle_GuardWelcome:
    .string "Hello! Welcome to MiningVille Castle.\p"
    .string "We have a guest room ready for you.\n"
    .string "Please follow me.$"

MiningVille_Castle_EnterGuestRoom:
    walk_up
    step_end

MiningVille_Castle_FaceGuard:
    face_up
    step_end

MiningVille_Castle_GuardLead:
    walk_up
    walk_up
    walk_up
    walk_up
    walk_up
    walk_up
    walk_up
    walk_up
    walk_left
    walk_left
    walk_left
    walk_left
    walk_left
    walk_left
    walk_left
    walk_left
    walk_left
    walk_left
    walk_left
    walk_up
    walk_up
    walk_up
    walk_up
    walk_up
    walk_up
    walk_up
    walk_up
    walk_left
    walk_left
    walk_left
    walk_left
    walk_left
    walk_up
    walk_up
    walk_up
    step_end

MiningVille_Castle_FollowGuard:
    walk_up
    walk_up
    walk_up
    walk_up
    walk_up
    walk_up
    walk_up
    walk_up
    walk_up
    walk_left
    walk_left
    walk_left
    walk_left
    walk_left
    walk_left
    walk_left
    walk_left
    walk_left
    walk_left
    walk_left
    walk_up
    walk_up
    walk_up
    walk_up
    walk_up
    walk_up
    walk_up
    walk_up
    walk_left
    walk_left
    walk_left
    walk_left
    walk_left
    walk_up
    walk_up
    step_end

@ A full Bag moves Jaden aside so the player can leave and make room.
MiningVille_Castle_JadenSetAside:
    setobjectxyperm LOCALID_MININGVILLE_JADEN, 31, 26
    return

MiningVille_Castle_Jaden::
    lock
    faceplayer
    goto_if_set FLAG_MININGVILLE_JADEN_BOARDS_GIVEN, MiningVille_Castle_JadenLeave
    msgbox MiningVille_Castle_JadenOffer, MSGBOX_DEFAULT
    goto_if_set FLAG_MININGVILLE_JADEN_OIL_GIVEN, MiningVille_Castle_JadenGiveBoards
    additem ITEM_POTION, 2
    goto_if_eq VAR_RESULT, FALSE, MiningVille_Castle_JadenBagFull
    setflag FLAG_MININGVILLE_JADEN_OIL_GIVEN
    msgbox MiningVille_Castle_JadenOilNotice, MSGBOX_DEFAULT

MiningVille_Castle_JadenGiveBoards::
    additem ITEM_POKE_BALL, 40
    goto_if_eq VAR_RESULT, FALSE, MiningVille_Castle_JadenBagFull
    setflag FLAG_MININGVILLE_JADEN_BOARDS_GIVEN
    msgbox MiningVille_Castle_JadenBoardsNotice, MSGBOX_DEFAULT
    msgbox MiningVille_Castle_JadenGiftComplete, MSGBOX_DEFAULT

MiningVille_Castle_JadenLeave:
    closemessage
    fadescreen FADE_TO_BLACK
    removeobject LOCALID_MININGVILLE_JADEN
    setflag FLAG_HIDE_MININGVILLE_JADEN
    fadescreen FADE_FROM_BLACK
    release
    end

MiningVille_Castle_JadenBagFull::
    msgbox MiningVille_Castle_JadenBagFullText, MSGBOX_DEFAULT
    goto_if_set FLAG_MININGVILLE_JADEN_GIFT_DEFERRED, MiningVille_Castle_JadenRelease
    setflag FLAG_MININGVILLE_JADEN_GIFT_DEFERRED
    closemessage
    fadescreen FADE_TO_BLACK
    removeobject LOCALID_MININGVILLE_JADEN
    call MiningVille_Castle_JadenSetAside
    clearflag FLAG_HIDE_MININGVILLE_JADEN
    addobject LOCALID_MININGVILLE_JADEN
    fadescreen FADE_FROM_BLACK
MiningVille_Castle_JadenRelease:
    release
    end

MiningVille_Castle_BoatManHero::
    lock
    faceplayer
    msgbox MiningVille_Castle_BoatManHeroText, MSGBOX_DEFAULT
    goto_if_unset FLAG_MININGVILLE_PEOPLE_FREED, MiningVille_Castle_BoatManDone
    goto_if_set FLAG_MININGVILLE_JADEN_BOARDS_GIVEN, MiningVille_Castle_BoatDestination
    goto_if_unset FLAG_MININGVILLE_JADEN_GIFT_DEFERRED, MiningVille_Castle_BoatWaitForJaden
MiningVille_Castle_BoatDestination:
    msgbox MiningVille_Castle_KrittyOffer, MSGBOX_DEFAULT
    closemessage
    multichoice 17, 3, MULTI_MININGVILLE_BOAT, FALSE
    goto_if_eq VAR_RESULT, 0, MiningVille_Castle_BoatToEtty
    goto_if_ne VAR_RESULT, 1, MiningVille_Castle_BoatManDone
    warp MAP_KRITTY_DOCKS, 10, 14
    waitstate
    end

MiningVille_Castle_BoatToEtty:
    warp MAP_ETTY, 88, 22
    waitstate
    end

MiningVille_Castle_BoatWaitForJaden:
    msgbox MiningVille_Castle_BoatWaitText, MSGBOX_DEFAULT
MiningVille_Castle_BoatManDone:
    release
    end

MiningVille_Castle_KrittyOffer:
    .string "Boatman: Where shall we sail?$"

MiningVille_Castle_BoatManHeroText:
    .string "Boatman: YOU’RE SUCH A HERO!$"

MiningVille_Castle_JadenOffer:
    .string "Jaden: You saved the people!\p"
    .string "I brought you some supplies.$"

MiningVille_Castle_JadenOilNotice:
    .string "Obtained 2 Normal Oil!$"

MiningVille_Castle_JadenBoardsNotice:
    .string "Obtained 40 Roboboards!$"

MiningVille_Castle_JadenGiftComplete:
    .string "Jaden gave you 2 Normal Oil\n"
    .string "and 40 Roboboards!$"

MiningVille_Castle_JadenBagFullText:
    .string "Jaden: Make some room in your\n"
    .string "Bag, then come back!$"

MiningVille_Castle_BoatWaitText:
    .string "Boatman: Jaden wanted a word\n"
    .string "with you before we sail.$"

@ The old preview exit remains available for pre-boat/debug visits. Once the
@ approved dock journey sets FLAG_MININGVILLE_ARRIVED_BY_BOAT, do not let
@ the player bypass the rescue by walking out of the castle. The later
@ boat/hero sequence must set FLAG_MININGVILLE_PEOPLE_FREED only after
@ the people have genuinely been freed.
MiningVille_Castle_ExitToFactory::
    goto_if_unset FLAG_MININGVILLE_ARRIVED_BY_BOAT, MiningVille_Castle_ExitToFactory_DoWarp
    goto_if_unset FLAG_MININGVILLE_PEOPLE_FREED, MiningVille_Castle_ExitDenied
    goto_if_set FLAG_MININGVILLE_JADEN_BOARDS_GIVEN, MiningVille_Castle_ReturnToEttyDock
    goto_if_set FLAG_MININGVILLE_JADEN_GIFT_DEFERRED, MiningVille_Castle_ReturnToEttyDock
    setvar VAR_LAST_TALKED, LOCALID_MININGVILLE_JADEN
    goto MiningVille_Castle_Jaden
MiningVille_Castle_ExitDenied:
    end

MiningVille_Castle_ExitToFactory_DoWarp::
    lockall
    warp MAP_ETTY_FACTORY, 7, 7
    waitstate
    end

MiningVille_Castle_ReturnToEttyDock::
    lockall
    warp MAP_ETTY, 89, 21
    waitstate
    end

MiningVille_Castle_ExitGuard::
    lock
    faceplayer
    msgbox MiningVille_Castle_ExitGuardText, MSGBOX_DEFAULT
    release
    end

MiningVille_Castle_ExitGuardText:
    .string "Stay for longer, will ya!$"

MiningVille_Castle_BasementLocked::
    goto_if_set FLAG_MININGVILLE_CAFETERIA_NOTE_READ, MiningVille_Castle_BasementEnter
    msgbox MiningVille_Castle_BasementLockedText, MSGBOX_SIGN
    closemessage
    end

MiningVille_Castle_BasementEnter:
    lockall
    warp MAP_MINING_VILLE_CASTLE_BASEMENT, 6, 8
    waitstate
    end

MiningVille_Castle_BasementLockedText:
    .string "BASEMENT - OFF LIMITS.$"

