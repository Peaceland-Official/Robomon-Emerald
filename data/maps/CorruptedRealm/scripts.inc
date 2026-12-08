CorruptedRealm_MapScripts::
    map_script MAP_SCRIPT_ON_TRANSITION, CorruptedRealm_MarkVisited
    .byte 0

CorruptedRealm_MarkVisited:
    setflag FLAG_ETERNAL_NORTH_LEAD
    end
