MiningVille_Castle_Cafeteria_MapScripts::
    map_script MAP_SCRIPT_ON_TRANSITION, MiningVille_Castle_ResetTemp
    .byte 0

MiningVille_Castle_CafeteriaExit::
    lockall
    warp MAP_MINING_VILLE_CASTLE_HALL, 26, 16
    waitstate
    end

MiningVille_Castle_SecretNote::
    lockall
    msgbox MiningVille_Castle_SecretNoteText, MSGBOX_SIGN
    closemessage
    setflag FLAG_MININGVILLE_CAFETERIA_NOTE_READ
    releaseall
    end

MiningVille_Castle_SecretNoteText:
    .string "THE BASEMENT. THE DOOR.\n"
    .string "HELP US.$"
