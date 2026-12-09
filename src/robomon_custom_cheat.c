#include "global.h"
#include "list_menu.h"
#include "main.h"
#include "malloc.h"
#include "menu.h"
#include "new_game.h"
#include "overworld.h"
#include "pokemon.h"
#include "random.h"
#include "robomon_progression.h"
#include "script.h"
#include "string_util.h"
#include "task.h"
#include "text.h"

extern const u8 EventScript_RobomonCheatResult[];

enum
{
    CUSTOM_SPECIES,
    CUSTOM_LEVEL,
    CUSTOM_VARIANT,
};

static const u8 sLevelTitle[] = _("CHOOSE ITS LEVEL");
static const u8 sLevelLabel[] = _("LEVEL");
static const u8 sLevelStep[] = _("UP/DOWN: 1    LEFT/RIGHT: 10");
static const u8 sLevelConfirm[] = _("A: NEXT      B: BACK");
static const u8 sGrantNormal[] = _("Create normal");
static const u8 sGrantShiny[] = _("Create shiny");
static const u8 sPartyResult[] = _("Added to your party!");
static const u8 sBoxResult[] = _("Sent to your Box!");
static const u8 sFullResult[] = _("Free up space in your party\nor Box first.");
static const u8 sErrorResult[] = _("Could not create this ROBOMON.");

static const struct ListMenuItem sVariantItems[] =
{
    {sGrantNormal, 0},
    {sGrantShiny, 1},
};

static EWRAM_DATA struct ListMenuItem *sSpeciesItems = NULL;
static EWRAM_DATA u16 sSpeciesCount = 0;

#define tWindow       data[0]
#define tPage         data[1]
#define tListTask     data[2]
#define tSpecies      data[3]
#define tLevel        data[4]
#define tScroll       data[5]
#define tRow          data[6]
#define tInputReady   data[7]

static void Task_CustomRobomon(u8 taskId);

static const u8 *CustomSpeciesName(u16 species)
{
    // Full player-facing names for records whose saved names are shortened.
    switch (species)
    {
    case SPECIES_THE_CONTROLLER:
    {
        static const u8 name[] = _("THE CONTROLLER");
        return name;
    }
    case SPECIES_NOBLE_SPRIT:
    {
        static const u8 name[] = _("NOBLE SPRIT");
        return name;
    }
    case SPECIES_BABY_CIVILLIAN:
    {
        static const u8 name[] = _("BABY CIVILLIAN");
        return name;
    }
    case SPECIES_BABY_TRICKY:
    {
        static const u8 name[] = _("BABY TRICKY");
        return name;
    }
    case SPECIES_SPOILED_CHIBI_KID:
    {
        static const u8 name[] = _("SPOILED CHIBIKID");
        return name;
    }
    case SPECIES_CHIBIKING_BUILDING:
    {
        static const u8 name[] = _("CHIBIKING BUILDING");
        return name;
    }
    case SPECIES_MAD_SCIENTIST:
    {
        static const u8 name[] = _("RIOT / THE MAD SCIENTIST");
        return name;
    }
    case SPECIES_DONUT_POLICE:
    {
        static const u8 name[] = _("DONUT POLICE");
        return name;
    }
    case SPECIES_PIZZA_STUDENT:
    {
        static const u8 name[] = _("PIZZA STUDENT");
        return name;
    }
    case SPECIES_PIZZA_JUDGE:
    {
        static const u8 name[] = _("PIZZA JUDGE");
        return name;
    }
    case SPECIES_CRIME_STEAK:
    {
        static const u8 name[] = _("CRIME STEAK");
        return name;
    }
    case SPECIES_CRIMINAL_STEAK:
    {
        static const u8 name[] = _("CRIMINAL STEAK");
        return name;
    }
    default: return GetSpeciesDisplayName(species);
    }
}

static bool8 BuildSpeciesMenu(void)
{
    u16 species, count = 0;
    for (species = 1; species < NUM_SPECIES; species++)
        count += IsRobomonSpecies(species);
    if (count == 0)
        return FALSE;
    sSpeciesItems = Alloc(count * sizeof(*sSpeciesItems));
    if (!sSpeciesItems)
        return FALSE;
    sSpeciesCount = 0;
    for (species = 1; species < NUM_SPECIES; species++)
    {
        const u8 *name;
        u16 pos;
        if (!IsRobomonSpecies(species))
            continue;

        name = CustomSpeciesName(species);
        pos = sSpeciesCount++;
        while (pos > 0 && StringCompare(sSpeciesItems[pos - 1].name, name) > 0)
        {
            sSpeciesItems[pos] = sSpeciesItems[pos - 1];
            pos--;
        }
        sSpeciesItems[pos].name = name;
        sSpeciesItems[pos].id = species;
    }
    return TRUE;
}

static void PrintLine(u8 window, const u8 *str, u8 x, u8 y)
{
    AddTextPrinterParameterized(window, FONT_NORMAL, str, x, y, TEXT_SKIP_DRAW, NULL);
}

static void ShowList(struct Task *task, const struct ListMenuItem *items, u16 count,
                     u8 visible, u8 top, u16 offset, u16 row)
{
    struct ListMenuTemplate list = {0};
    list.items = items;
    list.totalItems = count;
    list.maxShowed = visible;
    list.windowId = task->tWindow;
    list.item_X = 9;
    list.cursor_X = 1;
    list.upText_Y = top;
    list.cursorPal = TEXT_COLOR_DARK_GRAY;
    list.fillValue = TEXT_COLOR_WHITE;
    list.cursorShadowPal = TEXT_COLOR_LIGHT_GRAY;
    list.scrollMultiple = LIST_MULTIPLE_SCROLL_DPAD;
    list.fontId = FONT_NORMAL;
    task->tListTask = ListMenuInit(&list, offset, row);
}

static void PrintLevel(u8 window, u8 level, u8 y)
{
    u8 text[16];
    u8 *end = StringCopy(text, sLevelLabel);
    *end++ = CHAR_SPACE;
    ConvertIntToDecimalStringN(end, level, STR_CONV_MODE_LEFT_ALIGN, 3);
    PrintLine(window, text, 8, y);
}

static void ShowPage(struct Task *task, u8 page)
{
    u8 window = task->tWindow;
    task->tPage = page;
    task->tInputReady = FALSE;
    FillWindowPixelBuffer(window, PIXEL_FILL(TEXT_COLOR_WHITE));
    switch (page)
    {
    case CUSTOM_SPECIES:
        ShowList(task, sSpeciesItems, sSpeciesCount, 8, 4, task->tScroll, task->tRow);
        break;
    case CUSTOM_LEVEL:
        PrintLine(window, sLevelTitle, 8, 5);
        PrintLine(window, CustomSpeciesName(task->tSpecies), 8, 30);
        PrintLevel(window, task->tLevel, 53);
        PrintLine(window, sLevelStep, 8, 87);
        PrintLine(window, sLevelConfirm, 8, 105);
        break;
    case CUSTOM_VARIANT:
        ShowList(task, sVariantItems, ARRAY_COUNT(sVariantItems), ARRAY_COUNT(sVariantItems), 2, 0, 0);
        PrintLine(window, CustomSpeciesName(task->tSpecies), 8, 42);
        PrintLevel(window, task->tLevel, 60);
        break;
    }
    PutWindowTilemap(window);
    CopyWindowToVram(window, COPYWIN_FULL);
}

static void CloseCustomWindow(u8 taskId)
{
    u8 window = gTasks[taskId].tWindow;
    // The next screen uploads its own tilemap. Do not queue a copy
    // from pixels that RemoveWindow frees immediately.
    ClearStdWindowAndFrameToTransparent(window, FALSE);
    RemoveWindow(window);
    Free(sSpeciesItems);
    sSpeciesItems = NULL;
    DestroyTask(taskId);
}

static void ShowCustomResult(u8 taskId, const u8 *text)
{
    CloseCustomWindow(taskId);
    CleanupOverworldWindowsAndTilemaps();
    StringCopy(gStringVar1, text);
    ScriptContext_SetupScript(EventScript_RobomonCheatResult);
    CB2_ReturnToFieldContinueScript();
}

static void GrantCustomRobomon(u8 taskId, bool8 shiny)
{
    const struct Task *task = &gTasks[taskId];
    struct Pokemon mon;
    u32 otId, personality;
    u8 result;

    if (IsPlayerPartyAndPokemonStorageFull())
    {
        ShowCustomResult(taskId, sFullResult);
        return;
    }
    if (!IsRobomonSpecies(task->tSpecies) || task->tLevel < 1 || task->tLevel > MAX_LEVEL)
    {
        ShowCustomResult(taskId, sErrorResult);
        return;
    }

    otId = GetTrainerId(gSaveBlock2Ptr->playerTrainerId);
    if (shiny)
    {
        u16 low = Random();
        u16 high = (otId >> 16) ^ (u16)otId ^ low ^ (Random() % SHINY_ODDS);
        personality = ((u32)high << 16) | low;
    }
    else
    {
        do
            personality = Random32();
        while (IsShinyOtIdPersonality(otId, personality));
    }
    // Create with the actual player ID before encryption; use the native
    // checked grant for either the party or the Box. No story or Dex changes.
    CreateMon(&mon, task->tSpecies, task->tLevel, USE_RANDOM_IVS, TRUE,
              personality, OT_ID_PLAYER_ID, 0);
    result = GiveMonToPlayer(&mon);
    if (result == MON_GIVEN_TO_PARTY)
        ShowCustomResult(taskId, sPartyResult);
    else if (result == MON_GIVEN_TO_PC)
        ShowCustomResult(taskId, sBoxResult);
    else
        ShowCustomResult(taskId, sErrorResult);
}

static void Task_CustomRobomon(u8 taskId)
{
    struct Task *task = &gTasks[taskId];
    if (!task->tInputReady)
    {
        if (JOY_HELD(A_BUTTON | B_BUTTON))
            return;
        task->tInputReady = TRUE;
        return;
    }

    if (task->tPage == CUSTOM_LEVEL)
    {
        s16 next = task->tLevel;
        if (JOY_NEW(B_BUTTON))
            ShowPage(task, CUSTOM_SPECIES);
        else if (JOY_NEW(A_BUTTON))
            ShowPage(task, CUSTOM_VARIANT);
        else
        {
            if (JOY_REPEAT(DPAD_UP)) next++;
            if (JOY_REPEAT(DPAD_DOWN)) next--;
            if (JOY_REPEAT(DPAD_RIGHT | R_BUTTON)) next += 10;
            if (JOY_REPEAT(DPAD_LEFT | L_BUTTON)) next -= 10;
            next = max(1, min(MAX_LEVEL, next));
            if (next != task->tLevel)
            {
                task->tLevel = next;
                ShowPage(task, CUSTOM_LEVEL);
                // Redraw without resetting held-direction repeat.
                task->tInputReady = TRUE;
            }
        }
    }
    else
    {
        s32 choice = ListMenu_ProcessInput(task->tListTask);
        if (choice == LIST_NOTHING_CHOSEN)
            return;
        if (task->tPage == CUSTOM_SPECIES)
        {
            u16 offset, row;
            DestroyListMenuTask(task->tListTask, &offset, &row);
            task->tScroll = offset;
            task->tRow = row;
            if (choice == LIST_CANCEL)
            {
                CloseCustomWindow(taskId);
                OpenRobomonCheatEntry();
                return;
            }
            task->tSpecies = choice;
            ShowPage(task, CUSTOM_LEVEL);
        }
        else
        {
            DestroyListMenuTask(task->tListTask, NULL, NULL);
            if (choice == LIST_CANCEL)
                ShowPage(task, CUSTOM_LEVEL);
            else
                GrantCustomRobomon(taskId, choice == 1);
        }
    }
}

void OpenRobomonCustomCheat(void)
{
    // Keep menu tiles below the dialogue window and BG1/BG2 tilemaps.
    struct WindowTemplate window = {0, 1, 1, 24, 16, 15, 1};
    u8 taskId;
    struct Task *task;
    if (!BuildSpeciesMenu())
    {
        OpenRobomonCheatEntry();
        return;
    }
    taskId = CreateTask(Task_CustomRobomon, 80);
    task = &gTasks[taskId];
    task->tWindow = AddWindow(&window);
    task->tLevel = 5;
    DrawStdWindowFrame(task->tWindow, FALSE);
    ShowPage(task, CUSTOM_SPECIES);
}
