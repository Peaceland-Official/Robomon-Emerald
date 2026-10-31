// Rouse Robomon level-up data, staged for integration into gLevelUpLearnsets.
// This file is NOT included by the engine yet. New species IDs, sprites,
// custom moves and custom types must be registered before integration.
// Custom move positions are marked TODO, not silently replaced.
// No kissing, dancing, or romantic moves.

static const u16 sLilyRobomonLearnset[] = {
    LEVEL_UP_MOVE(1, MOVE_POUND), LEVEL_UP_MOVE(1, MOVE_GROWL),
    LEVEL_UP_MOVE(5, MOVE_CHARM), LEVEL_UP_MOVE(9, MOVE_SING),
    // TODO level 13 Disarming Voice (Fairy)
    LEVEL_UP_MOVE(17, MOVE_SWIFT),
    // TODO level 21 Fairy Pulse (Fairy; healing damage)
    LEVEL_UP_MOVE(25, MOVE_SWEET_SCENT),
    // TODO level 29 Dazzling Gleam (Fairy)
    LEVEL_UP_END
}; // evolves at level 32 to Serpently

static const u16 sSerpentlyRobomonLearnset[] = {
    LEVEL_UP_MOVE(32, MOVE_DRAGON_BREATH),
    LEVEL_UP_MOVE(33, MOVE_LIGHT_SCREEN),
    // TODO level 37 Dragon Tail
    LEVEL_UP_MOVE(41, MOVE_CALM_MIND),
    // TODO level 45 Moonblast; level 49 Dragon Pulse; level 53 Moonlight
    // TODO level 57 Dragon Power (NOT Dragon Dance)
    // TODO level 61 Draco Meteor; level 65 Fairy Dragon Blast
    LEVEL_UP_MOVE(70, MOVE_OUTRAGE),
    // TODO level 75 Celestial Dragon
    LEVEL_UP_END
};

static const u16 sScientistRobomonLearnset[] = {
    LEVEL_UP_MOVE(1, MOVE_POUND), LEVEL_UP_MOVE(1, MOVE_LEER),
    LEVEL_UP_MOVE(5, MOVE_CONFUSION), LEVEL_UP_MOVE(9, MOVE_DISABLE),
    LEVEL_UP_MOVE(13, MOVE_PSYBEAM), LEVEL_UP_MOVE(17, MOVE_REFLECT),
    // TODO level 21 Brainwave
    LEVEL_UP_MOVE(25, MOVE_CALM_MIND),
    // TODO level 29 Psyshock
    LEVEL_UP_END
}; // evolves at level 30 to Mad Scientist

static const u16 sMadScientistRobomonLearnset[] = {
    // TODO level 30 Dark Pulse (on evolution)
    LEVEL_UP_MOVE(33, MOVE_PSYCHIC),
    // TODO level 37 Mind Shield
    LEVEL_UP_MOVE(41, MOVE_NIGHT_SLASH),
    // TODO level 45 Mind Overload; level 49 Nasty Plot
    LEVEL_UP_MOVE(53, MOVE_FUTURE_SIGHT),
    // TODO level 57 Dark Pulse; level 61 Shadow Experiment
    LEVEL_UP_MOVE(65, MOVE_RECOVER),
    LEVEL_UP_MOVE(70, MOVE_PSYCHIC),
    // TODO level 75 Ultimate Experiment
    LEVEL_UP_END
};

static const u16 sRittyRobomonLearnset[] = {
    LEVEL_UP_MOVE(1, MOVE_SCRATCH), LEVEL_UP_MOVE(1, MOVE_TAIL_WHIP),
    LEVEL_UP_MOVE(5, MOVE_QUICK_ATTACK), LEVEL_UP_MOVE(9, MOVE_BITE),
    LEVEL_UP_MOVE(13, MOVE_DOUBLE_TEAM), LEVEL_UP_MOVE(17, MOVE_SWIFT),
    // TODO level 21 Tail Spin
    LEVEL_UP_MOVE(25, MOVE_SLASH), LEVEL_UP_MOVE(29, MOVE_AGILITY),
    LEVEL_UP_MOVE(33, MOVE_CRUNCH),
    // TODO level 37 Ritty Rush
    LEVEL_UP_MOVE(41, MOVE_EXTREME_SPEED),
    // TODO level 45 Whirlwind Dash
    LEVEL_UP_MOVE(50, MOVE_HYPER_VOICE), LEVEL_UP_END
}; // Dark Stone -> Riark; Light Stone -> Right; no level requirement

static const u16 sRiarkRobomonLearnset[] = {
    LEVEL_UP_MOVE(29, MOVE_PURSUIT), // TODO replace with Assurance
    LEVEL_UP_MOVE(33, MOVE_CRUNCH),
    // TODO level 37 Ritty Rush; level 41 Sucker Punch
    // TODO level 45 Shadow Claw Rush; level 49 Dark Pulse
    LEVEL_UP_MOVE(53, MOVE_EXTREME_SPEED),
    // TODO level 57 Nasty Plot; level 61 Foul Play; level 65 Midnight Strike
    LEVEL_UP_MOVE(70, MOVE_GIGA_IMPACT),
    // TODO level 75 Darkest Dash; on evolution Night Slash
    LEVEL_UP_END
};

static const u16 sRightRobomonLearnset[] = {
    LEVEL_UP_MOVE(29, MOVE_SWIFT),
    // TODO on evolution Light Beam; level 33 Light Flash; level 37 Ritty Rush
    LEVEL_UP_MOVE(41, MOVE_EXTREME_SPEED),
    // TODO level 45 Radiant Claw; level 49 Light Pulse
    LEVEL_UP_MOVE(53, MOVE_AGILITY),
    // TODO level 57 Shining Shield; level 61 Solar Dash; level 65 Radiant Storm
    LEVEL_UP_MOVE(70, MOVE_HYPER_VOICE),
    // TODO level 75 Ultimate Light Rush
    LEVEL_UP_END
};

static const u16 sControllerRobomonLearnset[] = {
    LEVEL_UP_MOVE(1, MOVE_TACKLE), LEVEL_UP_MOVE(1, MOVE_THUNDER_WAVE),
    LEVEL_UP_MOVE(5, MOVE_THUNDER_SHOCK), LEVEL_UP_MOVE(9, MOVE_QUICK_ATTACK),
    LEVEL_UP_MOVE(13, MOVE_SPARK), LEVEL_UP_MOVE(17, MOVE_CHARGE),
    // TODO level 21 Button Bash
    LEVEL_UP_MOVE(25, MOVE_SHOCK_WAVE),
    // TODO level 29 Electro Ball
    LEVEL_UP_MOVE(33, MOVE_THUNDERBOLT),
    // TODO level 37 Power Surge; level 41 Discharge; level 45 Game Over
    LEVEL_UP_END
}; // Thunder Stone -> The Controller; NOT level 36

static const u16 sTheControllerRobomonLearnset[] = {
    // TODO on evolution Dark Pulse; level 37 Power Surge; level 41 Discharge
    // TODO level 45 Game Over; level 49 Night Slash
    LEVEL_UP_MOVE(53, MOVE_THUNDER),
    // TODO level 57 System Hack; level 61 Nasty Plot; level 65 Blackout
    // TODO level 70 Final Command; level 75 Ultimate Game Over
    LEVEL_UP_END
};
