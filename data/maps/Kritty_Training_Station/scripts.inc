Kritty_Training_Station_MapScripts::
    .byte 0

Kritty_Training_Station_Attendant::
    lock
    faceplayer
    goto_if_set FLAG_KRITTY_TRAINING_OCCUPIED, Kritty_Training_Station_Collect
    getpartysize
    goto_if_lt VAR_RESULT, 2, Kritty_Training_Station_KeepOne
    msgbox Kritty_Training_Station_Offer, MSGBOX_DEFAULT
    multichoice 0, 4, MULTI_KRITTY_TRAINING, FALSE
    goto_if_eq VAR_RESULT, MULTI_B_PRESSED, Kritty_Release
    copyvar VAR_0x8005, VAR_RESULT
    specialvar VAR_RESULT, CanAffordRobomonTraining
    goto_if_eq VAR_RESULT, FALSE, Kritty_Training_Station_NoMoney
    special ChoosePartyMon
    waitstate
    goto_if_eq VAR_0x8004, PARTY_NOTHING_CHOSEN, Kritty_Release
    specialvar VAR_RESULT, CanRobomonTrain
    goto_if_eq VAR_RESULT, FALSE, Kritty_Training_Station_Ineligible
    msgbox Kritty_Training_Station_Confirm, MSGBOX_YESNO
    goto_if_ne VAR_RESULT, YES, Kritty_Release
    specialvar VAR_RESULT, DepositRobomonForTraining
    goto_if_eq VAR_RESULT, FALSE, Kritty_Training_Station_NoMoney
    msgbox Kritty_Training_Station_Deposited, MSGBOX_DEFAULT
    goto Kritty_Release

Kritty_Training_Station_Collect:
    getpartysize
    goto_if_ge VAR_RESULT, 6, Kritty_Training_Station_PartyFull
    fadescreen FADE_TO_BLACK
    special CollectRobomonFromTraining
    waitstate
    goto_if_eq VAR_RESULT, FALSE, Kritty_Training_Station_NoMoney
    msgbox Kritty_Training_Station_Done, MSGBOX_DEFAULT
    goto Kritty_Release

Kritty_Training_Station_PartyFull:
    msgbox Kritty_Training_Station_FullText, MSGBOX_DEFAULT
    goto Kritty_Release

Kritty_Training_Station_KeepOne:
    msgbox Kritty_Training_Station_KeepOneText, MSGBOX_DEFAULT
    goto Kritty_Release

Kritty_Training_Station_Ineligible:
    msgbox Kritty_Training_Station_IneligibleText, MSGBOX_DEFAULT
    goto Kritty_Release

Kritty_Training_Station_NoMoney:
    msgbox Kritty_Training_Station_NoMoneyText, MSGBOX_DEFAULT
    goto Kritty_Release

Kritty_Training_Station_Offer:
    .string "Attendant: Choose a training\n"
    .string "package for one ROBOMON.$"

Kritty_Training_Station_KeepOneText:
    .string "Attendant: Keep at least one\n"
    .string "other ROBOMON in your party to\p"
    .string "train here.$"

Kritty_Training_Station_Confirm:
    .string "Attendant: Pay for the training\n"
    .string "package?$"

Kritty_Training_Station_IneligibleText:
    .string "Attendant: Choose a ROBOMON\n"
    .string "below Lv100.$"

Kritty_Training_Station_NoMoneyText:
    .string "Attendant: You don’t have enough\n"
    .string "money.$"

Kritty_Training_Station_Done:
    .string "Attendant: Your ROBOMON finished\n"
    .string "training!$"

Kritty_Training_Station_Deposited:
    .string "Attendant: We’ll look after your\n"
    .string "ROBOMON. Talk to me when you’re\p"
    .string "back!$"

Kritty_Training_Station_FullText:
    .string "Attendant: Make room in your\n"
    .string "party to collect your ROBOMON.$"

Kritty_ExitTraining::
    lockall
    warp MAP_KRITTY_HALL, 16, 3
    waitstate
    end
