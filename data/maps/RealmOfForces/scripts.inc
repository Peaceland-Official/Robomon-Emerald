RealmOfForces_MapScripts::
    .byte 0

Postgame_ReturnFromRift::
    lockall
    warp MAP_WEM_RESEARCH, 7, 5
    waitstate
    end

Forces_LightPresence::
    lockall
    msgbox Forces_LightPresenceText, MSGBOX_DEFAULT
    releaseall
    end

Forces_LightPresenceText:
    .string "A light shines out of the haze.\n"
    .string "Something is waiting here.$"
