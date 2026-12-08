RustyRealm_Enter::
    lockall
    goto_if_set FLAG_RUSTY_UNLOCKED, RustyRealm_WarpFromVoid
    goto_if_unset FLAG_UNDERWORLD_DONE, RustyRealm_Locked
RustyRealm_WarpFromVoid:
    setflag FLAG_RUSTY_UNLOCKED
    warp MAP_RUSTY_REALM, RUSTY_ARRIVAL_X, RUSTY_ARRIVAL_Y
    waitstate
    end

RustyRealm_Locked:
    msgbox RustyRealm_LockedText, MSGBOX_DEFAULT
    goto RustyRealm_Release

RustyRealm_ReturnVoid::
    setflag FLAG_RUSTY_UNLOCKED
    warp MAP_REALM_VOID, VOID_RUSTY_X, VOID_RUSTY_RETURN_Y
    waitstate
    end

RustyRealm_EnterCastle::
    warp MAP_RUSTY_CASTLE, 12, 19
    waitstate
    end

RustyRealm_ExitCastle::
    warp MAP_RUSTY_REALM, 21, 9
    waitstate
    end

RustyRealm_EnterShop::
    warp MAP_RUSTY_SHOP, 7, 10
    waitstate
    end

RustyRealm_ExitShop::
    warp MAP_RUSTY_REALM, 9, 18
    waitstate
    end

RustyRealm_EnterThrone::
    warp MAP_RUSTY_THRONE, 12, 16
    waitstate
    end

RustyRealm_ExitThrone::
    warp MAP_RUSTY_CASTLE, 12, 4
    waitstate
    end

RustyRealm_EnterPrison::
    warp MAP_RUSTY_PRISON, 10, 14
    waitstate
    end

RustyRealm_ExitPrison::
    warp MAP_RUSTY_CASTLE, 19, 7
    waitstate
    end

RustyRealm_CellGate::
    goto_if_set FLAG_RUSTY_RESCUED, RustyRealm_Release
    lockall
    goto_if_unset FLAG_RUSTY_GHOST_CAUGHT, RustyRealm_CellLocked
    setflag FLAG_RUSTY_RESCUED
    setflag FLAG_RUSTY_DONE
    setflag FLAG_RUSTY_DERUSTERS
    playse SE_UNLOCK
    call RustyRealm_OpenGate
    special DrawWholeMapView
    msgbox RustyRealm_RescueText, MSGBOX_DEFAULT
    goto RustyRealm_OfferMachine

RustyRealm_CellLocked:
    applymovement LOCALID_PLAYER, RustyRealm_BackFromCell
    waitmovement 0
    msgbox RustyRealm_CellLockedText, MSGBOX_DEFAULT
    goto RustyRealm_Release

RustyRealm_BackFromCell:
    walk_down
    face_up
    step_end

RustyRealm_OpenGate::
    setmetatile 10, 8, 523, FALSE
    @ Deactivate this coordinate trigger while the rescued cell is open.
    setvar VAR_TEMP_2, 1
    return

RustyRealm_GhostKing::
    lockall
    goto_if_set FLAG_RUSTY_GHOST_CAUGHT, RustyRealm_Release
    goto_if_set FLAG_RUSTY_GHOST_PARTY, RustyRealm_CaptureGhostKing
    trainerbattle_single TRAINER_RUSTY_GHOSTKING, RustyRealm_GhostChallenge, RustyRealm_GhostDefeated, RustyRealm_GhostPartyResult, FALSE
    goto RustyRealm_Release

RustyRealm_GhostPartyResult:
    specialvar VAR_RESULT, GetBattleOutcome
    goto_if_ne VAR_RESULT, B_OUTCOME_WON, RustyRealm_Retry
    setflag FLAG_RUSTY_GHOST_PARTY
    msgbox RustyRealm_GhostRetort, MSGBOX_DEFAULT

RustyRealm_CaptureGhostKing:
    msgbox RustyRealm_GhostOffer, MSGBOX_YESNO
    goto_if_ne VAR_RESULT, YES, RustyRealm_Release
    setwildbattle SPECIES_GHOSTKING, 80, ITEM_NONE
    dowildbattle
    specialvar VAR_RESULT, GetBattleOutcome
    goto_if_ne VAR_RESULT, B_OUTCOME_CAUGHT, RustyRealm_Retry
    setflag FLAG_RUSTY_GHOST_CAUGHT
    removeobject LOCALID_RUSTY_KING
    msgbox RustyRealm_GhostCaughtText, MSGBOX_DEFAULT
    goto RustyRealm_Release

RustyRealm_Machine::
    lockall
    goto_if_unset FLAG_RUSTY_RESCUED, RustyRealm_CellLockedTextOnly
    goto_if_set FLAG_RUSTY_MACHINE_CAUGHT, RustyRealm_Release
RustyRealm_OfferMachine:
    msgbox RustyRealm_MachineOffer, MSGBOX_YESNO
    goto_if_ne VAR_RESULT, YES, RustyRealm_MachineDeclined
    msgbox RustyRealm_MachineChallenge, MSGBOX_DEFAULT
    setwildbattle SPECIES_LEGENDARY_MACHINE, 80, ITEM_NONE
    dowildbattle
    specialvar VAR_RESULT, GetBattleOutcome
    goto_if_ne VAR_RESULT, B_OUTCOME_CAUGHT, RustyRealm_Retry
    setflag FLAG_RUSTY_MACHINE_CAUGHT
    removeobject LOCALID_RUSTY_GUARDIAN
    msgbox RustyRealm_MachineCaughtText, MSGBOX_DEFAULT
    goto RustyRealm_Release

RustyRealm_CellLockedTextOnly:
    msgbox RustyRealm_CellLockedText, MSGBOX_DEFAULT
    goto RustyRealm_Release

RustyRealm_MachineDeclined:
    msgbox RustyRealm_MachineWait, MSGBOX_DEFAULT
    goto RustyRealm_Release

RustyRealm_Retry:
    goto_if_eq VAR_RESULT, B_OUTCOME_LOST, RustyRealm_HealAfterLoss
    goto_if_ne VAR_RESULT, B_OUTCOME_DREW, RustyRealm_RetryNotice
RustyRealm_HealAfterLoss:
    special HealPlayerParty
RustyRealm_RetryNotice:
    msgbox RustyRealm_RetryText, MSGBOX_DEFAULT
    goto RustyRealm_Release

RustyRealm_Shop::
    lockall
    msgbox RustyRealm_ShopText, MSGBOX_DEFAULT
    pokemart RustyRealm_ShopStock
    goto RustyRealm_Release

    .align 2
RustyRealm_ShopStock:
    .2byte ITEM_RUSTED_STONE
    .2byte ITEM_POKE_BALL
    .2byte ITEM_ULTRA_BALL
    .2byte ITEM_POTION
    pokemartlistend

RustyRealm_Welcome::
    msgbox RustyRealm_WelcomeText, MSGBOX_SIGN
    goto RustyRealm_Release

RustyRealm_Resident::
    msgbox RustyRealm_ResidentText, MSGBOX_SIGN
    goto RustyRealm_Release

RustyRealm_StoneResident::
    msgbox RustyRealm_StoneText, MSGBOX_SIGN
    goto RustyRealm_Release

RustyRealm_CastleResident::
    goto_if_set FLAG_RUSTY_DONE, RustyRealm_PeacefulResident
    msgbox RustyRealm_CastleText, MSGBOX_SIGN
    goto RustyRealm_Release

RustyRealm_PeacefulResident:
    msgbox RustyRealm_PeacefulText, MSGBOX_SIGN

RustyRealm_Release:
    closemessage
    releaseall
RustyRealm_End:
    end

RustyRealm_LockedText:
    .string "The Rusty Realm portal will open\n"
    .string "when peace comes to the Underworld.$"
RustyRealm_WelcomeText:
    .string "Welcome to the Rusty Realm. This\n"
    .string "is where PeaceLand's robots and\l"
    .string "other beings go when they die.$"
RustyRealm_ResidentText:
    .string "We still look after each other\n"
    .string "here. Some of us even remember\l"
    .string "our old lives in PeaceLand.$"
RustyRealm_StoneText:
    .string "A Maw loses its rust when it\n"
    .string "crosses back into PeaceLand.\p"
    .string "A Rusted Stone can give a Maw\n"
    .string "a form that stays with it.$"
RustyRealm_CastleText:
    .string "GhostKing locked our guardian,\n"
    .string "Legendary Machine, in the castle.\p"
    .string "The Ghosties near the castle are\n"
    .string "scared of him too.$"
RustyRealm_PeacefulText:
    .string "Alhamdulilah! Our guardian is\n"
    .string "free, and the castle is quiet.$"
RustyRealm_CellLockedText:
    .string "GhostKing's lock holds the cell\n"
    .string "shut. Capture him to release it.$"
RustyRealm_RescueText:
    .string "Legendary Machine is free!\p"
    .string "De-Rusters are now available\n"
    .string "at the regular RoboMart.$"
RustyRealm_GhostChallenge:
    .string "GHOSTKING: This realm belongs to\n"
    .string "me now! You want the guardian?\l"
    .string "Get past my Ghosties and me!$"
RustyRealm_GhostDefeated:
    .string "My whole team lost?!$"
RustyRealm_GhostRetort:
    .string "GHOSTKING: The guardian stays\n"
    .string "behind bars while I'm free!$"
RustyRealm_GhostOffer:
    .string "Battle GhostKing and capture\n"
    .string "him with a Board?$"
RustyRealm_GhostCaughtText:
    .string "GhostKing was captured! The\n"
    .string "guardian's cell can now open.$"
RustyRealm_MachineOffer:
    .string "I guess since GhostKing isn't\n"
    .string "around, I don't have to protect\l"
    .string "here anymore!\p"
    .string "Want me to join your party?$"
RustyRealm_MachineChallenge:
    .string "Fight me to prove your worth!$"
RustyRealm_MachineWait:
    .string "Okay! I'll be here! Come back\n"
    .string "whenever you need me! I'm always\l"
    .string "ready to fight'cha!$"
RustyRealm_MachineCaughtText:
    .string "Legendary Machine joined your\n"
    .string "ROBOMON after a fair fight!$"
RustyRealm_RetryText:
    .string "You can come back and try\n"
    .string "the battle again.$"
RustyRealm_ShopText:
    .string "Welcome. We stock Rusted Stones\n"
    .string "found only in this realm.$"
