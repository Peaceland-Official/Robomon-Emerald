#include "global.h"
#include "event_data.h"
#include "item.h"
#include "main.h"
#include "menu.h"
#include "mail.h"
#include "money.h"
#include "naming_screen.h"
#include "list_menu.h"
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
};

static void Task_SelectRobomonCheat(u8 taskId)
{
    s32 choice = ListMenu_ProcessInput(gTasks[taskId].data[0]);
    if (choice == LIST_NOTHING_CHOSEN)
        return;
    DestroyListMenuTask(gTasks[taskId].data[0], NULL, NULL);
    ClearStdWindowAndFrame(gTasks[taskId].data[1], TRUE);
    RemoveWindow(gTasks[taskId].data[1]);
    DestroyTask(taskId);
    if (choice >= 0 && choice < ARRAY_COUNT(sCheatCodes))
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
