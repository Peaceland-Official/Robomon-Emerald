Kritty_Docks_MapScripts::
    map_script MAP_SCRIPT_ON_FRAME_TABLE, Kritty_Docks_OnFrame
    .byte 0

Kritty_Docks_OnFrame:
    map_script_2 VAR_TEMP_1, 0, Kritty_Docks_CheckArrival
    .2byte 0

Kritty_Docks_CheckArrival:
    setvar VAR_TEMP_1, 1
    goto_if_set FLAG_KRITTY_ARRIVED, Kritty_End
    lockall
    applymovement LOCALID_PLAYER, Kritty_FaceUp
    waitmovement LOCALID_PLAYER
    msgbox Kritty_Docks_Whisper, MSGBOX_DEFAULT
    call Kritty_BufferPronouns
    msgbox Kritty_Docks_ShadowWhisper, MSGBOX_DEFAULT
    msgbox Kritty_Docks_ShadowOrders, MSGBOX_DEFAULT
    msgbox Kritty_Docks_Guards, MSGBOX_DEFAULT
    closemessage
    applymovement LOCALID_KRITTY_DOCK_SHADOW, Kritty_Docks_ShadowLeaves
    applymovement LOCALID_KRITTY_DOCK_GUARD, Kritty_Docks_GuardLeads
    applymovement LOCALID_PLAYER, Kritty_Docks_PlayerEscorted
    applymovement LOCALID_KRITTY_DOCK_REAR, Kritty_Docks_PlayerEscorted
    waitmovement LOCALID_PLAYER
    setflag FLAG_KRITTY_ARRIVED
    warp MAP_KRITTY_DUNGEON, 7, 4
    waitstate
    end

Kritty_FaceUp:
    face_up
    step_end
Kritty_Docks_ShadowLeaves:
    walk_fast_up
    walk_fast_up
    walk_fast_up
    step_end
Kritty_Docks_GuardLeads:
    walk_up
    walk_left
    walk_up
    step_end
Kritty_Docks_PlayerEscorted:
    walk_up
    walk_up
    walk_up
    step_end

Kritty_Docks_Sailor::
    lock
    faceplayer
    msgbox Kritty_Docks_Return, MSGBOX_YESNO
    goto_if_ne VAR_RESULT, YES, Kritty_Release
    warp MAP_MINING_VILLE_CASTLE_HALL, 30, 26
    waitstate
    end

Kritty_BufferPronouns:
    checkplayergender
    goto_if_eq VAR_RESULT, FEMALE, Kritty_BufferFeminine
    bufferstring STR_VAR_1, Kritty_Him
    bufferstring STR_VAR_2, Kritty_His
    bufferstring STR_VAR_3, Kritty_HeCaps
    return
Kritty_BufferFeminine:
    bufferstring STR_VAR_1, Kritty_Her
    bufferstring STR_VAR_2, Kritty_Her
    bufferstring STR_VAR_3, Kritty_SheCaps
    return
Kritty_Him:
    .string "him$"
Kritty_His:
    .string "his$"
Kritty_Her:
    .string "her$"
Kritty_HeCaps:
    .string "HE$"
Kritty_SheCaps:
    .string "SHE$"

Kritty_Release:
    releaseall
Kritty_End:
    end

Kritty_Docks_Whisper:
    .string "Guard: (Whispers) This is that\n"
    .string "kid who rusted King Prower, Your\p"
    .string "Majesty!$"

Kritty_Docks_ShadowWhisper:
    .string "King Shadow VI: (Whispers)\n"
    .string "Seriously?! What’s a loser like\p"
    .string "{STR_VAR_1} doing here?!$"

Kritty_Docks_ShadowOrders:
    .string "King Shadow VI: (Clears throat)\n"
    .string "Welcome! Guest of honour! Honour\p"
    .string "of killing my owner?! AND YOU\n"
    .string "THINK YOU CAN JUST WALTZ IN\p"
    .string "HERE?!!!! YOU SHALL BE PUNISHED!\n"
    .string "GUARDS! Throw this… THING into\p"
    .string "the DUNGEONS, IMMEDIATELY,\n"
    .string "whilst I decide {STR_VAR_2}\p"
    .string "punishment!!!$"

Kritty_Docks_Guards:
    .string "Guards: Yes, Your Highness!$"

Kritty_Docks_Return:
    .string "Boatman: Ready to go back to\n"
    .string "MiningVille?$"

Kritty_EnterCastle::
    lockall
    warp MAP_KRITTY_HALL, 10, 12
    waitstate
    end
