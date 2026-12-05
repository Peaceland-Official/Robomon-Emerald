MiningVille_Arrival_MapScripts::
    map_script MAP_SCRIPT_ON_TRANSITION, MiningVille_Arrival_OnTransition
    map_script MAP_SCRIPT_ON_FRAME_TABLE, MiningVille_Arrival_OnFrame
    .byte 0

MiningVille_Arrival_OnTransition:
    setvar VAR_TEMP_0, 0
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
    goto_if_ne VAR_0x8004, 10, MiningVille_Arrival_End
    goto_if_ne VAR_0x8005, 11, MiningVille_Arrival_End
    lockall
    applymovement LOCALID_PLAYER, MiningVille_Arrival_FaceJuswer
    waitmovement LOCALID_PLAYER
    call MiningVille_Arrival_MapAndWarning
    releaseall
    end

MiningVille_Arrival_FaceJuswer:
    face_left
    step_end

MiningVille_Arrival_Juswer::
    lock
    faceplayer
    call MiningVille_Arrival_MapAndWarning
    release
    end

MiningVille_Arrival_MapAndWarning:
    checkitem ITEM_WORLD_MAP
    goto_if_eq VAR_RESULT, TRUE, MiningVille_Arrival_Warning
    additem ITEM_WORLD_MAP, 1
    goto_if_eq VAR_RESULT, FALSE, MiningVille_Arrival_Warning
    setflag FLAG_ROBOMON_WORLD_MAP_RECEIVED
    playse SE_SUCCESS
    msgbox MiningVille_Arrival_MapReceived, MSGBOX_DEFAULT

MiningVille_Arrival_Warning:
    setflag FLAG_MININGVILLE_JUSWER_WARNED
    msgbox MiningVille_Arrival_JuswerWarning, MSGBOX_DEFAULT
    return

MiningVille_Arrival_CastleDoor::
    lockall
    call_if_unset FLAG_MININGVILLE_JUSWER_WARNED, MiningVille_Arrival_MapAndWarning
    warp MAP_MINING_VILLE_CASTLE_HALL, 32, 26
    waitstate
    end

MiningVille_Arrival_MapReceived:
    .string "Obtained the WORLD MAP!$"

MiningVille_Arrival_JuswerWarning:
    .string "King Prower is forcing us to\n"
    .string "mine in these dungeons!$"
