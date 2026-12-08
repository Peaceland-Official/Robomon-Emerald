EttyNorthGate_MapScripts::
    map_script MAP_SCRIPT_ON_TRANSITION, EttyNorthGate_OnTransition
    .byte 0

EttyNorthGate_OnTransition:
    goto_if_unset FLAG_ETERNAL_GATE_OPEN, EttyNorthGate_TransitionDone
    setobjectxyperm LOCALID_ETERNAL_GATE_GUARD, 16, 8
    setobjectmovementtype LOCALID_ETERNAL_GATE_GUARD, MOVEMENT_TYPE_FACE_DOWN
EttyNorthGate_TransitionDone:
    end

EttyNorthGate_TalkGuard::
    lock
    faceplayer
    goto_if_set FLAG_ETERNAL_GATE_OPEN, EttyNorthGate_AlreadyOpen
    goto_if_set FLAG_CORRUPTED_BOSS_CAUGHT, EttyNorthGate_Ready
    goto_if_unset FLAG_ETERNAL_NORTH_LEAD, EttyNorthGate_Locked
EttyNorthGate_Ready:
    checkitem ITEM_CHICKEN, 1
    goto_if_eq VAR_RESULT, TRUE, EttyNorthGate_OfferChicken
    setflag FLAG_ETERNAL_GATE_HUNGRY
    msgbox EttyNorthGate_HungryText, MSGBOX_DEFAULT
    goto EttyNorthGate_Release

EttyNorthGate_OfferChicken:
    msgbox EttyNorthGate_OfferText, MSGBOX_YESNO
    goto_if_ne VAR_RESULT, YES, EttyNorthGate_Release
    removeitem ITEM_CHICKEN, 1
    goto_if_eq VAR_RESULT, FALSE, EttyNorthGate_Release
    setflag FLAG_ETERNAL_GATE_OPEN
    msgbox EttyNorthGate_ThanksText, MSGBOX_DEFAULT
    closemessage
    applywaitmovement LOCALID_ETERNAL_GATE_GUARD, EttyNorthGate_GuardAside
    setobjectxyperm LOCALID_ETERNAL_GATE_GUARD, 16, 8
    goto EttyNorthGate_Release

EttyNorthGate_GuardAside:
    walk_up
    walk_up
    walk_right
    face_down
    step_end

EttyNorthGate_Locked:
    msgbox EttyNorthGate_LockedText, MSGBOX_DEFAULT
    goto EttyNorthGate_Release

EttyNorthGate_AlreadyOpen:
    msgbox EttyNorthGate_OpenText, MSGBOX_DEFAULT
EttyNorthGate_Release:
    closemessage
    release
    end

EttyNorthGate_YellowPortal::
    lockall
    goto_if_unset FLAG_ETERNAL_GATE_OPEN, EttyNorthGate_PortalLocked
    warp MAP_ETERNAL_DESERT, 40, 48
    waitstate
    end

EttyNorthGate_PortalLocked:
    msgbox EttyNorthGate_LockedText, MSGBOX_DEFAULT
    releaseall
    end

EttyNorthGate_ReturnToEtty::
    warp MAP_ETTY, 26, 2
    waitstate
    end

EttyNorthGate_HungryText:
    .string "Man, am I hungry.\p"
    .string "If only I had some chicken.$"

EttyNorthGate_OfferText:
    .string "Give the chicken to the gate guard?$"

EttyNorthGate_ThanksText:
    .string "Oh, thank you so much.\p"
    .string "I think I'll just let you through.$"

EttyNorthGate_LockedText:
    .string "This gate is closed.\n"
    .string "No trespassing.$"

EttyNorthGate_OpenText:
    .string "The yellow portal is up ahead.\n"
    .string "Be careful out there.$"
