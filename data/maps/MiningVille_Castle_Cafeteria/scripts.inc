MiningVille_Castle_Cafeteria_MapScripts::
    map_script MAP_SCRIPT_ON_TRANSITION, MiningVille_Castle_ResetTemp
    .byte 0

MiningVille_Castle_CafeteriaExit::
    lockall
    warp MAP_MINING_VILLE_CASTLE_HALL, 31, 13
    waitstate
    end

MiningVille_Castle_SecretNote::
    msgbox MiningVille_Castle_SecretNoteText, MSGBOX_SIGN
    end

MiningVille_Castle_SecretNoteText:
    .string "A note has been left here.\p"
    .string "The miners are trapped beneath\n"
    .string "the castle. Find the hidden\n"
    .string "stairs. Please help us!$"
