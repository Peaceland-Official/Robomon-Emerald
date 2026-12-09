TimeRift_MapScripts::
    map_script MAP_SCRIPT_ON_FRAME_TABLE, TimeRift_CheckAccess
    .byte 0

TimeRift_CheckAccess:
    map_script_2 VAR_TEMP_0, 0, TimeRift_ValidateSave
    .2byte 0

TimeRift_ValidateSave:
    setvar VAR_TEMP_0, 1
    goto_if_set FLAG_FORCE_RIFT_FROM_WEM_LAB, TimeRift_ValidateForcesEntrance
    goto_if_unset FLAG_SYS_GAME_CLEAR, FalsePrincess_ExitRift
    goto_if_unset FLAG_FALSE_DONE, FalsePrincess_ExitRift
    end

TimeRift_ValidateForcesEntrance:
    goto_if_unset FLAG_FORCE_TIME_RIFT_OPEN, TimeRift_ExitToWemLab
    end

TimeRift_ExitToWemLab::
    lockall
    clearflag FLAG_FORCE_RIFT_FROM_WEM_LAB
    warp MAP_LITTLEROOT_TOWN_PROFESSOR_BIRCHS_LAB, 9, 2
    waitstate
    end
