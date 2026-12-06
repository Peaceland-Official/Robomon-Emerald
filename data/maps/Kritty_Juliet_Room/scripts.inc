Kritty_Juliet_Room_MapScripts::
    map_script MAP_SCRIPT_ON_FRAME_TABLE, Kritty_Juliet_Room_OnFrame
    .byte 0

Kritty_Juliet_Room_OnFrame:
    map_script_2 VAR_TEMP_1, 0, Kritty_Juliet_Room_Cutscene
    .2byte 0

Kritty_Juliet_Room_Cutscene:
    setvar VAR_TEMP_1, 1
    goto_if_set FLAG_KRITTY_EARPIECE, Kritty_End
    lockall
    applymovement LOCALID_PLAYER, Kritty_Juliet_Room_Hide
    waitmovement LOCALID_PLAYER
    msgbox Kritty_Juliet_Room_Darling, MSGBOX_DEFAULT
    msgbox Kritty_Juliet_Room_Donuts, MSGBOX_DEFAULT
    applymovement LOCALID_KRITTY_BED_SHADOW, Kritty_Dungeon_FaceDown
    waitmovement LOCALID_KRITTY_BED_SHADOW
    msgbox Kritty_Juliet_Room_Order, MSGBOX_DEFAULT
    closemessage
    applymovement LOCALID_KRITTY_BED_GUARD_LEFT, Kritty_Juliet_Room_Scramble
    applymovement LOCALID_KRITTY_BED_GUARD_RIGHT, Kritty_Juliet_Room_Scramble
    msgbox Kritty_Juliet_Room_Game, MSGBOX_DEFAULT
    msgbox Kritty_Juliet_Room_Sorry, MSGBOX_DEFAULT
    msgbox Kritty_Juliet_Room_RollsEyes, MSGBOX_DEFAULT
    warp MAP_KRITTY_DUNGEON, 7, 4
    waitstate
    end

Kritty_Juliet_Room_Scramble:
    walk_fast_down
    walk_fast_down
    walk_fast_down
    step_end
Kritty_Juliet_Room_Hide:
    set_invisible
    step_end

Kritty_Juliet_Room_Darling:
    .string "King Shadow VI: Darling! Would\n"
    .string "you like anything to eat?$"

Kritty_Juliet_Room_Donuts:
    .string "Juliet: Gimme donuts.$"

Kritty_Juliet_Room_Order:
    .string "King Shadow VI: YOU HEARD HER!\n"
    .string "GET HER DONUTS!$"

Kritty_Juliet_Room_Game:
    .string "Juliet: DADDY SHUT UP! I’M TRYNA\n"
    .string "BEAT MA GAME!$"

Kritty_Juliet_Room_Sorry:
    .string "King Shadow VI: I’m so sorry, my\n"
    .string "princess! You play your game in\p"
    .string "peace!$"

Kritty_Juliet_Room_RollsEyes:
    .string "Juliet: (Rolls eyes) Yeah, yeah,\n"
    .string "whatever daddy, hurry wit ma\p"
    .string "donuts, already!$"

Kritty_ExitBedroom::
    lockall
    warp MAP_KRITTY_HALL, 10, 3
    waitstate
    end
