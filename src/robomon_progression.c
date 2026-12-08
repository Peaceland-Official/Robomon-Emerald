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
#include "constants/underworld.h"
#include "constants/rusty_realm.h"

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
};

static const u8 sCheatCodes[][12] =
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

static EWRAM_DATA u8 sCheatEntry[12] = {0};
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

static const struct ListMenuItem sTpRealms[] =
{
    {sTpEtty, 0}, {sTpMining, 1}, {sTpKritty, 2},
    {sTpSkylands, 3}, {sTpChibi, 4}, {sTpFood, 5}, {sTpVoid, 6},
    {sTpUnderworld, 8}, {sTpRustyRealm, 9}, {sTpCorruptedRealm, 10},
};

// Only story encounters and progression-required ROBOMON are granted.
static const struct { u16 species; u8 chapter; u8 level; } sTpRoster[] =
{
    {SPECIES_CIVILLIAN, 0, 10},
    {SPECIES_THE_CONTROLLER, 0, 30},
    {SPECIES_PROWER, 1, 30},
    {SPECIES_CHIBIBUILD, 4, 34},
    {SPECIES_CHIBISOCK, 4, 38},
    {SPECIES_CHIBIKING_BUILDING, 4, 42},
    {SPECIES_CHIBI_KING, 4, 50},
    {SPECIES_RITTY, 4, 45},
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
    if (chapter > 0)
    {
        if (!CheckBagHasItem(ITEM_WORLD_MAP, 1) && !AddBagItem(ITEM_WORLD_MAP, 1))
            return FALSE;
        if (!TpGrantItem(ITEM_POTION, 1, FLAG_ETTY_EREE_GUARD_OIL_GIVEN)
         || !TpGrantItem(ITEM_FIRE_STONE, 1, FLAG_ETTY_EREE_FIRE_STONE_TAKEN))
            return FALSE;
    }
    if (chapter > 1)
    {
        if (!TpGrantItem(ITEM_POTION, 2, FLAG_MININGVILLE_JADEN_OIL_GIVEN)
         || !TpGrantItem(ITEM_POKE_BALL, 40, FLAG_MININGVILLE_JADEN_BOARDS_GIVEN))
            return FALSE;
    }
    if (chapter > 2 && !CheckBagHasItem(ITEM_VERY_IMPORTANT_LETTER, 1)
     && !AddBagItem(ITEM_VERY_IMPORTANT_LETTER, 1))
        return FALSE;
    if (chapter > 3)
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
    if (chapter > 4 && !TpGrantItem(ITEM_ULTRA_BALL, 1, FLAG_CHIBI_DISC_GIVEN))
        return FALSE;
    return TRUE;
}

static void TpApplyRealm(u8 realm)
{
    u16 i, needed = 0, freeSlots = PARTY_SIZE - CalculatePlayerPartyCount();
    u8 b;
    // The Void is a hub. Skylands Part 2 and the Underworld come after ChibiVerse.
    u8 chapter = realm == 6 ? 4 : realm == 7 || realm == 8 ? 5 : realm;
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
    // The late-realm shortcuts grant the missing roster without advancing quests or granting items.
    if (realm != 9 && realm != 10 && !TpGrantStoryItems(chapter))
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
    if (realm == 9 || realm == 10)
    {
        // Restore hub travel without marking Legendary Machine or the Corrupted One caught.
        FlagSet(FLAG_RUSTY_UNLOCKED);
        if (realm == 10)
            SetWarpDestination(MAP_GROUP(MAP_CORRUPTED_REALM), MAP_NUM(MAP_CORRUPTED_REALM),
                               WARP_ID_NONE, 10, 12);
        else
            SetWarpDestination(MAP_GROUP(MAP_RUSTY_REALM), MAP_NUM(MAP_RUSTY_REALM),
                               WARP_ID_NONE, RUSTY_ARRIVAL_X, RUSTY_ARRIVAL_Y);
        DoWarp();
        return;
    }

    if (chapter > 0)
        TpSetFlags(sTpEttyFlags, ARRAY_COUNT(sTpEttyFlags));
    if (chapter > 1)
        TpSetFlags(sTpMiningFlags, ARRAY_COUNT(sTpMiningFlags));
    if (chapter > 2)
    {
        TpSetFlags(sTpKrittyFlags, ARRAY_COUNT(sTpKrittyFlags));
        FlagSet(FLAG_SKYLANDS_LETTER_RECEIVED);
        FlagSet(FLAG_HIDE_ROUSE_LETTER_MOM);
    }
    if (chapter > 3)
        TpSetFlags(sTpSkyFlags, ARRAY_COUNT(sTpSkyFlags));
    if (chapter > 4)
        TpSetFlags(sTpChibiFlags, ARRAY_COUNT(sTpChibiFlags));
    switch (realm)
    {
    case 1: map = MAP_MINING_VILLE_ARRIVAL; x = 16; y = 14; FlagSet(FLAG_MININGVILLE_ARRIVED_BY_BOAT); break;
    case 2: map = MAP_KRITTY_DOCKS; x = 10; y = 14; break;
    case 3:
        map = MAP_SKYLANDS_DESTROYED; x = 16; y = 21;
        FlagSet(FLAG_SKYLANDS_ARRIVED);
        break;
    case 4: map = MAP_CHIBI_VERSE; x = 12; y = 15; break;
    case 5: map = MAP_FOOD_REALM; x = 16; y = 23; break;
    case 6: map = MAP_REALM_VOID; x = 9; y = 11; break;
    case 7:
        // The False Princess opening requires the Food Realm victory.
        FlagSet(FLAG_FOOD_CRIME_DEFEATED);
        map = MAP_SKYLANDS_RESTORED; x = 16; y = 19; break;
    case 8:
        map = MAP_UNDERWORLD;
        x = UNDERWORLD_ARRIVAL_X;
        y = UNDERWORLD_ARRIVAL_Y;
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
    if (choice == 3)
        OpenTpSkyMenu();
    else if ((choice >= 0 && choice <= 6) || choice == 8 || choice == 9 || choice == 10)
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
        TpApplyRealm(3);
    else if (choice == 1)
        TpApplyRealm(7);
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
