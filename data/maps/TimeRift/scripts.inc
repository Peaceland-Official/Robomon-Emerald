TimeRift_MapScripts::
    map_script MAP_SCRIPT_ON_FRAME_TABLE, TimeRift_CheckAccess
    .byte 0

TimeRift_CheckAccess:
    map_script_2 VAR_TEMP_0, 0, TimeRift_ValidateSave
    .2byte 0

TimeRift_ValidateSave:
    setvar VAR_TEMP_0, 1
    goto_if_unset FLAG_SYS_GAME_CLEAR, FalsePrincess_ExitRift
    goto_if_unset FLAG_FALSE_DONE, FalsePrincess_ExitRift
    end
