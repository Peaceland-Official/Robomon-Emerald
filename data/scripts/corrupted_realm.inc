CorruptedRealm_Enter::
    goto_if_set FLAG_RUSTY_MACHINE_CAUGHT, CorruptedRealm_WarpFromVoid
    goto_if_unset FLAG_CORRUPTED_TP_ACCESS, RealmVoid_Locked
CorruptedRealm_WarpFromVoid:
    lockall
    warp MAP_CORRUPTED_REALM, 10, 12
    waitstate
    end

CorruptedRealm_Exit::
    warp MAP_REALM_VOID, VOID_CORRUPTED_X, VOID_CORRUPTED_RETURN_Y
    waitstate
    end

CorruptedRealm_Inspect::
    lockall
    setflag FLAG_CORRUPTED_DEX_SEEN_CORRUPTED_SKELETON
    goto_if_set FLAG_CORRUPTED_BOSS_CAUGHT, CorruptedRealm_Caught
    goto_if_unset FLAG_CORRUPTED_DEX_CAUGHT_WALKER, CorruptedRealm_NotReady
    goto_if_unset FLAG_CORRUPTED_DEX_CAUGHT_CRAWLER, CorruptedRealm_NotReady
    goto_if_unset FLAG_CORRUPTED_DEX_CAUGHT_HUNTER, CorruptedRealm_NotReady
    goto_if_unset FLAG_CORRUPTED_DEX_CAUGHT_PINCER, CorruptedRealm_NotReady
    goto_if_unset FLAG_CORRUPTED_DEX_CAUGHT_FLYER, CorruptedRealm_NotReady
    goto_if_unset FLAG_CORRUPTED_DEX_CAUGHT_AIR_BITER, CorruptedRealm_NotReady
    msgbox CorruptedRealm_ChallengeText, MSGBOX_YESNO
    goto_if_ne VAR_RESULT, YES, CorruptedRealm_Release
CorruptedRealm_Battle:
    closemessage
    setwildbattle SPECIES_CORRUPTED_ONE, 90, ITEM_NONE
    dowildbattle
    specialvar VAR_RESULT, GetBattleOutcome
    goto_if_eq VAR_RESULT, B_OUTCOME_CAUGHT, CorruptedRealm_BossCaptured
    goto_if_ne VAR_RESULT, B_OUTCOME_WON, CorruptedRealm_Release
    msgbox CorruptedRealm_RetryText, MSGBOX_DEFAULT
    goto CorruptedRealm_Battle

CorruptedRealm_NotReady:
    msgbox CorruptedRealm_NotReadyText, MSGBOX_DEFAULT
    goto CorruptedRealm_Release

CorruptedRealm_BossCaptured:
    setflag FLAG_CORRUPTED_BOSS_CAUGHT
CorruptedRealm_Caught:
    msgbox CorruptedRealm_CaughtText, MSGBOX_DEFAULT

CorruptedRealm_Release:
    closemessage
    releaseall
    end

CorruptedRealm_ChallengeText:
    .string "The Corrupted One seems to be\n"
    .string "impressed at you collecting every\l"
    .string "Corrupted Realm ROBOMON.\p"
    .string "It seems you might be a worthy\n"
    .string "opponent…\p"
    .string "Challenge The Corrupted One?$"

CorruptedRealm_RetryText:
    .string "Don’t kill them! Catch them!$"

CorruptedRealm_NotReadyText:
    .string "The skeleton is still.\p"
    .string "Register all six wild Corrupted\n"
    .string "Realm ROBOMON to awaken it.$"

CorruptedRealm_CaughtText:
    .string "The Corrupted One has accepted\n"
    .string "your challenge.$"
