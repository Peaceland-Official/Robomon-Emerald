#include "global.h"
#include "event_data.h"
#include "item.h"
#include "main.h"
#include "menu.h"
#include "mail.h"
#include "money.h"
#include "naming_screen.h"
#include "list_menu.h"
#include "field_screen_effect.h"
#include "pokemon_storage_system.h"
#include "pokedex.h"
#include "palette.h"
#include "task.h"
#include "sound.h"
#include "constants/songs.h"
#include "overworld.h"
#include "party_menu.h"
#include "pokemon.h"
#include "robomon_progression.h"
#include "script.h"
#include "string_util.h"
#include "constants/items.h"
#include "constants/layouts.h"
#include "constants/underworld.h"
#include "constants/rusty_realm.h"
#include "constants/realm_void.h"

extern const u8 EventScript_RobomonCheatResult[];
extern const u8 EventScript_RobomonMaxGearConfirm[];

enum
{
    CHEAT_RICHROBOT,
    CHEAT_GEARUP,
    CHEAT_SHINYTIME,
    CHEAT_MOTHERBOARD,
    CHEAT_NEVERRUST,
    CHEAT_LEVELUP,
    CHEAT_OILUP,
    CHEAT_NOBATTLES,
    CHEAT_MAXGEAR,
    CHEAT_MAXPARTY,
    CHEAT_TPANYWHERE,
    CHEAT_ALLCORRUPTEDMON,
    CHEAT_CUSTOM_ROBOMON,
};

static const u8 sCheatCodes[][sizeof("ALLCORRUPTEDMON")] =
{
    [CHEAT_RICHROBOT] = _("RICHROBOT"),
    [CHEAT_GEARUP] = _("GEARUP"),
    [CHEAT_SHINYTIME] = _("SHINYTIME"),
    [CHEAT_MOTHERBOARD] = _("MOTHERBOARD"),
    [CHEAT_NEVERRUST] = _("NEVERRUST"),
    [CHEAT_LEVELUP] = _("LEVELUP"),
    [CHEAT_OILUP] = _("OILUP"),
    [CHEAT_NOBATTLES] = _("NOBATTLES"),
    [CHEAT_MAXGEAR] = _("MAXGEAR"),
    [CHEAT_MAXPARTY] = _("MAXPARTY"),
    [CHEAT_TPANYWHERE] = _("TPANYWHERE"),
    [CHEAT_ALLCORRUPTEDMON] = _("ALLCORRUPTEDMON"),
    [CHEAT_CUSTOM_ROBOMON] = _("CUSTOM ROBOMON"),
};

static const struct
{
    u32 price;
    u8 levels;
} sTrainingPackages[] =
{
    {45000, 3},
    {95000, 7},
    {150000, 12},
    {300000, 25},
};

static const u8 sCheatUnknown[] = _("Unknown cheat code.");
static const u8 sCheatOn[] = _("Cheat enabled.");
static const u8 sCheatOff[] = _("Cheat disabled.");
static const u8 sCheatBagFull[] = _("Make room in your Bag first.");
static const u8 sCheatGears[] = _("Received 99 Gears!");
static const u8 sCheatBoards[] = _("Received 99 Motherboards!");
static const u8 sCheatOil[] = _("Received 99 Normal Oil!");
static const u8 sCheatRich[] = _("Your money is now 999,999.");
static const u8 sCheatLevels[] = _("Level boost complete!");
static const u8 sCheatNoEligible[] = _("No ROBOMON can gain levels.");
static const u8 sCheatInvalidMon[] = _("Choose a ROBOMON below Lv100.");

static const u8 sCheatCorruptedWrongRealm[] = _("Use this cheat only in the\nCorrupted Realm.");
static const u8 sCheatCorruptedReceived[] = _("Corrupted ROBOMON received!\nCheck your party and Box.");
static const u8 sCheatCorruptedAlreadyOwned[] = _("You already have all eight\nCorrupted ROBOMON.");
static const u8 sCheatCorruptedStorageFull[] = _("Free up space in your party\nor Box first.");
static const u8 sCheatCorruptedGiveFailed[] = _("Couldn't give every ROBOMON.\nCheck your party and Box.");

static EWRAM_DATA u8 sCheatEntry[sizeof(sCheatCodes[0])] = {0};
static EWRAM_DATA u8 sSelectedCheatSlot = 0;

static bool8 CanGainLevels(u8 slot)
{
    return slot < PARTY_SIZE
        && GetMonData(&gPlayerParty[slot], MON_DATA_SPECIES) != SPECIES_NONE
        && !GetMonData(&gPlayerParty[slot], MON_DATA_SANITY_IS_EGG)
        && GetMonData(&gPlayerParty[slot], MON_DATA_LEVEL) < MAX_LEVEL;
}

static void ShowCheatResult(const u8 *message)
{
    StringCopy(gStringVar1, message);
    ScriptContext_SetupScript(EventScript_RobomonCheatResult);
    CB2_ReturnToFieldContinueScript();
}

static void GiveCheatItems(u16 item, const u8 *message)
{
    if (!CheckBagHasSpace(item, 99) || !AddBagItem(item, 99))
        ShowCheatResult(sCheatBagFull);
    else
        ShowCheatResult(message);
}

static void ToggleCheat(u16 flag)
{
    if (FlagGet(flag))
    {
        FlagClear(flag);
        ShowCheatResult(sCheatOff);
    }
    else
    {
        FlagSet(flag);
        ShowCheatResult(sCheatOn);
    }
}

static void CB2_CheatLevelsComplete(void)
{
    ShowCheatResult(sCheatLevels);
}

static void CheatLevelParty(u8 amount)
{
    u8 i;
    u8 targets[PARTY_SIZE] = {0};
    bool8 eligible = FALSE;

    for (i = 0; i < PARTY_SIZE; i++)
    {
        if (CanGainLevels(i))
        {
            targets[i] = min(MAX_LEVEL, GetMonData(&gPlayerParty[i], MON_DATA_LEVEL) + amount);
            eligible = TRUE;
        }
    }

    if (eligible)
        StartRobomonLevelBatch(targets, CB2_CheatLevelsComplete);
    else
        ShowCheatResult(sCheatNoEligible);
}

static void CB2_MaxGearChosen(void)
{
    u8 slot = GetCursorSelectionMonId();
    if (slot >= PARTY_SIZE)
    {
        CB2_ReturnToFieldFadeFromBlack();
        return;
    }

    if (!CanGainLevels(slot))
    {
        ShowCheatResult(sCheatInvalidMon);
        return;
    }

    sSelectedCheatSlot = slot;
    GetMonNickname(&gPlayerParty[slot], gStringVar1);
    ScriptContext_SetupScript(EventScript_RobomonMaxGearConfirm);
    CB2_ReturnToFieldContinueScript();
}

void ApplyRobomonMaxGear(void)
{
    u8 targets[PARTY_SIZE] = {0};
    targets[sSelectedCheatSlot] = MAX_LEVEL;
    CleanupOverworldWindowsAndTilemaps();
    StartRobomonLevelBatch(targets, CB2_ReturnToFieldContinueScript);
}

static void GiveCorruptedRoster(void);

static void CB2_ApplyRobomonCheat(void)
{
    u8 code;

    if (sCheatEntry[0] == EOS)
    {
        CB2_ReturnToFieldFadeFromBlack();
        return;
    }

    for (code = 0; code < ARRAY_COUNT(sCheatCodes); code++)
        if (StringCompare(sCheatEntry, sCheatCodes[code]) == 0)
            break;

    switch (code)
    {
    case CHEAT_RICHROBOT:
        SetMoney(&gSaveBlock1Ptr->money, 999999);
        ShowCheatResult(sCheatRich);
        break;
    case CHEAT_GEARUP:
        GiveCheatItems(ITEM_RARE_CANDY, sCheatGears);
        break;
    case CHEAT_MOTHERBOARD:
        GiveCheatItems(ITEM_MOTHERBOARD, sCheatBoards);
        break;
    case CHEAT_OILUP:
        GiveCheatItems(ITEM_POTION, sCheatOil);
        break;
    case CHEAT_SHINYTIME:
        ToggleCheat(FLAG_ROBOMON_CHEAT_SHINY);
        break;
    case CHEAT_NEVERRUST:
        ToggleCheat(FLAG_ROBOMON_CHEAT_HP);
        break;
    case CHEAT_NOBATTLES:
        ToggleCheat(FLAG_ROBOMON_CHEAT_NO_WILD);
        break;
    case CHEAT_LEVELUP:
        CheatLevelParty(10);
        break;
    case CHEAT_MAXPARTY:
        CheatLevelParty(MAX_LEVEL);
        break;
    case CHEAT_MAXGEAR:
        SelectRobomonForLevelBatch(CB2_MaxGearChosen);
        break;
    case CHEAT_ALLCORRUPTEDMON:
        GiveCorruptedRoster();
        break;
    default:
        ShowCheatResult(sCheatUnknown);
        break;
    }
}

static const struct ListMenuItem sSelectableCheats[] =
{
    {sCheatCodes[CHEAT_RICHROBOT], CHEAT_RICHROBOT},
    {sCheatCodes[CHEAT_GEARUP], CHEAT_GEARUP},
    {sCheatCodes[CHEAT_SHINYTIME], CHEAT_SHINYTIME},
    {sCheatCodes[CHEAT_MOTHERBOARD], CHEAT_MOTHERBOARD},
    {sCheatCodes[CHEAT_NEVERRUST], CHEAT_NEVERRUST},
    {sCheatCodes[CHEAT_LEVELUP], CHEAT_LEVELUP},
    {sCheatCodes[CHEAT_OILUP], CHEAT_OILUP},
    {sCheatCodes[CHEAT_NOBATTLES], CHEAT_NOBATTLES},
    {sCheatCodes[CHEAT_MAXGEAR], CHEAT_MAXGEAR},
    {sCheatCodes[CHEAT_MAXPARTY], CHEAT_MAXPARTY},
    {sCheatCodes[CHEAT_TPANYWHERE], CHEAT_TPANYWHERE},
    {sCheatCodes[CHEAT_ALLCORRUPTEDMON], CHEAT_ALLCORRUPTEDMON},
    {sCheatCodes[CHEAT_CUSTOM_ROBOMON], CHEAT_CUSTOM_ROBOMON},
};


static const u8 sTpEtty[] = _("ETTY");
static const u8 sTpMining[] = _("MININGVILLE");
static const u8 sTpKritty[] = _("KRITTY");
static const u8 sTpSkylands[] = _("SKYLANDS");
static const u8 sTpChibi[] = _("CHIBIVERSE");
static const u8 sTpFood[] = _("FOOD REALM");
static const u8 sTpVoid[] = _("VOID");
static const u8 sTpUnderworld[] = _("UNDERWORLD");
static const u8 sTpRustyRealm[] = _("RUSTY REALM");
static const u8 sTpCorruptedRealm[] = _("CORRUPTED REALM");
static const u8 sTpSkyPart1[] = _("Part 1 - Bothanie & Leo");
static const u8 sTpSkyPart2[] = _("Part 2 - Evil Princess");
static const u8 sTpSkyCancel[] = _("Cancel");
static const struct ListMenuItem sTpSkyParts[] =
{
    {sTpSkyPart1, 0}, {sTpSkyPart2, 1}, {sTpSkyCancel, 2},
};
static const u8 sTpNeedStarter[] = _("Choose your starter first!");
static const u8 sTpFull[] = _("Make room in your ROBOMON Box.");
static const u8 sTpItemsFull[] = _("Make room in your Bag first.");

enum
{
    TP_ETTY,
    TP_MININGVILLE,
    TP_KRITTY,
    TP_SKYLANDS_1,
    TP_CHIBIVERSE,
    TP_FOOD_REALM,
    TP_VOID,
    TP_SKYLANDS_2,
    TP_UNDERWORLD,
    TP_RUSTY_REALM,
    TP_CORRUPTED_REALM,
};

enum
{
    STORY_ETTY,
    STORY_MININGVILLE,
    STORY_KRITTY,
    STORY_SKYLANDS_1,
    STORY_CHIBIVERSE,
    STORY_FOOD_REALM,
    STORY_SKYLANDS_2,
    STORY_UNDERWORLD,
    STORY_RUSTY_REALM,
    STORY_CORRUPTED_REALM,
};

static const struct ListMenuItem sTpRealms[] =
{
    {sTpEtty, TP_ETTY}, {sTpMining, TP_MININGVILLE}, {sTpKritty, TP_KRITTY},
    {sTpSkylands, TP_SKYLANDS_1}, {sTpChibi, TP_CHIBIVERSE}, {sTpFood, TP_FOOD_REALM},
    {sTpVoid, TP_VOID}, {sTpUnderworld, TP_UNDERWORLD}, {sTpRustyRealm, TP_RUSTY_REALM},
    {sTpCorruptedRealm, TP_CORRUPTED_REALM},
};

// Complete chapters strictly before the destination's story.
// The Void is a hub reached during ChibiVerse, not a story chapter.
static const u8 sTpStoryChapter[] =
{
    [TP_ETTY] = STORY_ETTY,
    [TP_MININGVILLE] = STORY_MININGVILLE,
    [TP_KRITTY] = STORY_KRITTY,
    [TP_SKYLANDS_1] = STORY_SKYLANDS_1,
    [TP_CHIBIVERSE] = STORY_CHIBIVERSE,
    [TP_FOOD_REALM] = STORY_FOOD_REALM,
    [TP_VOID] = STORY_CHIBIVERSE,
    [TP_SKYLANDS_2] = STORY_SKYLANDS_2,
    [TP_UNDERWORLD] = STORY_UNDERWORLD,
    [TP_RUSTY_REALM] = STORY_RUSTY_REALM,
    [TP_CORRUPTED_REALM] = STORY_CORRUPTED_REALM,
};

// Only story encounters and progression-required ROBOMON are granted.
static const struct { u16 species; u8 chapter; u8 level; } sTpRoster[] =
{
    {SPECIES_CIVILLIAN, STORY_ETTY, 10},
    {SPECIES_THE_CONTROLLER, STORY_ETTY, 30},
    {SPECIES_PROWER, STORY_MININGVILLE, 30},
    {SPECIES_CHIBIBUILD, STORY_CHIBIVERSE, 34},
    {SPECIES_CHIBISOCK, STORY_CHIBIVERSE, 38},
    {SPECIES_CHIBIKING_BUILDING, STORY_CHIBIVERSE, 42},
    {SPECIES_CHIBI_KING, STORY_CHIBIVERSE, 50},
    {SPECIES_RITTY, STORY_CHIBIVERSE, 45},
    {SPECIES_GHOSTKING, STORY_RUSTY_REALM, 80},
};

static bool8 TpOwnsSpecies(u16 species)
{
    u8 i, b;
    for (i = 0; i < PARTY_SIZE; i++)
        if (GetMonData(&gPlayerParty[i], MON_DATA_SPECIES) == species)
            return TRUE;
    if (FlagGet(FLAG_KRITTY_TRAINING_OCCUPIED)
        && GetMonData(&gSaveBlock1Ptr->trainingDeposit.mon, MON_DATA_SPECIES) == species)
        return TRUE;
    for (b = 0; b < TOTAL_BOXES_COUNT; b++)
        for (i = 0; i < IN_BOX_COUNT; i++)
            if (GetBoxMonDataAt(b, i, MON_DATA_SPECIES) == species)
                return TRUE;
    return FALSE;
}

static void GiveCorruptedRoster(void)
{
    enum { CORRUPTED_WILD_COUNT = 6 };
    static const struct { u16 species; u8 level; } roster[] =
    {
        {SPECIES_WALKER, 60},
        {SPECIES_CRAWLER, 60},
        {SPECIES_HUNTER, 60},
        {SPECIES_PINCER, 60},
        {SPECIES_FLYER, 60},
        {SPECIES_AIR_BITER, 60},
        {SPECIES_CORRUPTED_SKELETON, 60},
        {SPECIES_CORRUPTED_ONE, 90},
    };
    bool8 missing[ARRAY_COUNT(roster)] = {0};
    u8 i, needed = 0;
    u16 freeSlots = 0;
    struct Pokemon mon;

    // Use the real current map layout, not a visit flag or the TP choice.
    switch (gMapHeader.mapLayoutId)
    {
    case LAYOUT_CORRUPTED_REALM:
        break;
    default:
        ShowCheatResult(sCheatCorruptedWrongRealm);
        return;
    }

    // Don't substitute the reward for a proper starter on a new save.
    if (!CalculatePlayerPartyCount())
    {
        ShowCheatResult(sTpNeedStarter);
        return;
    }

    for (i = 0; i < ARRAY_COUNT(roster); i++)
    {
        missing[i] = !TpOwnsSpecies(roster[i].species);
        needed += missing[i];
    }
    // Match GiveMonToPlayer's actual occupancy checks, including eggs.
    for (i = 0; i < PARTY_SIZE; i++)
        freeSlots += GetMonData(&gPlayerParty[i], MON_DATA_SPECIES) == SPECIES_NONE;
    for (i = 0; i < TOTAL_BOXES_COUNT; i++)
        freeSlots += IN_BOX_COUNT - CountMonsInBox(i);
    if (needed > freeSlots)
    {
        ShowCheatResult(sCheatCorruptedStorageFull);
        return;
    }

    for (i = 0; i < ARRAY_COUNT(roster); i++)
    {
        if (!missing[i])
            continue;
        CreateMon(&mon, roster[i].species, roster[i].level, USE_RANDOM_IVS, FALSE, 0, OT_ID_PLAYER_ID, 0);
        if (GiveMonToPlayer(&mon) == MON_CANT_GIVE)
        {
            ShowCheatResult(sCheatCorruptedGiveFailed);
            return;
        }
    }
    // Register only the six normal Corrupted wild species required by the
    // challenge. This also repairs an earlier cheat grant on re-use, but
    // never awards the boss capture or alters portal/story flags.
    for (i = 0; i < CORRUPTED_WILD_COUNT; i++)
        GetSetPokedexFlag(SpeciesToNationalPokedexNum(roster[i].species), FLAG_SET_CAUGHT);
    ShowCheatResult(needed ? sCheatCorruptedReceived : sCheatCorruptedAlreadyOwned);
}

static bool8 TpNeedsStoryMon(u16 species)
{
    return !GetSetPokedexFlag(SpeciesToNationalPokedexNum(species), FLAG_GET_CAUGHT)
        && !TpOwnsSpecies(species);
}

static const u16 sTpEttyFlags[] = {
    FLAG_ETTY_EREE_DEFEATED, FLAG_ETTY_EREE_FIRE_STONE_TAKEN,
    FLAG_ETTY_EREE_REWARD_HIDDEN, FLAG_ETTY_EREE_GUARD_OIL_GIVEN,
    FLAG_ETTY_CONTROLLER_RESOLVED, FLAG_ETTY_BOAT_REPAIRED,
    FLAG_ROBOMON_WORLD_MAP_RECEIVED, FLAG_SYS_POKEMON_GET, FLAG_SYS_POKEDEX_GET
};
static const u16 sTpMiningFlags[] = {
    FLAG_MININGVILLE_ARRIVED_BY_BOAT, FLAG_MININGVILLE_PEOPLE_FREED,
    FLAG_MININGVILLE_GUARD_ESCORTED, FLAG_MININGVILLE_CAFETERIA_NOTE_READ,
    FLAG_MININGVILLE_JUSWER_WARNED, FLAG_MININGVILLE_GUARDS_HANDLED,
    FLAG_MININGVILLE_PROWER_CAUGHT, FLAG_MININGVILLE_PROWER_GREETED,
    FLAG_MININGVILLE_JADEN_OIL_GIVEN, FLAG_MININGVILLE_JADEN_BOARDS_GIVEN,
    FLAG_HIDE_MININGVILLE_JADEN, FLAG_HIDE_MININGVILLE_EXIT_GUARD,
    FLAG_HIDE_MININGVILLE_DUNGEON_PROWER, FLAG_HIDE_MININGVILLE_DUNGEON_GUARDS,
    FLAG_MININGVILLE_PRISONER_WEST_SPOKEN, FLAG_MININGVILLE_PRISONER_EAST_SPOKEN,
    FLAG_MININGVILLE_PRISONER_LOWER_WEST_SPOKEN, FLAG_MININGVILLE_PRISONER_LOWER_EAST_SPOKEN
};
static const u16 sTpKrittyFlags[] = {
    FLAG_KRITTY_ARRIVED, FLAG_KRITTY_BEDROOM_SCENE, FLAG_KRITTY_EARPIECE,
    FLAG_KRITTY_BARREL, FLAG_KRITTY_PLATE, FLAG_KRITTY_DIARY,
    FLAG_KRITTY_ESCAPED, FLAG_KRITTY_JULIET_BEATEN, FLAG_KRITTY_LIBERATED,
    FLAG_KRITTY_SEARCH_SCENE, FLAG_HIDE_KRITTY_SEARCH_PARTY, FLAG_HIDE_KRITTY_HALL_JULIET
};
static const u16 sTpSkyFlags[] = {
    FLAG_SKYLANDS_ARRIVED, FLAG_SKYLANDS_PALACE_BRIEFED, FLAG_SKYLANDS_LIBERATED,
    FLAG_SKYLANDS_CONFRONTED, FLAG_SKYLANDS_REWARD_MONEY,
    FLAG_SKYLANDS_REWARD_BOARDS, FLAG_SKYLANDS_REWARD_GEARS
};
static const u16 sTpChibiFlags[] = {
    FLAG_CHIBI_WELCOMED, FLAG_CHIBI_LIBERATED, FLAG_CHIBI_MAYOR_MET,
    FLAG_CHIBI_KING_CAUGHT, FLAG_CHIBI_DISC_GIVEN, FLAG_HIDE_CHIBI_JADEN,
    FLAG_CHIBI_BUILD_CAUGHT, FLAG_CHIBI_SOCK_CAUGHT, FLAG_CHIBI_PALACE_CAUGHT,
    FLAG_CHIBI_BUILD_EAST_CAUGHT, FLAG_CHIBI_SOCK_EAST_CAUGHT,
    FLAG_CHIBI_BUILD_SOUTH_CAUGHT, FLAG_CHIBI_SOCK_SOUTH_CAUGHT
};
static const u16 sTpFoodFlags[] = {
    FLAG_FOOD_JUDGE_WELCOMED, FLAG_FOOD_EVIDENCE, FLAG_FOOD_PASSAGE,
    FLAG_FOOD_MARKET_EXPOSED, FLAG_FOOD_TRAINER_WON, FLAG_FOOD_CRIME_DEFEATED
};
static const u16 sTpFalsePrincessFlags[] = {
    FLAG_FALSE_BRIEFED, FLAG_FALSE_GUARD_A, FLAG_FALSE_GUARD_B,
    FLAG_FALSE_TERMINAL_A, FLAG_FALSE_TERMINAL_B, FLAG_FALSE_TERMINAL_C,
    FLAG_FALSE_RESCUED, FLAG_FALSE_UPGRADED, FLAG_FALSE_DONE
};
static const u16 sTpUnderworldFlags[] = {
    FLAG_UNDERWORLD_INTRO, FLAG_UNDERWORLD_DONE, FLAG_RUSTY_UNLOCKED
};
static const u16 sTpRustyFlags[] = {
    FLAG_RUSTY_GHOST_PARTY, FLAG_RUSTY_GHOST_CAUGHT,
    FLAG_RUSTY_RESCUED, FLAG_RUSTY_DONE, FLAG_RUSTY_DERUSTERS
};

static void TpSetFlags(const u16 *flags, u16 count)
{
    u16 i;
    for (i = 0; i < count; i++)
        FlagSet(flags[i]);
}

static bool8 TpGrantItem(u16 item, u16 count, u16 flag)
{
    if (FlagGet(flag))
        return TRUE;
    if (!AddBagItem(item, count))
        return FALSE;
    FlagSet(flag);
    return TRUE;
}

static bool8 TpGrantStoryItems(u8 chapter)
{
    if (chapter > STORY_ETTY)
    {
        if (!CheckBagHasItem(ITEM_WORLD_MAP, 1) && !AddBagItem(ITEM_WORLD_MAP, 1))
            return FALSE;
        if (!TpGrantItem(ITEM_POTION, 1, FLAG_ETTY_EREE_GUARD_OIL_GIVEN)
         || !TpGrantItem(ITEM_FIRE_STONE, 1, FLAG_ETTY_EREE_FIRE_STONE_TAKEN))
            return FALSE;
    }
    if (chapter > STORY_MININGVILLE)
    {
        if (!TpGrantItem(ITEM_POTION, 2, FLAG_MININGVILLE_JADEN_OIL_GIVEN)
         || !TpGrantItem(ITEM_POKE_BALL, 40, FLAG_MININGVILLE_JADEN_BOARDS_GIVEN))
            return FALSE;
    }
    if (chapter > STORY_KRITTY && !CheckBagHasItem(ITEM_VERY_IMPORTANT_LETTER, 1)
     && !AddBagItem(ITEM_VERY_IMPORTANT_LETTER, 1))
        return FALSE;
    if (chapter > STORY_SKYLANDS_1)
    {
        if (!TpGrantItem(ITEM_POKE_BALL, 20, FLAG_SKYLANDS_REWARD_BOARDS)
         || !TpGrantItem(ITEM_RARE_CANDY, 5, FLAG_SKYLANDS_REWARD_GEARS))
            return FALSE;
        if (!FlagGet(FLAG_SKYLANDS_REWARD_MONEY))
        {
            AddMoney(&gSaveBlock1Ptr->money, 35000);
            FlagSet(FLAG_SKYLANDS_REWARD_MONEY);
        }
    }
    if (chapter > STORY_CHIBIVERSE && !TpGrantItem(ITEM_ULTRA_BALL, 1, FLAG_CHIBI_DISC_GIVEN))
        return FALSE;
    if (chapter > STORY_FOOD_REALM
     && (!TpGrantItem(ITEM_MYSTERIOUS_KEY, 1, FLAG_FOOD_KEY_FOUND)
      || (!FlagGet(FLAG_FOOD_STONE_SPENT) && !TpGrantItem(ITEM_COSMIC_STONE, 1, FLAG_FOOD_STONE_GIVEN))))
        return FALSE;
    if (chapter > STORY_SKYLANDS_2
     && !TpGrantItem(ITEM_PALACE_ACCESS_CARD, 1, FLAG_FALSE_CARD))
        return FALSE;
    // The False Princess and Underworld royals can still hand out unclaimed
    // rewards. Do not mark rewards as collected merely for visiting.
    return TRUE;
}

static void TpApplyRealm(u8 realm)
{
    u16 i, needed = 0, freeSlots = PARTY_SIZE - CalculatePlayerPartyCount();
    u8 b;
    u8 chapter = sTpStoryChapter[realm];
    u16 map = MAP_ETTY;
    s8 x = 14, y = 9;
    struct Pokemon mon;

    if (!CalculatePlayerPartyCount())
    {
        ShowCheatResult(sTpNeedStarter);
        return;
    }
    for (i = 0; i < ARRAY_COUNT(sTpRoster); i++)
        if (sTpRoster[i].chapter < chapter && TpNeedsStoryMon(sTpRoster[i].species))
            needed++;
    for (b = 0; b < TOTAL_BOXES_COUNT; b++)
        freeSlots += IN_BOX_COUNT - CountMonsInBox(b);
    if (needed > freeSlots)
    {
        ShowCheatResult(sTpFull);
        return;
    }
    if (!TpGrantStoryItems(chapter))
    {
        ShowCheatResult(sTpItemsFull);
        return;
    }
    for (i = 0; i < ARRAY_COUNT(sTpRoster); i++)
    {
        u16 species = sTpRoster[i].species;
        if (sTpRoster[i].chapter >= chapter)
            continue;
        if (TpNeedsStoryMon(species))
        {
            CreateMon(&mon, species, sTpRoster[i].level, 32, FALSE, 0, OT_ID_PLAYER_ID, 0);
            if (GiveMonToPlayer(&mon) == MON_CANT_GIVE)
            {
                ShowCheatResult(sTpFull);
                return;
            }
        }
        GetSetPokedexFlag(SpeciesToNationalPokedexNum(species), FLAG_SET_SEEN);
        GetSetPokedexFlag(SpeciesToNationalPokedexNum(species), FLAG_SET_CAUGHT);
    }
    if (chapter > STORY_ETTY)
        TpSetFlags(sTpEttyFlags, ARRAY_COUNT(sTpEttyFlags));
    if (chapter > STORY_MININGVILLE)
        TpSetFlags(sTpMiningFlags, ARRAY_COUNT(sTpMiningFlags));
    if (chapter > STORY_KRITTY)
    {
        TpSetFlags(sTpKrittyFlags, ARRAY_COUNT(sTpKrittyFlags));
        FlagSet(FLAG_SKYLANDS_LETTER_RECEIVED);
        FlagSet(FLAG_HIDE_ROUSE_LETTER_MOM);
    }
    if (chapter > STORY_SKYLANDS_1)
        TpSetFlags(sTpSkyFlags, ARRAY_COUNT(sTpSkyFlags));
    if (chapter > STORY_CHIBIVERSE)
        TpSetFlags(sTpChibiFlags, ARRAY_COUNT(sTpChibiFlags));
    if (chapter > STORY_FOOD_REALM)
        TpSetFlags(sTpFoodFlags, ARRAY_COUNT(sTpFoodFlags));
    if (chapter > STORY_SKYLANDS_2)
        TpSetFlags(sTpFalsePrincessFlags, ARRAY_COUNT(sTpFalsePrincessFlags));
    if (chapter > STORY_UNDERWORLD)
        TpSetFlags(sTpUnderworldFlags, ARRAY_COUNT(sTpUnderworldFlags));
    if (chapter > STORY_RUSTY_REALM)
        TpSetFlags(sTpRustyFlags, ARRAY_COUNT(sTpRustyFlags));
    switch (realm)
    {
    case TP_MININGVILLE: map = MAP_MINING_VILLE_ARRIVAL; x = 16; y = 14; FlagSet(FLAG_MININGVILLE_ARRIVED_BY_BOAT); break;
    case TP_KRITTY: map = MAP_KRITTY_DOCKS; x = 10; y = 14; break;
    case TP_SKYLANDS_1:
        map = MAP_SKYLANDS_DESTROYED; x = 16; y = 21;
        FlagSet(FLAG_SKYLANDS_ARRIVED);
        break;
    case TP_CHIBIVERSE: map = MAP_CHIBI_VERSE; x = 12; y = 15; break;
    case TP_FOOD_REALM: map = MAP_FOOD_REALM; x = 16; y = 23; break;
    case TP_VOID: map = MAP_REALM_VOID; x = VOID_SPAWN_X; y = VOID_SPAWN_Y; break;
    case TP_SKYLANDS_2:
        map = MAP_SKYLANDS_RESTORED; x = 16; y = 19; break;
    case TP_UNDERWORLD:
        map = MAP_UNDERWORLD;
        x = UNDERWORLD_ARRIVAL_X;
        y = UNDERWORLD_ARRIVAL_Y;
        break;
    case TP_RUSTY_REALM:
        map = MAP_RUSTY_REALM;
        x = RUSTY_ARRIVAL_X;
        y = RUSTY_ARRIVAL_Y;
        break;
    case TP_CORRUPTED_REALM:
        // Only the cheat can open this return portal without Legendary Machine.
        FlagSet(FLAG_CORRUPTED_TP_ACCESS);
        map = MAP_CORRUPTED_REALM;
        x = 10;
        y = 12;
        break;
    }
    SetWarpDestination(MAP_GROUP(map), MAP_NUM(map), WARP_ID_NONE, x, y);
    DoWarp();
}

static void OpenTpRealmMenu(void);
static void OpenTpSkyMenu(void);

static void Task_SelectTpRealm(u8 taskId)
{
    s32 choice;
    // Do not reuse the button press that opened this menu in the same frame.
    if (!gTasks[taskId].data[2])
    {
        if (JOY_HELD(A_BUTTON | B_BUTTON))
            return;
        gTasks[taskId].data[2] = TRUE;
        return;
    }
    choice = ListMenu_ProcessInput(gTasks[taskId].data[0]);
    if (choice == LIST_NOTHING_CHOSEN)
        return;
    DestroyListMenuTask(gTasks[taskId].data[0], NULL, NULL);
    ClearStdWindowAndFrame(gTasks[taskId].data[1], TRUE);
    RemoveWindow(gTasks[taskId].data[1]);
    DestroyTask(taskId);
    if (choice == TP_SKYLANDS_1)
        OpenTpSkyMenu();
    else if (choice >= TP_ETTY && choice < ARRAY_COUNT(sTpStoryChapter))
        TpApplyRealm(choice);
    else
        OpenRobomonCheatEntry();
}

static void OpenTpRealmMenu(void)
{
    struct WindowTemplate window = {0, 2, 1, 17, 18, 15, 0x139};
    struct ListMenuTemplate list = {0};
    u8 taskId = CreateTask(Task_SelectTpRealm, 80);
    u8 windowId = AddWindow(&window);
    DrawStdWindowFrame(windowId, FALSE);
    list.items = sTpRealms;
    list.totalItems = ARRAY_COUNT(sTpRealms);
    list.maxShowed = 8;
    list.windowId = windowId;
    list.item_X = 8;
    list.cursor_X = 0;
    list.upText_Y = 3;
    list.cursorPal = TEXT_COLOR_DARK_GRAY;
    list.fillValue = TEXT_COLOR_WHITE;
    list.cursorShadowPal = TEXT_COLOR_LIGHT_GRAY;
    list.fontId = FONT_NORMAL;
    gTasks[taskId].data[0] = ListMenuInit(&list, 0, 0);
    gTasks[taskId].data[1] = windowId;
    CopyWindowToVram(windowId, COPYWIN_FULL);
}

static void Task_SelectTpSkyPart(u8 taskId)
{
    s32 choice;
    // Do not reuse the button press that opened this menu in the same frame.
    if (!gTasks[taskId].data[2])
    {
        if (JOY_HELD(A_BUTTON | B_BUTTON))
            return;
        gTasks[taskId].data[2] = TRUE;
        return;
    }
    choice = ListMenu_ProcessInput(gTasks[taskId].data[0]);
    if (choice == LIST_NOTHING_CHOSEN)
        return;
    DestroyListMenuTask(gTasks[taskId].data[0], NULL, NULL);
    ClearStdWindowAndFrame(gTasks[taskId].data[1], TRUE);
    RemoveWindow(gTasks[taskId].data[1]);
    DestroyTask(taskId);
    if (choice == 0)
        TpApplyRealm(TP_SKYLANDS_1);
    else if (choice == 1)
        TpApplyRealm(TP_SKYLANDS_2);
    else
        OpenTpRealmMenu();
}

static void OpenTpSkyMenu(void)
{
    struct WindowTemplate window = {0, 1, 1, 28, 8, 15, 0x139};
    struct ListMenuTemplate list = {0};
    u8 taskId = CreateTask(Task_SelectTpSkyPart, 80);
    u8 windowId = AddWindow(&window);
    DrawStdWindowFrame(windowId, FALSE);
    list.items = sTpSkyParts;
    list.totalItems = ARRAY_COUNT(sTpSkyParts);
    list.maxShowed = ARRAY_COUNT(sTpSkyParts);
    list.windowId = windowId;
    list.item_X = 8;
    list.cursor_X = 0;
    list.upText_Y = 3;
    list.cursorPal = TEXT_COLOR_DARK_GRAY;
    list.fillValue = TEXT_COLOR_WHITE;
    list.cursorShadowPal = TEXT_COLOR_LIGHT_GRAY;
    list.fontId = FONT_NORMAL;
    gTasks[taskId].data[0] = ListMenuInit(&list, 0, 0);
    gTasks[taskId].data[1] = windowId;
    CopyWindowToVram(windowId, COPYWIN_FULL);
}

static void Task_SelectRobomonCheat(u8 taskId)
{
    s32 choice;
    // Do not reuse the button press that opened this menu in the same frame.
    if (!gTasks[taskId].data[2])
    {
        if (JOY_HELD(A_BUTTON | B_BUTTON))
            return;
        gTasks[taskId].data[2] = TRUE;
        return;
    }
    choice = ListMenu_ProcessInput(gTasks[taskId].data[0]);
    if (choice == LIST_NOTHING_CHOSEN)
        return;
    DestroyListMenuTask(gTasks[taskId].data[0], NULL, NULL);
    ClearStdWindowAndFrame(gTasks[taskId].data[1], TRUE);
    RemoveWindow(gTasks[taskId].data[1]);
    DestroyTask(taskId);
    if (choice == CHEAT_TPANYWHERE)
    {
        if (CalculatePlayerPartyCount())
            OpenTpRealmMenu();
        else
        {
            CleanupOverworldWindowsAndTilemaps();
            ShowCheatResult(sTpNeedStarter);
        }
    }
    else if (choice == CHEAT_CUSTOM_ROBOMON)
    {
        if (CalculatePlayerPartyCount())
            OpenRobomonCustomCheat();
        else
        {
            CleanupOverworldWindowsAndTilemaps();
            ShowCheatResult(sTpNeedStarter);
        }
    }
    else if (choice >= 0 && choice < ARRAY_COUNT(sCheatCodes))
    {
        StringCopy(sCheatEntry, sCheatCodes[choice]);
        CleanupOverworldWindowsAndTilemaps();
        CB2_ApplyRobomonCheat();
    }
    else
    {
        CleanupOverworldWindowsAndTilemaps();
        CB2_ReturnToFieldWithOpenMenu();
    }
}

void OpenRobomonCheatEntry(void)
{
    struct WindowTemplate window = {0, 2, 1, 17, 18, 15, 0x139};
    struct ListMenuTemplate list = {0};
    u8 taskId = CreateTask(Task_SelectRobomonCheat, 80);
    u8 windowId = AddWindow(&window);
    LoadMessageBoxAndBorderGfx();
    DrawStdWindowFrame(windowId, FALSE);
    list.items = sSelectableCheats;
    list.totalItems = ARRAY_COUNT(sSelectableCheats);
    list.maxShowed = 8;
    list.windowId = windowId;
    list.item_X = 8;
    list.cursor_X = 0;
    list.upText_Y = 3;
    list.cursorPal = TEXT_COLOR_DARK_GRAY;
    list.fillValue = TEXT_COLOR_WHITE;
    list.cursorShadowPal = TEXT_COLOR_LIGHT_GRAY;
    list.fontId = FONT_NORMAL;
    gTasks[taskId].data[0] = ListMenuInit(&list, 0, 0);
    gTasks[taskId].data[1] = windowId;
    CopyWindowToVram(windowId, COPYWIN_FULL);
}

bool8 CanRobomonTrain(void)
{
    u16 slot = gSpecialVar_0x8004;
    u8 i;

    if (slot >= PARTY_SIZE || !CanGainLevels(slot)
     || GetMonData(&gPlayerParty[slot], MON_DATA_MAIL) != MAIL_NONE)
        return FALSE;

    for (i = 0; i < PARTY_SIZE; i++)
    {
        if (i != slot
         && GetMonData(&gPlayerParty[i], MON_DATA_SPECIES) != SPECIES_NONE
         && !GetMonData(&gPlayerParty[i], MON_DATA_SANITY_IS_EGG))
            return TRUE;
    }
    return FALSE;
}

bool8 CanAffordRobomonTraining(void)
{
    u16 package = gSpecialVar_0x8005;
    return package < ARRAY_COUNT(sTrainingPackages)
        && GetMoney(&gSaveBlock1Ptr->money) >= sTrainingPackages[package].price;
}

bool8 DepositRobomonForTraining(void)
{
    u16 slot = gSpecialVar_0x8004;
    u16 package = gSpecialVar_0x8005;
    u8 count = CalculatePlayerPartyCount();

    if (FlagGet(FLAG_KRITTY_TRAINING_OCCUPIED)
     || slot >= count || !CanRobomonTrain() || !CanAffordRobomonTraining())
        return FALSE;

    gSaveBlock1Ptr->trainingDeposit.mon = gPlayerParty[slot];
    gSaveBlock1Ptr->trainingDeposit.targetLevel =
        min(MAX_LEVEL, GetMonData(&gPlayerParty[slot], MON_DATA_LEVEL) + sTrainingPackages[package].levels);
    RemoveMoney(&gSaveBlock1Ptr->money, sTrainingPackages[package].price);
    for (; slot + 1 < count; slot++)
        gPlayerParty[slot] = gPlayerParty[slot + 1];
    ZeroMonData(&gPlayerParty[count - 1]);
    CalculatePlayerPartyCount();
    FlagSet(FLAG_KRITTY_TRAINING_OCCUPIED);
    return TRUE;
}

void CollectRobomonFromTraining(void)
{
    u8 targets[PARTY_SIZE] = {0};
    u8 slot = CalculatePlayerPartyCount();

    if (!FlagGet(FLAG_KRITTY_TRAINING_OCCUPIED) || slot >= PARTY_SIZE)
    {
        gSpecialVar_Result = FALSE;
        SetMainCallback2(CB2_ReturnToFieldContinueScript);
        return;
    }

    gPlayerParty[slot] = gSaveBlock1Ptr->trainingDeposit.mon;
    targets[slot] = gSaveBlock1Ptr->trainingDeposit.targetLevel;
    ZeroMonData(&gSaveBlock1Ptr->trainingDeposit.mon);
    gSaveBlock1Ptr->trainingDeposit.targetLevel = 0;
    CalculatePlayerPartyCount();
    FlagClear(FLAG_KRITTY_TRAINING_OCCUPIED);
    gSpecialVar_Result = TRUE;
    CleanupOverworldWindowsAndTilemaps();
    StartRobomonLevelBatch(targets, CB2_ReturnToFieldContinueScript);
}
