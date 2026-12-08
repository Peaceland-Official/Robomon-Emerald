ChibiVerse_MapScripts::
    map_script MAP_SCRIPT_ON_TRANSITION, ChibiVerse_SetCast
    map_script MAP_SCRIPT_ON_FRAME_TABLE, ChibiVerse_OnFrame
    .byte 0

ChibiVerse_OnFrame:
    map_script_2 VAR_TEMP_2, 0, ChibiVerse_AutoWelcome
    .2byte 0

ChibiVerse_AutoWelcome:
    setvar VAR_TEMP_2, 1
    goto_if_set FLAG_CHIBI_WELCOMED, ChibiVerse_Release
    lockall
    goto ChibiVerse_WelcomeScene

ChibiVerse_SetCast:
    goto_if_set FLAG_CHIBI_LIBERATED, ChibiVerse_ShowJaden
    setflag FLAG_HIDE_CHIBI_JADEN
    end
ChibiVerse_ShowJaden:
    clearflag FLAG_HIDE_CHIBI_JADEN
    end

ChibiVerse_KingWelcome::
    lock
    faceplayer
ChibiVerse_WelcomeScene:
    msgbox ChibiVerse_WelcomeText, MSGBOX_DEFAULT
    closemessage
    fadescreen FADE_TO_BLACK
    setflag FLAG_CHIBI_WELCOMED
    removeobject 1
    fadescreen FADE_FROM_BLACK
    goto ChibiVerse_Release

ChibiVerse_Return::
    lockall
    warp MAP_REALM_VOID, VOID_CHIBI_X, VOID_CHIBI_RETURN_Y
    waitstate
    end

ChibiVerse_Shop::
    lockall
    goto_if_set FLAG_CHIBI_DISC_GIVEN, Etty_RoboMart_DiscShop
    pokemart Etty_RoboMart_Stock
    goto ChibiVerse_Release

ChibiVerse_Citizen::
    lock
    faceplayer
    goto_if_set FLAG_CHIBI_LIBERATED, ChibiVerse_ThankCitizen
    msgbox ChibiVerse_HungryText, MSGBOX_DEFAULT
    goto ChibiVerse_Release
ChibiVerse_ThankCitizen:
    msgbox ChibiVerse_ThanksText, MSGBOX_DEFAULT
    goto ChibiVerse_Release

ChibiVerse_Jaden::
    lock
    faceplayer
    goto_if_set FLAG_CHIBI_DISC_GIVEN, ChibiVerse_JadenRepeat
    msgbox ChibiVerse_JadenText, MSGBOX_DEFAULT
    additem ITEM_ULTRA_BALL, 1
    goto_if_eq VAR_RESULT, FALSE, ChibiVerse_BagFull
    setflag FLAG_CHIBI_DISC_GIVEN
    msgbox ChibiVerse_ReceivedDisc, MSGBOX_DEFAULT
    goto ChibiVerse_Release
ChibiVerse_BagFull:
    msgbox ChibiVerse_BagFullText, MSGBOX_DEFAULT
    goto ChibiVerse_Release
ChibiVerse_JadenRepeat:
    msgbox ChibiVerse_DiscShopText, MSGBOX_DEFAULT
    goto ChibiVerse_Release

ChibiVerse_Release::
    releaseall
    end

ChibiVerse_WelcomeText:
    .string "Chibi King: HAHAHA! Welcome, welcome!\p"
    .string "Welcome to the ChibiVerse!\p"
    .string "Make yourself at home!\n"
    .string "Explore our lovely little realm!\p"
    .string "I have some VERY important\n"
    .string "royal business to attend to!$"
ChibiVerse_HungryText:
    .string "Resident: Our food deliveries\n"
    .string "haven’t arrived for days.$"
ChibiVerse_ThanksText:
    .string "Townsfolk: Thank you so much!\p"
    .string "We finally have our food back!\p"
    .string "You really are a hero!$"
ChibiVerse_JadenText:
    .string "Jaden: Hey, {PLAYER}!\p"
    .string "You did it again!\p"
    .string "I’ve got something new for you!\p"
    .string "It’s called a Disc Board!\p"
    .string "It’s designed to catch ROBOMON\n"
    .string "more effectively than an\l"
    .string "ordinary Roboboard!$"
ChibiVerse_ReceivedDisc:
    .string "Jaden gave you a Disc Board!$"
ChibiVerse_BagFullText:
    .string "Jaden: Make some room in your\n"
    .string "Bag and come back for your gift!$"
ChibiVerse_DiscShopText:
    .string "Jaden: RoboMarts carry Disc\n"
    .string "Boards now!$"

ChibiVerse_BuildingOffer:
    .string "This building seems alive.\n"
    .string "Do you wish to fight and catch it?$"

ChibiVerse_Build::
    lockall
    goto_if_set FLAG_CHIBI_BUILD_CAUGHT, ChibiVerse_EnterBuild
    msgbox ChibiVerse_BuildingOffer, MSGBOX_YESNO
    goto_if_ne VAR_RESULT, YES, ChibiVerse_Release
    setwildbattle SPECIES_CHIBIBUILD, 34
    dowildbattle
    specialvar VAR_RESULT, GetBattleOutcome
    goto_if_ne VAR_RESULT, B_OUTCOME_CAUGHT, ChibiVerse_Release
    setflag FLAG_CHIBI_BUILD_CAUGHT
    goto ChibiVerse_Release
ChibiVerse_EnterBuild:
    warp MAP_CHIBI_HOME, 7, 9
    waitstate
    end

ChibiVerse_Sock::
    lockall
    goto_if_set FLAG_CHIBI_SOCK_CAUGHT, ChibiVerse_EnterSock
    msgbox ChibiVerse_BuildingOffer, MSGBOX_YESNO
    goto_if_ne VAR_RESULT, YES, ChibiVerse_Release
    setwildbattle SPECIES_CHIBISOCK, 38
    dowildbattle
    specialvar VAR_RESULT, GetBattleOutcome
    goto_if_ne VAR_RESULT, B_OUTCOME_CAUGHT, ChibiVerse_Release
    setflag FLAG_CHIBI_SOCK_CAUGHT
    goto ChibiVerse_Release
ChibiVerse_EnterSock:
    warp MAP_CHIBI_SOCK_HOME, 7, 9
    waitstate
    end

ChibiVerse_Palace::
    lockall
    goto_if_set FLAG_CHIBI_PALACE_CAUGHT, ChibiVerse_EnterPalace
    msgbox ChibiVerse_BuildingOffer, MSGBOX_YESNO
    goto_if_ne VAR_RESULT, YES, ChibiVerse_Release
    setwildbattle SPECIES_CHIBIKING_BUILDING, 42
    dowildbattle
    specialvar VAR_RESULT, GetBattleOutcome
    goto_if_ne VAR_RESULT, B_OUTCOME_CAUGHT, ChibiVerse_Release
    setflag FLAG_CHIBI_PALACE_CAUGHT
    goto ChibiVerse_Release
ChibiVerse_EnterPalace:
    warp MAP_CHIBI_PALACE, 7, 9
    waitstate
    end

ChibiVerse_SquareSign::
    msgbox ChibiVerse_SquareText, MSGBOX_SIGN
    closemessage
    end
ChibiVerse_SquareText:
    .string "Welcome Square$"

ChibiVerse_GardensSign::
    msgbox ChibiVerse_GardensText, MSGBOX_SIGN
    closemessage
    end
ChibiVerse_GardensText:
    .string "Community Gardens$"

ChibiVerse_RecreationSign::
    msgbox ChibiVerse_RecreationText, MSGBOX_SIGN
    closemessage
    end
ChibiVerse_RecreationText:
    .string "Neighbourhood Play Court$"

ChibiVerse_BuildEast::
    lockall
    goto_if_set FLAG_CHIBI_BUILD_EAST_CAUGHT, ChibiVerse_EnterBuildEast
    msgbox ChibiVerse_BuildingOffer, MSGBOX_YESNO
    goto_if_ne VAR_RESULT, YES, ChibiVerse_Release
    setwildbattle SPECIES_CHIBIBUILD, 34
    dowildbattle
    specialvar VAR_RESULT, GetBattleOutcome
    goto_if_ne VAR_RESULT, B_OUTCOME_CAUGHT, ChibiVerse_Release
    setflag FLAG_CHIBI_BUILD_EAST_CAUGHT
    goto ChibiVerse_Release
ChibiVerse_EnterBuildEast:
    warp MAP_CHIBI_BUILD_EAST, 7, 9
    waitstate
    end

ChibiVerse_SockEast::
    lockall
    goto_if_set FLAG_CHIBI_SOCK_EAST_CAUGHT, ChibiVerse_EnterSockEast
    msgbox ChibiVerse_BuildingOffer, MSGBOX_YESNO
    goto_if_ne VAR_RESULT, YES, ChibiVerse_Release
    setwildbattle SPECIES_CHIBISOCK, 35
    dowildbattle
    specialvar VAR_RESULT, GetBattleOutcome
    goto_if_ne VAR_RESULT, B_OUTCOME_CAUGHT, ChibiVerse_Release
    setflag FLAG_CHIBI_SOCK_EAST_CAUGHT
    goto ChibiVerse_Release
ChibiVerse_EnterSockEast:
    warp MAP_CHIBI_SOCK_EAST, 7, 9
    waitstate
    end

ChibiVerse_BuildSouth::
    lockall
    goto_if_set FLAG_CHIBI_BUILD_SOUTH_CAUGHT, ChibiVerse_EnterBuildSouth
    msgbox ChibiVerse_BuildingOffer, MSGBOX_YESNO
    goto_if_ne VAR_RESULT, YES, ChibiVerse_Release
    setwildbattle SPECIES_CHIBIBUILD, 36
    dowildbattle
    specialvar VAR_RESULT, GetBattleOutcome
    goto_if_ne VAR_RESULT, B_OUTCOME_CAUGHT, ChibiVerse_Release
    setflag FLAG_CHIBI_BUILD_SOUTH_CAUGHT
    goto ChibiVerse_Release
ChibiVerse_EnterBuildSouth:
    warp MAP_CHIBI_BUILD_SOUTH, 7, 9
    waitstate
    end

ChibiVerse_SockSouth::
    lockall
    goto_if_set FLAG_CHIBI_SOCK_SOUTH_CAUGHT, ChibiVerse_EnterSockSouth
    msgbox ChibiVerse_BuildingOffer, MSGBOX_YESNO
    goto_if_ne VAR_RESULT, YES, ChibiVerse_Release
    setwildbattle SPECIES_CHIBISOCK, 37
    dowildbattle
    specialvar VAR_RESULT, GetBattleOutcome
    goto_if_ne VAR_RESULT, B_OUTCOME_CAUGHT, ChibiVerse_Release
    setflag FLAG_CHIBI_SOCK_SOUTH_CAUGHT
    goto ChibiVerse_Release
ChibiVerse_EnterSockSouth:
    warp MAP_CHIBI_SOCK_SOUTH, 7, 9
    waitstate
    end
