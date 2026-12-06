Kritty_Dungeon_MapScripts::
    map_script MAP_SCRIPT_ON_TRANSITION, Kritty_Dungeon_OnTransition
    map_script MAP_SCRIPT_ON_FRAME_TABLE, Kritty_Dungeon_OnFrame
    .byte 0

Kritty_Dungeon_OnTransition:
    setflag FLAG_HIDE_KRITTY_SEARCH_PARTY
    goto_if_unset FLAG_KRITTY_ESCAPED, Kritty_End
    goto_if_set FLAG_KRITTY_SEARCH_SCENE, Kritty_End
    clearflag FLAG_HIDE_KRITTY_SEARCH_PARTY
    end

Kritty_Dungeon_OnFrame:
    map_script_2 VAR_TEMP_1, 0, Kritty_Dungeon_CheckScene
    .2byte 0

Kritty_Dungeon_CheckScene:
    setvar VAR_TEMP_1, 1
    goto_if_set FLAG_KRITTY_ESCAPED, Kritty_Dungeon_SearchScene
    goto_if_set FLAG_KRITTY_EARPIECE, Kritty_End
    lockall
    goto_if_set FLAG_KRITTY_BEDROOM_SCENE, Kritty_Dungeon_Jaden
    applymovement LOCALID_PLAYER, Kritty_Dungeon_FaceDown
    waitmovement LOCALID_PLAYER
    msgbox Kritty_Dungeon_ShadowQuestions, MSGBOX_DEFAULT
Kritty_Dungeon_Choose:
    multichoice 0, 6, MULTI_KRITTY_PROWER, TRUE
    goto_if_eq VAR_RESULT, 1, Kritty_Dungeon_AnswerTwo
    goto_if_eq VAR_RESULT, 2, Kritty_Dungeon_AnswerThree
    msgbox Kritty_Dungeon_AnswerOneText, MSGBOX_DEFAULT
    msgbox Kritty_Dungeon_ReplyOne, MSGBOX_DEFAULT
    goto Kritty_Dungeon_Leave
Kritty_Dungeon_AnswerTwo:
    msgbox Kritty_Dungeon_AnswerTwoText, MSGBOX_DEFAULT
    msgbox Kritty_Dungeon_ReplyTwo, MSGBOX_DEFAULT
    goto Kritty_Dungeon_Leave
Kritty_Dungeon_AnswerThree:
    msgbox Kritty_Dungeon_AnswerThreeText, MSGBOX_DEFAULT
    msgbox Kritty_Dungeon_ReplyThree, MSGBOX_DEFAULT
Kritty_Dungeon_Leave:
    msgbox Kritty_Dungeon_VisitJuliet, MSGBOX_DEFAULT
    setflag FLAG_KRITTY_BEDROOM_SCENE
    warp MAP_KRITTY_JULIET_ROOM, 7, 4
    waitstate
    end

Kritty_Dungeon_Jaden:
    msgbox Kritty_Dungeon_Vents, MSGBOX_DEFAULT
    playse SE_SUCCESS
    msgbox Kritty_Dungeon_Earpiece, MSGBOX_DEFAULT
    msgbox Kritty_Dungeon_JadenTask, MSGBOX_DEFAULT
    setflag FLAG_KRITTY_EARPIECE
    goto Kritty_Release

Kritty_Dungeon_Barrel::
    lockall
    goto_if_unset FLAG_KRITTY_EARPIECE, Kritty_Release
    setflag FLAG_KRITTY_BARREL
    goto Kritty_Dungeon_Nothing
Kritty_Dungeon_Plate::
    lockall
    goto_if_unset FLAG_KRITTY_BARREL, Kritty_Dungeon_Nothing
    setflag FLAG_KRITTY_PLATE
Kritty_Dungeon_Nothing:
    msgbox Kritty_Dungeon_FoundNothing, MSGBOX_DEFAULT
    goto Kritty_Release
Kritty_Dungeon_Bed::
    lockall
    goto_if_set FLAG_KRITTY_ESCAPED, Kritty_Release
    goto_if_set FLAG_KRITTY_DIARY, Kritty_Dungeon_Sleep
    goto_if_unset FLAG_KRITTY_PLATE, Kritty_Dungeon_Nothing
    msgbox Kritty_Dungeon_FoundNothing, MSGBOX_DEFAULT
    closemessage
    applymovement LOCALID_PLAYER, Kritty_Dungeon_FindDiary
    waitmovement LOCALID_PLAYER
    msgbox Kritty_Dungeon_DiaryFound, MSGBOX_DEFAULT
    msgbox Kritty_Dungeon_Diary0, MSGBOX_DEFAULT
    msgbox Kritty_Dungeon_Diary1, MSGBOX_DEFAULT
    msgbox Kritty_Dungeon_Diary2, MSGBOX_DEFAULT
    msgbox Kritty_Dungeon_Diary3, MSGBOX_DEFAULT
    msgbox Kritty_Dungeon_Diary4, MSGBOX_DEFAULT
    msgbox Kritty_Dungeon_Diary5, MSGBOX_DEFAULT
    msgbox Kritty_Dungeon_Diary6, MSGBOX_DEFAULT
    msgbox Kritty_Dungeon_Diary7, MSGBOX_DEFAULT
    msgbox Kritty_Dungeon_Diary8, MSGBOX_DEFAULT
    msgbox Kritty_Dungeon_Diary9, MSGBOX_DEFAULT
    msgbox Kritty_Dungeon_TellJaden, MSGBOX_DEFAULT
    msgbox Kritty_Dungeon_JadenRest, MSGBOX_DEFAULT
    setflag FLAG_KRITTY_DIARY
    goto Kritty_Release

Kritty_Dungeon_Sleep:
    fadescreen FADE_TO_BLACK
    delay 30
    fadescreen FADE_FROM_BLACK
    msgbox Kritty_Dungeon_JadenPlan, MSGBOX_DEFAULT
    closemessage
    applymovement LOCALID_KRITTY_CELL_GUARD_LEFT, Kritty_Dungeon_GuardArrives
    applymovement LOCALID_KRITTY_CELL_GUARD_RIGHT, Kritty_Dungeon_GuardArrives
    waitmovement LOCALID_KRITTY_CELL_GUARD_RIGHT
    setmetatile 7, 5, 0x209, FALSE
    special DrawWholeMapView
    msgbox Kritty_Dungeon_Ghost, MSGBOX_DEFAULT
    msgbox Kritty_Dungeon_GuardsFleeText, MSGBOX_DEFAULT
    closemessage
    applymovement LOCALID_KRITTY_CELL_GUARD_LEFT, Kritty_Dungeon_GuardsFlee
    applymovement LOCALID_KRITTY_CELL_GUARD_RIGHT, Kritty_Dungeon_GuardsFlee
    waitmovement LOCALID_KRITTY_CELL_GUARD_RIGHT
    getplayerxy VAR_0x8004, VAR_0x8005
    goto_if_eq VAR_0x8004, 7, Kritty_Dungeon_RunDown
    applymovement LOCALID_PLAYER, Kritty_Dungeon_StepIntoAisle
    waitmovement LOCALID_PLAYER
Kritty_Dungeon_RunDown:
    applymovement LOCALID_PLAYER, Kritty_Dungeon_PlayerFlees
    waitmovement LOCALID_PLAYER
Kritty_Dungeon_Escape:
    setflag FLAG_KRITTY_ESCAPED
    warp MAP_KRITTY_DUNGEON, 7, 9
    waitstate
    end

Kritty_Dungeon_SearchScene:
    goto_if_set FLAG_KRITTY_SEARCH_SCENE, Kritty_End
    lockall
    applymovement LOCALID_PLAYER, Kritty_Juliet_Room_Hide
    waitmovement LOCALID_PLAYER
    msgbox Kritty_Hall_ShadowCell, MSGBOX_DEFAULT
    msgbox Kritty_Hall_GuardsSaw, MSGBOX_DEFAULT
    msgbox Kritty_Hall_Fooled, MSGBOX_DEFAULT
    setflag FLAG_KRITTY_SEARCH_SCENE
    warp MAP_KRITTY_HALL, 3, 8
    waitstate
    end

Kritty_Dungeon_FaceDown:
    face_down
    step_end
Kritty_Dungeon_FindDiary:
    jump_in_place_down
    face_left
    delay_8
    face_right
    delay_8
    step_end
Kritty_Dungeon_GuardArrives:
    walk_fast_up
    step_end
Kritty_Dungeon_GuardsFlee:
    walk_fast_down
    walk_fast_down
    walk_fast_down
    step_end
Kritty_Dungeon_StepIntoAisle:
    walk_fast_left
    step_end
Kritty_Dungeon_PlayerFlees:
    walk_fast_down
    walk_fast_down
    walk_fast_down
    step_end

Kritty_Dungeon_ShadowQuestions:
    .string "King Shadow VI: King Prower IV..\n"
    .string "my owner.. the one who gifted\p"
    .string "this kingdom - this palace to\n"
    .string "me. Is gone. Because of you.\p"
    .string "WHY?!$"

Kritty_Dungeon_AnswerOneText:
    .string "{PLAYER}: Because he was evil…\n"
    .string "he imprisoned his own residents!$"

Kritty_Dungeon_AnswerTwoText:
    .string "{PLAYER}: He was very mean to\n"
    .string "his own people! And he enslaved\p"
    .string "them!$"

Kritty_Dungeon_AnswerThreeText:
    .string "{PLAYER}: He was a bad King! He\n"
    .string "deserved to be rusted!$"

Kritty_Dungeon_ReplyOne:
    .string "King Shadow VI: AWWW! THATS SUCH\n"
    .string "A SHAME! LOOK WHO IS GETTING\p"
    .string "IMPRISONED NOW? HUH?!$"

Kritty_Dungeon_ReplyTwo:
    .string "King Shadow VI: He did?… I-I\n"
    .string "don’t know what to say… THAT’S\p"
    .string "SUCH A SMART IDEA! GUARDS! WHY\n"
    .string "DIDN’T I THINK OF THAT?!!\p"
    .string "AHAHAHA!$"

Kritty_Dungeon_ReplyThree:
    .string "King Shadow VI: PAH!! WELL SO DO\n"
    .string "YOU!$"

Kritty_Dungeon_VisitJuliet:
    .string "King Shadow VI: Guards, let’s\n"
    .string "leave this prisoner and go check\p"
    .string "on my lovely daughter, Juliet!$"

Kritty_Dungeon_Vents:
    .string "Jaden: {PLAYER}! It’s me! Jaden!\n"
    .string "I’m in the vents so you won’t be\p"
    .string "able to see me!$"

Kritty_Dungeon_Earpiece:
    .string "An earpiece drops from above.$"

Kritty_Dungeon_JadenTask:
    .string "Jaden: (Through the earpiece)\n"
    .string "You’ll be able to communicate\p"
    .string "with me from here! I’ve got to\n"
    .string "go! In the meantime, search your\p"
    .string "cell for anything useful! I’ll\n"
    .string "be back soon!$"

Kritty_Dungeon_FoundNothing:
    .string "You found nothing.$"

Kritty_Dungeon_DiaryFound:
    .string "{PLAYER} picked up “Lagum’s\nDiary”$"

Kritty_Dungeon_Diary0:
    .string "Lagum’s Diary$"

Kritty_Dungeon_Diary1:
    .string "Day 1: I was locked in here\nfor speaking against King\p"
    .string "Prower, I am in search for an\nescape. Right now, I’ve only\p"
    .string "got a small sack of oil, a\nfew fruits and this book that\p"
    .string "I’m writing on, and the\npencil that I’m writing with.\p"
    .string "I have not found anything\nuseful today.$"

Kritty_Dungeon_Diary2:
    .string "Day 2: I heard something from\nthe other cell, I think it\p"
    .string "was just a rat, nothing else\ntoday.$"

Kritty_Dungeon_Diary3:
    .string "Day 3: I no longer have any\nfood or a stable supply of\p"
    .string "oil, I feel my time will be\nup soon. Nothing else\p"
    .string "happened.$"

Kritty_Dungeon_Diary4:
    .string "Day 4: I woke up last night,\nfeeling like I was going to\p"
    .string "die from starvation but\nmysteriously there was food\p"
    .string "inside my cell, in the shape\nof a love heart. I knew this\p"
    .string "definitely wasn’t King Shadow\nor his guards - and certainly\p"
    .string "not the princess… so who was\nit?$"

Kritty_Dungeon_Diary5:
    .string "Day 5: There was more food,\nand even oil. Was I actually\p"
    .string "going to make it?$"

Kritty_Dungeon_Diary6:
    .string "Day 6: I’m starting to get\nsick. I don’t know how, but\p"
    .string "one thing I know is that my\ngears might not be able to\p"
    .string "handle this.$"

Kritty_Dungeon_Diary7:
    .string "Day 7: More supplies, more\nsick.$"

Kritty_Dungeon_Diary8:
    .string "Day 8: I know why I was\ngetting sick! It was the\p"
    .string "mice! They were bringing me\nfood, but their germs… I\p"
    .string "cannot thank them enough for\nhelping a poor female robot\p"
    .string "survive a few days longer!\nEven if it made me sick, at\p"
    .string "least I’ll rust happily…$"

Kritty_Dungeon_Diary9:
    .string "Day 9: My whole body except\nmy eyes and right hand has\p"
    .string "rusted. Today will be my last\nday. Whoever is reading this:\p"
    .string "Never lose hope. There is\nescape. There always was.\p"
    .string "- Lagum$"

Kritty_Dungeon_TellJaden:
    .string "You told Jaden what you\nfound.$"

Kritty_Dungeon_JadenRest:
    .string "Jaden: Someone rusted here?\n"
    .string "That’s so sad! I’m coming back!\p"
    .string "I’ve got a plan! In the\n"
    .string "meantime, get some rest!$"

Kritty_Dungeon_JadenPlan:
    .string "Jaden: After so many deaths of\n"
    .string "prisoners, Kritty decided to\p"
    .string "feed their prisoners. When they\n"
    .string "come to give you food, I’ll\p"
    .string "distract them and you run, okay?$"

Kritty_Dungeon_Ghost:
    .string "Jaden: I’m a ghost from The\n"
    .string "Rusty Realm oooooo$"

Kritty_Dungeon_GuardsFleeText:
    .string "Guards: AAAAH A GHOST! IT’S A\n"
    .string "GHOST! RUN!!!$"

Kritty_ExitDungeon::
    lockall
    warp MAP_KRITTY_HALL, 4, 3
    waitstate
    end
