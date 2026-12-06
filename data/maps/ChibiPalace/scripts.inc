ChibiPalace_MapScripts::
    map_script MAP_SCRIPT_ON_LOAD, ChibiVerse_PalaceOnLoad
    .byte 0

ChibiVerse_PalaceOnLoad:
    call_if_set FLAG_CHIBI_LIBERATED, ChibiVerse_ClearFood
    end

ChibiVerse_ClearFood:
    setmetatile 3, 3, 518, FALSE
    setmetatile 4, 3, 518, FALSE
    setmetatile 11, 3, 518, FALSE
    setmetatile 12, 3, 518, FALSE
    setmetatile 3, 6, 518, FALSE
    setmetatile 11, 6, 518, FALSE
    return

ChibiVerse_ExitPalace::
    lockall
    warp MAP_CHIBI_VERSE, 12, 4
    waitstate
    end

ChibiVerse_Boss::
    lockall
    faceplayer
    goto_if_set FLAG_CHIBI_KING_CAUGHT, ChibiVerse_KingAtPeace
    goto_if_set FLAG_CHIBI_LIBERATED, ChibiVerse_OfferKing
    msgbox ChibiVerse_KingSecret, MSGBOX_DEFAULT
ChibiVerse_StartBoss:
    trainerbattle_single TRAINER_CHIBI_KING, ChibiVerse_Challenge, ChibiVerse_KingLost, ChibiVerse_BossResult, FALSE
    goto ChibiVerse_Release
ChibiVerse_BossResult::
    specialvar VAR_RESULT, GetBattleOutcome
    goto_if_eq VAR_RESULT, B_OUTCOME_WON, ChibiVerse_Liberate
    special HealPlayerParty
    msgbox ChibiVerse_Retry, MSGBOX_YESNO
    goto_if_eq VAR_RESULT, YES, ChibiVerse_StartBoss
    goto ChibiVerse_Release
ChibiVerse_Liberate:
    setflag FLAG_CHIBI_LIBERATED
    msgbox ChibiVerse_KingRelents, MSGBOX_DEFAULT
    closemessage
    fadescreen FADE_TO_BLACK
    call ChibiVerse_ClearFood
    special DrawWholeMapView
    fadescreen FADE_FROM_BLACK
    msgbox ChibiVerse_ThanksText, MSGBOX_DEFAULT
    goto ChibiVerse_Release

ChibiVerse_OfferKing:
    msgbox ChibiVerse_CatchKingText, MSGBOX_YESNO
    goto_if_ne VAR_RESULT, YES, ChibiVerse_Release
    setwildbattle SPECIES_CHIBI_KING, 50
    dowildbattle
    specialvar VAR_RESULT, GetBattleOutcome
    goto_if_ne VAR_RESULT, B_OUTCOME_CAUGHT, ChibiVerse_Release
    setflag FLAG_CHIBI_KING_CAUGHT
    goto ChibiVerse_Release
ChibiVerse_KingAtPeace:
    msgbox ChibiVerse_KingAtPeaceText, MSGBOX_DEFAULT
    goto ChibiVerse_Release

ChibiVerse_KingSecret:
    .string "Chibi King: HAHAHA! ALL THIS\n"
    .string "DELICIOUS FOOD!\p"
    .string "And it’s ALL MINE!\p"
    .string "Huh?! WHAT ARE YOU DOING IN HERE?!\p"
    .string "Don’t you know it’s rude to enter\n"
    .string "someone’s home without permission?!\p"
    .string "Wait… YOU CAUGHT MY BUILDING?!\p"
    .string "UGH! You little nuisance!\p"
    .string "If you’re here to take MY food,\n"
    .string "you’ll have to defeat me first!$"
ChibiVerse_Challenge:
    .string "Chibi King: FACE ME IN A ROBOMON\n"
    .string "BATTLE!$"
ChibiVerse_KingLost:
    .string "Chibi King: WHAT?!$"
ChibiVerse_KingRelents:
    .string "Chibi King: HOW DID YOU DEFEAT ME?!\p"
    .string "Fine! Take the food! TAKE ALL OF IT!$"
ChibiVerse_Retry:
    .string "Try the battle again?$"
ChibiVerse_CatchKingText:
    .string "Chibi King: Would you like to\n"
    .string "challenge me to a capture battle?$"
ChibiVerse_KingAtPeaceText:
    .string "Chibi King: The food belongs to\n"
    .string "the townsfolk. I understand now.$"
