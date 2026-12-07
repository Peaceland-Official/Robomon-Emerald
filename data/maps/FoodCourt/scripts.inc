FoodCourt_MapScripts::
    map_script MAP_SCRIPT_ON_TRANSITION, FoodCourt_SetSuspect
    .byte 0

FoodCourt_SetSuspect:
    setvar VAR_OBJ_GFX_ID_F, OBJ_EVENT_GFX_FOOD_DONUT_POLICE
    goto_if_unset FLAG_FOOD_MARKET_EXPOSED, FoodCourt_SetSuspectDone
    setvar VAR_OBJ_GFX_ID_F, OBJ_EVENT_GFX_FOOD_CRIME_STEAK
FoodCourt_SetSuspectDone:
    end

FoodCourt_RightOfficer::
    goto_if_set FLAG_FOOD_MARKET_EXPOSED, FoodRealm_CrimeSteak
    goto FoodRealm_Police
