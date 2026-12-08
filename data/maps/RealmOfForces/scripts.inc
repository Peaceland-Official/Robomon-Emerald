RealmOfForces_MapScripts::
    .byte 0

Postgame_ReturnFromRift::
    lockall
    warp MAP_WEM_RESEARCH, 7, 5
    waitstate
    end

@ Resume the first unclaimed Force. From the arena the player can continue
@ directly or return here without replaying any completed challenge.
Forces_LightPresence::
    lockall
    call ForceStadium_ClaimPrizes
    goto_if_unset FLAG_FORCE_STADIUM_CAUGHT_LIGHT, Forces_EnterLight
    goto_if_unset FLAG_FORCE_STADIUM_CAUGHT_DARKNESS, Forces_EnterDarkness
    goto_if_unset FLAG_FORCE_STADIUM_CAUGHT_NATURE, Forces_EnterNature
    goto_if_unset FLAG_FORCE_STADIUM_CAUGHT_TECHNOLOGY, Forces_EnterTechnology
    goto_if_unset FLAG_FORCE_STADIUM_CAUGHT_CHAOS, Forces_EnterChaos
    goto_if_unset FLAG_FORCE_STADIUM_CAUGHT_PEACE, Forces_EnterPeace
    goto_if_unset FLAG_FORCE_STADIUM_CAUGHT_CREATION, Forces_EnterCreation
    goto_if_unset FLAG_FORCE_STADIUM_CAUGHT_DESTRUCTION, Forces_EnterDestruction
    goto_if_unset FLAG_FORCE_STADIUM_CAUGHT_LIFE, Forces_EnterLife
    goto_if_unset FLAG_FORCE_STADIUM_CAUGHT_DEATH, Forces_EnterDeath
    msgbox ForceStadium_AllCaughtText, MSGBOX_DEFAULT
    goto ForceStadium_Release

Forces_EnterLight:
    warp MAP_FORCE_LIGHT_STADIUM, 8, 11
    waitstate
    end

Forces_EnterDarkness:
    warp MAP_FORCE_DARKNESS_STADIUM, 8, 11
    waitstate
    end

Forces_EnterNature:
    warp MAP_FORCE_NATURE_STADIUM, 8, 11
    waitstate
    end

Forces_EnterTechnology:
    warp MAP_FORCE_TECHNOLOGY_STADIUM, 8, 11
    waitstate
    end

Forces_EnterChaos:
    warp MAP_FORCE_CHAOS_STADIUM, 8, 11
    waitstate
    end

Forces_EnterPeace:
    warp MAP_FORCE_PEACE_STADIUM, 8, 11
    waitstate
    end

Forces_EnterCreation:
    warp MAP_FORCE_CREATION_STADIUM, 8, 11
    waitstate
    end

Forces_EnterDestruction:
    warp MAP_FORCE_DESTRUCTION_STADIUM, 8, 11
    waitstate
    end

Forces_EnterLife:
    warp MAP_FORCE_LIFE_STADIUM, 8, 11
    waitstate
    end

Forces_EnterDeath:
    warp MAP_FORCE_DEATH_STADIUM, 8, 11
    waitstate
    end

ForceStadium_ReturnToHub::
    lockall
    warp MAP_REALM_OF_FORCES, 11, 5
    waitstate
    end

ForceStadium_PlayerLost::
    closemessage
    special HealPlayerParty
    warp MAP_ETTY_PLAYER_HOUSE_2F, 4, 2
    waitstate
    end

ForceStadium_ForceFainted::
    msgbox ForceStadium_FaintedText, MSGBOX_DEFAULT
ForceStadium_Release::
    closemessage
    releaseall
    end

@ Mark each key item only once, immediately after safe delivery. If the
@ second cannot fit, retry that item alone at the Light or hub portal.
ForceStadium_ClaimPrizes::
    goto_if_unset FLAG_FORCE_STADIUM_CAUGHT_LIGHT, ForceStadium_PrizeReturn
    call_if_unset FLAG_FORCE_STADIUM_GOT_FORCE_ORB, ForceStadium_ClaimForceOrb
    call_if_unset FLAG_FORCE_STADIUM_GOT_GALACTIC_ORB, ForceStadium_ClaimGalacticOrb
    goto_if_unset FLAG_FORCE_STADIUM_GOT_FORCE_ORB, ForceStadium_PrizeFull
    goto_if_unset FLAG_FORCE_STADIUM_GOT_GALACTIC_ORB, ForceStadium_PrizeFull
ForceStadium_PrizeReturn:
    return

ForceStadium_ClaimForceOrb:
    checkitem ITEM_FORCE_ORB, 1
    goto_if_eq VAR_RESULT, TRUE, ForceStadium_ForceOrbOwned
    additem ITEM_FORCE_ORB, 1
    goto_if_eq VAR_RESULT, FALSE, ForceStadium_PrizeReturn
    playse SE_SUCCESS
    msgbox ForceStadium_ForceOrbText, MSGBOX_DEFAULT
    closemessage
ForceStadium_ForceOrbOwned:
    setflag FLAG_FORCE_STADIUM_GOT_FORCE_ORB
    return

ForceStadium_ClaimGalacticOrb:
    checkitem ITEM_GALACTIC_ORB, 1
    goto_if_eq VAR_RESULT, TRUE, ForceStadium_GalacticOrbOwned
    additem ITEM_GALACTIC_ORB, 1
    goto_if_eq VAR_RESULT, FALSE, ForceStadium_PrizeReturn
    playse SE_SUCCESS
    msgbox ForceStadium_GalacticOrbText, MSGBOX_DEFAULT
    closemessage
ForceStadium_GalacticOrbOwned:
    setflag FLAG_FORCE_STADIUM_GOT_GALACTIC_ORB
    return

ForceStadium_PrizeFull:
    msgbox ForceStadium_BagFullText, MSGBOX_DEFAULT
    closemessage
    return

ForceStadium_Challenge:
    .string "Challenge this Force?$"

ForceStadium_FaintedText:
    .string "The Force will return here.\n"
    .string "You must catch it to go on.$"

ForceStadium_PathOpenText:
    .string "You caught the Force!\p"
    .string "The next stadium is open.\n"
    .string "Use this portal to continue.$"

ForceStadium_GoNextText:
    .string "Go to the next stadium?$"

ForceStadium_AllCaughtText:
    .string "You have caught all ten Forces.$"

ForceStadium_ForceOrbText:
    .string "Received the FORCE ORB!$"

ForceStadium_GalacticOrbText:
    .string "Received the GALACTIC ORB!$"

ForceStadium_BagFullText:
    .string "Your Bag is full. Make room,\n"
    .string "then use this portal to collect\l"
    .string "the remaining orb.$"
