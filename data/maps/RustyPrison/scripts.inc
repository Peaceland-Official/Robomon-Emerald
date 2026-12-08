RustyPrison_MapScripts::
    map_script MAP_SCRIPT_ON_LOAD, RustyPrison_Load
    .byte 0

RustyPrison_Load:
    goto_if_unset FLAG_RUSTY_RESCUED, RustyPrison_LoadDone
    call RustyRealm_OpenGate
RustyPrison_LoadDone:
    end
