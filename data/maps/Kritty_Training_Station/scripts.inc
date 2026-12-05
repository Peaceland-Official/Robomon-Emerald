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
    .string "Choose a training package for\n"
    .string "one ROBOMON.$"

Kritty_Training_Station_KeepOneText:
    .string "Keep at least one other ROBOMON\n"
    .string "in your party to train here.$"

Kritty_Training_Station_Confirm:
    .string "Pay for the training package?$"

Kritty_Training_Station_IneligibleText:
    .string "Choose a ROBOMON below Lv100.$"

Kritty_Training_Station_NoMoneyText:
    .string "You don’t have enough money.$"

Kritty_Training_Station_Done:
    .string "Your ROBOMON finished training!$"

Kritty_Training_Station_Deposited:
    .string "We’ll look after your ROBOMON.\n"
    .string "Talk to me when you’re back!$"

Kritty_Training_Station_FullText:
    .string "Make room in your party to\n"
    .string "collect your ROBOMON.$"
