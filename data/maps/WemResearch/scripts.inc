    .equ POSTGAME_SMALL_HATCH, 679
    .equ POSTGAME_RIFT_TILE, 672
    .equ POSTGAME_RIFT_CLOSED_FLOOR, 689

Postgame_Jaden::
    msgbox Postgame_JadenFarewellText, MSGBOX_DEFAULT
    closemessage
    setflag FLAG_POSTGAME_JADEN_FAREWELL
    setflag FLAG_HIDE_ETTY_JADEN
    removeobject LOCALID_ETTY_JADEN
    release
    end

Postgame_Wem::
    goto_if_unset FLAG_POSTGAME_JADEN_FAREWELL, Postgame_WemWait
    goto_if_set FLAG_POSTGAME_WEM_BRIEFED, Postgame_WemReminder
    msgbox Postgame_WemBriefingText, MSGBOX_DEFAULT
    closemessage
    setflag FLAG_POSTGAME_WEM_BRIEFED
    call Postgame_DrawDoor
    special DrawWholeMapView
    release
    end

Postgame_WemWait:
    msgbox Postgame_WemWaitText, MSGBOX_DEFAULT
    release
    end

Postgame_WemReminder:
    msgbox Postgame_WemReminderText, MSGBOX_DEFAULT
    release
    end

Postgame_LabDoorOnLoad::
    goto_if_set FLAG_FORCE_TIME_RIFT_OPEN, Postgame_RestoreLabBackDoor
    call_if_set FLAG_POSTGAME_WEM_BRIEFED, Postgame_DrawDoor
    end

Postgame_RestoreLabBackDoor:
    @ Remove the old portal tiles even when loading a save made in the lab.
    setmetatile 8, 0, 0x209, TRUE
    setmetatile 10, 0, 0x208, TRUE
    setmetatile 8, 1, 0x20D, TRUE
    setmetatile 10, 1, 0x20A, TRUE
    call Postgame_DrawDoor
    end

Postgame_DrawTimeRift:
    setmetatile 8, 0, 673, TRUE
    setmetatile 9, 0, 674, TRUE
    setmetatile 10, 0, 675, TRUE
    setmetatile 8, 1, 676, TRUE
    setmetatile 9, 1, 677, TRUE
    setmetatile 10, 1, 678, TRUE
    return

Postgame_DrawDoor:
    setmetatile 9, 0, 0x208, TRUE
    setmetatile 9, 1, POSTGAME_SMALL_HATCH, TRUE
    setmetatile 9, 2, 514, FALSE
    return

Postgame_BackDoor::
    goto_if_set FLAG_FORCE_TIME_RIFT_OPEN, Postgame_EnterResearch
    goto_if_unset FLAG_POSTGAME_WEM_BRIEFED, Postgame_BackDoorInactive
Postgame_EnterResearch:
    lockall
    warp MAP_WEM_RESEARCH, 6, 11
    waitstate
    end

Postgame_TouchTimeRift::
    goto_if_unset FLAG_FORCE_TIME_RIFT_OPEN, Postgame_BackDoorInactive
    lockall
    msgbox Postgame_EnterTimeRiftText, MSGBOX_YESNO
    goto_if_ne VAR_RESULT, YES, ForceStadium_Release
    closemessage
    setflag FLAG_FORCE_RIFT_FROM_WEM_RESEARCH
    warp MAP_TIME_RIFT, 9, 11
    waitstate
    end

Postgame_EnterTimeRiftText:
    .string "Enter the Time Rift?$"

Postgame_BackDoorInactive:
    end

WemResearch_MapScripts::
    map_script MAP_SCRIPT_ON_LOAD, Postgame_ResearchOnLoad
    map_script MAP_SCRIPT_ON_TRANSITION, Postgame_ResearchOnTransition
    .byte 0

Postgame_ResearchOnLoad:
    call_if_set FLAG_FORCE_TIME_RIFT_OPEN, Postgame_DrawTimeRift
    call ForceFinale_CheckAllCaught
    goto_if_eq VAR_RESULT, TRUE, Postgame_RemoveForcesRift
    goto_if_unset FLAG_POSTGAME_RIFT_OPEN, Postgame_ResearchLoadDone
    setmetatile 7, 4, POSTGAME_RIFT_TILE, TRUE
Postgame_ResearchLoadDone:
    end

Postgame_RemoveForcesRift:
    @ Overwrite the old rift and its collision on continued saves too.
    setmetatile 7, 4, POSTGAME_RIFT_CLOSED_FLOOR, FALSE
    end

Postgame_ResearchOnTransition:
    goto_if_unset FLAG_POSTGAME_RIFT_OPEN, Postgame_ResearchLoadDone
    setobjectxyperm LOCALID_POSTGAME_TECH, 4, 4
    end

Postgame_ExitResearch::
    lockall
    warp MAP_LITTLEROOT_TOWN_PROFESSOR_BIRCHS_LAB, 9, 2
    waitstate
    end

Postgame_ResearchWem::
    lock
    faceplayer
    call ForceFinale_CheckAllCaught
    goto_if_eq VAR_RESULT, TRUE, Postgame_ForcesRiftClosedDialogue
    goto_if_set FLAG_POSTGAME_RIFT_OPEN, Postgame_WemAfterOpening
    msgbox Postgame_AskScientistText, MSGBOX_DEFAULT
    release
    end

Postgame_WemAfterOpening:
    msgbox Postgame_RiftIsReadyText, MSGBOX_DEFAULT
    release
    end

Postgame_LabBriefing::
    lockall
    applywaitmovement LOCALID_POSTGAME_LEAD, Postgame_FacePlayer
    call ForceFinale_CheckAllCaught
    goto_if_eq VAR_RESULT, TRUE, Postgame_ForcesRiftClosedDialogue
    goto_if_set FLAG_POSTGAME_RIFT_OPEN, Postgame_ResearchRepeat
    msgbox Postgame_ReadingsText, MSGBOX_DEFAULT
    closemessage
    applywaitmovement LOCALID_POSTGAME_TECH, Postgame_FacePlayer
    msgbox Postgame_DiscoveryText, MSGBOX_DEFAULT
    closemessage
    applywaitmovement LOCALID_POSTGAME_TECH, Postgame_OperateComputer
    playse SE_SELECT
    delay 20
    playse SE_WARP_IN
    setmetatile 7, 4, POSTGAME_RIFT_TILE, TRUE
    special DrawWholeMapView
    delay 40
    msgbox Postgame_WemRiftText, MSGBOX_DEFAULT
    closemessage
    applymovement LOCALID_POSTGAME_LEAD, Postgame_FacePlayer
    applymovement LOCALID_POSTGAME_TECH, Postgame_FacePlayer
    applywaitmovement LOCALID_POSTGAME_WEM, Postgame_FacePlayer
    delay 30
    setflag FLAG_POSTGAME_RIFT_OPEN
    setobjectxyperm LOCALID_POSTGAME_TECH, 4, 4
    releaseall
    end

Postgame_ResearchRepeat:
    msgbox Postgame_ResearchRepeatText, MSGBOX_DEFAULT
    releaseall
    end

Postgame_ForcesRiftClosedDialogue:
    msgbox Postgame_ForcesRiftClosedText, MSGBOX_DEFAULT
    releaseall
    end

Postgame_EnterRift::
    call ForceFinale_CheckAllCaught
    goto_if_eq VAR_RESULT, TRUE, Postgame_BackDoorInactive
    goto_if_unset FLAG_POSTGAME_RIFT_OPEN, Postgame_BackDoorInactive
    lockall
    warp MAP_REALM_OF_FORCES, 11, 17
    waitstate
    end

Postgame_FacePlayer:
    face_player
    step_end

Postgame_OperateComputer:
    walk_up
    face_up
    step_end

Postgame_JadenFarewellText:
    .string "JADEN: Great job!\n"
    .string "That's all the realms!\p"
    .string "You should head back to\n"
    .string "Professor Wem. I think he has\l"
    .string "something to talk about.\p"
    .string "I guess I'll see you sometime\n"
    .string "later. I'm sure our paths will\l"
    .string "cross again.\p"
    .string "I hope my help made a difference.\n"
    .string "I'll see you around. Bye-bye!$"

Postgame_WemWaitText:
    .string "PROF. WEM: Jaden was waiting for\n"
    .string "you outside your house.$"

Postgame_WemBriefingText:
    .string "PROF. WEM: Great job!\n"
    .string "That's all the realms. I think.\p"
    .string "Our scientists picked up some\n"
    .string "strange readings. They think\l"
    .string "there might be another realm.\p"
    .string "Come and check the back door.\n"
    .string "Our scientists are through there.$"

Postgame_WemReminderText:
    .string "PROF. WEM: The scientists are\n"
    .string "through the back door.$"

Postgame_AskScientistText:
    .string "PROF. WEM: Go on. Ask the\n"
    .string "scientists what they found.$"

Postgame_ReadingsText:
    .string "SCIENTIST: We think we've found\n"
    .string "another realm with more ROBOMON.\p"
    .string "We've picked up at least ten\n"
    .string "different signals so far.$"

Postgame_DiscoveryText:
    .string "SCIENTIST: Guys, I think I found\n"
    .string "something!$"

Postgame_WemRiftText:
    .string "PROF. WEM: Well, guys, I think\n"
    .string "we all know who should go inside.$"

Postgame_RiftIsReadyText:
    .string "PROF. WEM: Go in when you're\n"
    .string "ready, {PLAYER}.$"

Postgame_ResearchRepeatText:
    .string "SCIENTIST: The portal is holding.\n"
    .string "You can go through whenever\l"
    .string "you're ready.$"

Postgame_Tech::
    lock
    faceplayer
    call ForceFinale_CheckAllCaught
    goto_if_eq VAR_RESULT, TRUE, Postgame_ForcesRiftClosedDialogue
    goto_if_set FLAG_POSTGAME_RIFT_OPEN, Postgame_TechAfterRift
    msgbox Postgame_TechText, MSGBOX_DEFAULT
    release
    end

Postgame_TechAfterRift:
    msgbox Postgame_ResearchRepeatText, MSGBOX_DEFAULT
    release
    end

Postgame_TechText:
    .string "SCIENTIST: I'm checking the signal.\n"
    .string "My colleague can fill you in.$"

Postgame_ForcesRiftClosedText:
    .string "You caught all ten Forces.\nThe portal to their realm closed.$"
