MiningVille_Arrival_MapScripts::
    map_script MAP_SCRIPT_ON_TRANSITION, MiningVille_Arrival_OnTransition
    map_script MAP_SCRIPT_ON_FRAME_TABLE, MiningVille_Arrival_OnFrame
    .byte 0

MiningVille_Arrival_OnTransition:
    setvar VAR_TEMP_1, 0
    goto_if_set FLAG_MININGVILLE_JUSWER_WARNED, MiningVille_Arrival_End
    setvar VAR_TEMP_1, 1
MiningVille_Arrival_End:
    end

MiningVille_Arrival_OnFrame:
    map_script_2 VAR_TEMP_1, 1, MiningVille_Arrival_MeetJuswer
    .2byte 0

MiningVille_Arrival_MeetJuswer:
    setvar VAR_TEMP_1, 0
    getplayerxy VAR_0x8004, VAR_0x8005
    goto_if_ne VAR_0x8004, 16, MiningVille_Arrival_End
    goto_if_ne VAR_0x8005, 14, MiningVille_Arrival_End
    lockall
    applymovement LOCALID_PLAYER, MiningVille_Arrival_FaceJuswer
    waitmovement LOCALID_PLAYER
    goto MiningVille_Arrival_Welcome

MiningVille_Arrival_FaceJuswer:
    face_left
    step_end

MiningVille_Arrival_Juswer::
    lockall
    faceplayer
MiningVille_Arrival_Welcome:
    msgbox MiningVille_Arrival_JuswerGreeting, MSGBOX_DEFAULT
    call MiningVille_Arrival_GiveMap
    closemessage
    applymovement LOCALID_MININGVILLE_JUSWER, MiningVille_Arrival_JuswerRuns
    waitmovement LOCALID_MININGVILLE_JUSWER
    setflag FLAG_MININGVILLE_JUSWER_WARNED
    removeobject LOCALID_MININGVILLE_JUSWER
    releaseall
    end

MiningVille_Arrival_GiveMap:
    checkitem ITEM_WORLD_MAP
    goto_if_eq VAR_RESULT, TRUE, MiningVille_Arrival_Return
    additem ITEM_WORLD_MAP, 1
    goto_if_eq VAR_RESULT, FALSE, MiningVille_Arrival_Return
    setflag FLAG_ROBOMON_WORLD_MAP_RECEIVED
    playse SE_SUCCESS
    msgbox MiningVille_Arrival_MapReceived, MSGBOX_DEFAULT
MiningVille_Arrival_Return:
    return

MiningVille_Arrival_JuswerRuns:
    walk_faster_up
    walk_faster_up
    walk_faster_up
    walk_faster_up
    walk_faster_right
    walk_faster_up
    face_up
    step_end

MiningVille_Arrival_CastleDoor::
    lockall
    call_if_unset FLAG_MININGVILLE_JUSWER_WARNED, MiningVille_Arrival_GiveMap
    warp MAP_MINING_VILLE_CASTLE_HALL, 32, 26
    waitstate
    end

MiningVille_Arrival_MapReceived:
    .string "Obtained the WORLD MAP!$"

MiningVille_Arrival_JuswerGreeting:
    .string "Oh hey! A guest!\p"
    .string "(Whispers) We need your help!\p"
    .string "(Normal voice) Oh! I’ve got to\n"
    .string "go now!\p"
    .string "Come inside! Enjoy your stay!$"
