@ MiningVille Castle: seven approved ambient guest dialogues.
@ Room 1 has four NPCs, Room 2 is the player's room,
@ Room 3 has two NPCs, and Room 4 has one NPC.
@ Map object events should reference these script labels when rooms are built.
@ These conversations do not grant items, set flags, or reveal clues.

MiningVille_GuestRoom1_Npc1::
    msgbox MiningVille_GuestRoom1_Text1, MSGBOX_NPC
    end

MiningVille_GuestRoom1_Npc2::
    msgbox MiningVille_GuestRoom1_Text2, MSGBOX_NPC
    end

MiningVille_GuestRoom1_Npc3::
    msgbox MiningVille_GuestRoom1_Text3, MSGBOX_NPC
    end

MiningVille_GuestRoom1_Npc4::
    msgbox MiningVille_GuestRoom1_Text4, MSGBOX_NPC
    end

MiningVille_GuestRoom3_Npc1::
    msgbox MiningVille_GuestRoom3_Text1, MSGBOX_NPC
    end

MiningVille_GuestRoom3_Npc2::
    msgbox MiningVille_GuestRoom3_Text2, MSGBOX_NPC
    end

MiningVille_GuestRoom4_Npc1::
    msgbox MiningVille_GuestRoom4_Text1, MSGBOX_NPC
    end

MiningVille_GuestRoom1_Text1:
    .string "I feel like something is up\\nwith the King...$"

MiningVille_GuestRoom1_Text2:
    .string "Something about King Prower\\ndoesn't seem right.$"

MiningVille_GuestRoom1_Text3:
    .string "Have you noticed how strangely\\nthe King behaves?$"

MiningVille_GuestRoom1_Text4:
    .string "I don't know why, but I don't\\ntrust that King.$"

MiningVille_GuestRoom3_Text1:
    .string "The King gives me a really\\nbad feeling...$"

MiningVille_GuestRoom3_Text2:
    .string "Everyone acts like everything's\\nnormal around here. Weird...$"

MiningVille_GuestRoom4_Text1:
    .string "I wonder what the King is\\nreally like...$"
