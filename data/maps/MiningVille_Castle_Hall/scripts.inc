MiningVille_Castle_Hall_MapScripts::
    map_script MAP_SCRIPT_ON_TRANSITION, MiningVille_Castle_ResetTemp
    .byte 0

MiningVille_Castle_ResetTemp::
    setvar VAR_TEMP_0, 0
    @ Jaden must not appear before the people have genuinely been freed.
    goto_if_unset FLAG_MININGVILLE_PEOPLE_FREED, MiningVille_Castle_HideJaden
    clearflag FLAG_HIDE_MININGVILLE_JADEN
    goto MiningVille_Castle_UpdateBoatMan

MiningVille_Castle_HideJaden::
    setflag FLAG_HIDE_MININGVILLE_JADEN
    goto MiningVille_Castle_UpdateBoatMan

@ The boat repairman returns to congratulate the player only AFTER
@ Jaden's approved encounter has finished. No premature rescue flag.
MiningVille_Castle_UpdateBoatMan::
    goto_if_unset FLAG_MININGVILLE_JADEN_BOARDS_GIVEN, MiningVille_Castle_HideBoatMan
    clearflag FLAG_HIDE_MININGVILLE_BOAT_MAN
    end

MiningVille_Castle_HideBoatMan::
    setflag FLAG_HIDE_MININGVILLE_BOAT_MAN
    end

MiningVille_Castle_ToRoom1::
    lockall
    warp MAP_MINING_VILLE_CASTLE_GUEST_ROOM1, 8, 7
    waitstate
    end

MiningVille_Castle_ToRoom2::
    lockall
    warp MAP_MINING_VILLE_CASTLE_GUEST_ROOM2, 8, 7
    waitstate
    end

MiningVille_Castle_ToRoom3::
    lockall
    warp MAP_MINING_VILLE_CASTLE_GUEST_ROOM3, 8, 7
    waitstate
    end

MiningVille_Castle_ToRoom4::
    lockall
    warp MAP_MINING_VILLE_CASTLE_GUEST_ROOM4, 8, 7
    waitstate
    end

MiningVille_Castle_ToThrone::
    lockall
    warp MAP_MINING_VILLE_CASTLE_THRONE_ROOM, 6, 11
    waitstate
    end

MiningVille_Castle_ToKingsBedroom::
    lockall
    warp MAP_MINING_VILLE_CASTLE_KINGS_BEDROOM, 3, 6
    waitstate
    end

MiningVille_Castle_ToCafeteria::
    lockall
    warp MAP_MINING_VILLE_CASTLE_CAFETERIA, 5, 7
    waitstate
    end

@ Jaden appears only after the rescue. The two parts of his approved
@ gift are tracked independently so a full Bag cannot duplicate Normal Oil.
@ Jaden remains present afterwards for the later approved Lee reveal.
MiningVille_Castle_Jaden::
    lock
    faceplayer
    goto_if_set FLAG_MININGVILLE_JADEN_BOARDS_GIVEN, MiningVille_Castle_JadenRepeat
    msgbox MiningVille_Castle_JadenOffer, MSGBOX_DEFAULT
    goto_if_set FLAG_MININGVILLE_JADEN_OIL_GIVEN, MiningVille_Castle_JadenGiveBoards
    additem ITEM_POTION, 2
    goto_if_eq VAR_RESULT, FALSE, MiningVille_Castle_JadenBagFull
    setflag FLAG_MININGVILLE_JADEN_OIL_GIVEN

MiningVille_Castle_JadenGiveBoards::
    additem ITEM_POKE_BALL, 40
    goto_if_eq VAR_RESULT, FALSE, MiningVille_Castle_JadenBagFull
    setflag FLAG_MININGVILLE_JADEN_BOARDS_GIVEN
    @ Reveal the returning boat man now, without forcing a map reload.
    clearflag FLAG_HIDE_MININGVILLE_BOAT_MAN
    addobject LOCALID_MININGVILLE_BOAT_MAN
    msgbox MiningVille_Castle_JadenGiftComplete, MSGBOX_DEFAULT
    release
    end

MiningVille_Castle_JadenBagFull::
    msgbox MiningVille_Castle_JadenBagFullText, MSGBOX_DEFAULT
    release
    end

MiningVille_Castle_JadenRepeat::
    msgbox MiningVille_Castle_JadenRepeatText, MSGBOX_DEFAULT
    release
    end

MiningVille_Castle_BoatManHero::
    lock
    faceplayer
    msgbox MiningVille_Castle_BoatManHeroText, MSGBOX_DEFAULT
    release
    end

MiningVille_Castle_BoatManHeroText:
    .string "YOU’RE SUCH A HERO!$"

MiningVille_Castle_JadenOffer:
    .string "Jaden: You saved the people!\p"
    .string "I brought you some supplies.$"

MiningVille_Castle_JadenGiftComplete:
    .string "Jaden gave you 2 Normal Oil\n"
    .string "and 40 Roboboards!$"

MiningVille_Castle_JadenBagFullText:
    .string "Jaden: Make some room in your\n"
    .string "Bag, then come back!$"

MiningVille_Castle_JadenRepeatText:
    .string "Jaden: See you again soon!$"

@ The old preview exit remains available for pre-boat/debug visits. Once the
@ approved dock journey sets FLAG_MININGVILLE_ARRIVED_BY_BOAT, do not let
@ the player bypass the rescue by walking out of the castle. The later
@ boat/hero sequence must set FLAG_MININGVILLE_PEOPLE_FREED only after
@ the people have genuinely been freed.
MiningVille_Castle_ExitToFactory::
    lockall
    goto_if_unset FLAG_MININGVILLE_ARRIVED_BY_BOAT, MiningVille_Castle_ExitToFactory_DoWarp
    goto_if_set FLAG_MININGVILLE_PEOPLE_FREED, MiningVille_Castle_ExitToFactory_DoWarp
    msgbox MiningVille_Castle_RescueRequiredText, MSGBOX_DEFAULT
    releaseall
    end

MiningVille_Castle_ExitToFactory_DoWarp::
    warp MAP_ETTY_FACTORY, 7, 7
    waitstate
    end

MiningVille_Castle_RescueRequiredText:
    .string "I can't leave MiningVille!\n"
    .string "Its people need my help!$"

MiningVille_Castle_BasementLocked::
    msgbox MiningVille_Castle_BasementLockedText, MSGBOX_SIGN
    closemessage
    end

MiningVille_Castle_BasementLockedText:
    .string "BASEMENT - OFF LIMITS.$"

