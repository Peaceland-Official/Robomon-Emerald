Skylands_Destroyed_MapScripts::
    map_script MAP_SCRIPT_ON_FRAME_TABLE, Skylands_Destroyed_OnFrame
    .byte 0

Skylands_Destroyed_OnFrame:
    map_script_2 VAR_TEMP_1, 0, Skylands_FirstLanding
    .2byte 0

Skylands_FirstLanding:
    setvar VAR_TEMP_1, 1
    goto_if_set FLAG_SKYLANDS_PALACE_BRIEFED, Skylands_Quiet
    goto_if_set FLAG_SKYLANDS_LIBERATED, Skylands_WarpRestored
    lockall
    msgbox Skylands_EscortInstruction, MSGBOX_DEFAULT
    closemessage
    applymovement LOCALID_SKY_ESCORT, Skylands_LeadToPalace
    applymovement LOCALID_PLAYER, Skylands_FollowToPalace
    waitmovement 0
    goto Skylands_WarpPalace

Skylands_LeadToPalace:
    walk_up
    walk_up
    walk_up
    walk_up
    walk_up
    walk_up
    walk_up
    walk_up
    walk_up
    walk_up
    walk_up
    walk_up
    walk_up
    step_end
Skylands_FollowToPalace:
    walk_up
    walk_up
    walk_up
    walk_up
    walk_up
    walk_up
    walk_up
    walk_up
    walk_up
    walk_up
    walk_up
    walk_up
    walk_up
    step_end

Skylands_AskEscort::
    lockall
    goto_if_set FLAG_SKYLANDS_PALACE_BRIEFED, Skylands_Return
    msgbox Skylands_EscortInstruction, MSGBOX_DEFAULT
    goto Skylands_WarpPalace

Skylands_EscortInstruction:
    .string "Sprit: This way to the royal\n"
    .string "palace.$"

Skylands_EnterPalace::
    lockall
Skylands_WarpPalace:
    warp MAP_SKYLANDS_PALACE, 8, 11
    waitstate
    end

Skylands_Quiet:
    end
