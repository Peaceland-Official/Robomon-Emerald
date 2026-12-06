Skylands_Residence_MapScripts::
    .byte 0
Skylands_EnterResidence::
    lockall
    warp MAP_SKYLANDS_RESIDENCE, 5, 7
    waitstate
    end
Skylands_ExitResidence::
    lockall
    goto_if_set FLAG_SKYLANDS_LIBERATED, Skylands_WarpRestored
    warp MAP_SKYLANDS_DESTROYED, 16, 12
    waitstate
    end
Skylands_Resident::
    goto_if_set FLAG_SKYLANDS_LIBERATED, Skylands_Citizen
    msgbox Skylands_Hiding, MSGBOX_NPC
    end
Skylands_Hiding:
    .string "Sprit: The guards told us to\n"
    .string "stay inside.$"
