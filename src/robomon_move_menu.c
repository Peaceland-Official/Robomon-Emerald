#include "global.h"
#include "battle.h"
#include "battle_main.h"
#include "bg.h"
#include "data.h"
#include "menu.h"
#include "menu_helpers.h"
#include "palette.h"
#include "pokemon.h"
#include "pokemon_summary_screen.h"
#include "robomon_move_menu.h"
#include "sound.h"
#include "string_util.h"
#include "text.h"
#include "window.h"
#include "constants/moves.h"
#include "constants/rgb.h"
#include "constants/songs.h"

#define VISIBLE_MOVES 7

enum
{
    WIN_MOVES,
    WIN_DETAILS,
    WIN_DESCRIPTION,
};

static const struct BgTemplate sMoveMenuBg[] =
{
    { .bg = 0, .charBaseIndex = 0, .mapBaseIndex = 31 },
};

static const struct WindowTemplate sMoveMenuWindows[] =
{
    [WIN_MOVES] = { .bg = 0, .tilemapLeft = 1, .tilemapTop = 1, .width = 12, .height = 12, .paletteNum = 15, .baseBlock = 1 },
    [WIN_DETAILS] = { .bg = 0, .tilemapLeft = 15, .tilemapTop = 1, .width = 14, .height = 12, .paletteNum = 15, .baseBlock = 145 },
    [WIN_DESCRIPTION] = { .bg = 0, .tilemapLeft = 1, .tilemapTop = 14, .width = 28, .height = 5, .paletteNum = 15, .baseBlock = 313 },
    DUMMY_WIN_TEMPLATE,
};

static const u8 sColors[] = {TEXT_COLOR_WHITE, TEXT_COLOR_DARK_GRAY, TEXT_COLOR_LIGHT_GRAY};
static const u8 sTitle[] = _("Unlocked Moves");
static const u8 sPower[] = _("Power ");
static const u8 sAccuracy[] = _("Acc ");
static const u8 sPP[] = _("PP ");
static const u8 sPhysical[] = _("Physical");
static const u8 sSpecial[] = _("Special");
static const u8 sStatus[] = _("Status");
static const u8 sEmpty[] = _("-");
static const u8 sChooseMove[] = _("A: Select move     B: Back");
static const u8 sChooseSlot[] = _("A: Equip in slot     B: Cancel");
static const u8 sNoMoves[] = _("No unlocked moves.");
static const u8 sCursor[] = _("▶");

extern const struct Evolution gEvolutionTable[NUM_SPECIES][EVOS_PER_MON];

static EWRAM_DATA struct
{
    MainCallback returnCallback;
    u16 moves[MOVES_COUNT];
    u16 count;
    u16 selected;
    u16 first;
    u8 partySlot;
    u8 activeSlot;
    bool8 choosingSlot;
    bool8 exiting;
} sMoveMenu = {0};

static void AddUnlockedMove(u16 move)
{
    u16 i;

    if (move <= MOVE_NONE || move >= MOVES_COUNT)
        return;

    for (i = 0; i < sMoveMenu.count; i++)
        if (sMoveMenu.moves[i] == move)
            return;

    sMoveMenu.moves[sMoveMenu.count++] = move;
}

#include "data/pokemon/robomon_bonus_moves.h"

static void AddBonusMoves(const struct RobomonBonusMove *pool, u8 count, u8 level)
{
    u8 i;

    for (i = 0; i < count; i++)
        if (pool[i].level <= level)
            AddUnlockedMove(pool[i].move);
}

static void AddSpeciesMoves(u16 species, u16 maxLevel, u8 *visited)
{
    const u16 *entry;
    u16 parent;
    u8 evolution;

    if (visited[species])
        return;

    visited[species] = TRUE;
    for (entry = gLevelUpLearnsets[species]; *entry != LEVEL_UP_END; entry++)
        if ((*entry >> 9) <= maxLevel)
            AddUnlockedMove(*entry & LEVEL_UP_MOVE_ID);

    for (parent = 1; parent < NUM_SPECIES; parent++)
    {
        for (evolution = 0; evolution < EVOS_PER_MON; evolution++)
        {
            if (gEvolutionTable[parent][evolution].targetSpecies == species)
                AddSpeciesMoves(parent, maxLevel, visited);
        }
    }
}

static void GetUnlockedMoves(void)
{
    struct Pokemon *mon = &gPlayerParty[sMoveMenu.partySlot];
    u8 visited[NUM_SPECIES] = {0};
    u16 species = GetMonData(mon, MON_DATA_SPECIES_OR_EGG);
    u8 level = GetMonData(mon, MON_DATA_LEVEL);
    u8 slot;

    sMoveMenu.count = 0;
    if (species == SPECIES_NONE || species == SPECIES_EGG || species >= NUM_SPECIES)
        return;

    AddSpeciesMoves(species, level, visited);
    if (IsRobomonSpecies(species))
    {
        u8 type1 = gSpeciesInfo[species].types[0];
        u8 type2 = gSpeciesInfo[species].types[1];

        if (type1 < NUMBER_OF_MON_TYPES)
            AddBonusMoves(sRobomonTypeMoves[type1], ARRAY_COUNT(sRobomonTypeMoves[0]), level);
        if (type2 != type1 && type2 < NUMBER_OF_MON_TYPES)
            AddBonusMoves(sRobomonTypeMoves[type2], ARRAY_COUNT(sRobomonTypeMoves[0]), level);
        AddBonusMoves(sRobomonUtilityMoves, ARRAY_COUNT(sRobomonUtilityMoves), level);
    }

    for (slot = 0; slot < MAX_MON_MOVES; slot++)
        AddUnlockedMove(GetMonData(mon, MON_DATA_MOVE1 + slot));
}

static void Print(u8 window, u8 x, u8 y, const u8 *text)
{
    AddTextPrinterParameterized4(window, FONT_SMALL, x, y, 0, 0, sColors, TEXT_SKIP_DRAW, text);
}

static void PrintStat(u8 x, u8 y, const u8 *title, u8 value)
{
    u8 text[20];
    u8 *number = StringCopy(text, title);
    if (value != 0)
        ConvertIntToDecimalStringN(number, value, STR_CONV_MODE_LEFT_ALIGN, 3);
    else
        StringCopy(number, sEmpty);
    Print(WIN_DETAILS, x, y, text);
}

static void DrawMoveMenu(void)
{
    struct Pokemon *mon = &gPlayerParty[sMoveMenu.partySlot];
    u8 i;

    for (i = WIN_MOVES; i <= WIN_DESCRIPTION; i++)
        FillWindowPixelBuffer(i, PIXEL_FILL(TEXT_COLOR_WHITE));

    Print(WIN_MOVES, 4, 0, sTitle);
    for (i = 0; i < VISIBLE_MOVES && sMoveMenu.first + i < sMoveMenu.count; i++)
    {
        u16 row = sMoveMenu.first + i;
        u8 y = 14 + 11 * i;

        if (!sMoveMenu.choosingSlot && row == sMoveMenu.selected)
            Print(WIN_MOVES, 0, y, sCursor);
        Print(WIN_MOVES, 10, y, gMoveNames[sMoveMenu.moves[row]]);
    }

    if (sMoveMenu.count != 0)
    {
        u16 move = sMoveMenu.moves[sMoveMenu.selected];
        const struct BattleMove *info = &gBattleMoves[move];
        const u8 *category = sStatus;

        if (info->power != 0)
            category = IS_TYPE_PHYSICAL(info->type) ? sPhysical : sSpecial;
        Print(WIN_DETAILS, 2, 0, gMoveNames[move]);
        Print(WIN_DETAILS, 2, 12, gTypeNames[info->type]);
        Print(WIN_DETAILS, 61, 12, category);
        PrintStat(2, 24, sPower, info->power == 1 ? 0 : info->power);
        PrintStat(61, 24, sAccuracy, info->accuracy);
        PrintStat(2, 36, sPP, info->pp);
        Print(WIN_DESCRIPTION, 3, 0, gMoveDescriptionPointers[move - 1]);
    }
    else
    {
        Print(WIN_DESCRIPTION, 3, 0, sNoMoves);
    }

    for (i = 0; i < MAX_MON_MOVES; i++)
    {
        u8 text[32];
        u8 *end = ConvertIntToDecimalStringN(text, i + 1, STR_CONV_MODE_LEFT_ALIGN, 1);
        u16 move = GetMonData(mon, MON_DATA_MOVE1 + i);
        u8 y = 48 + 12 * i;

        *end++ = CHAR_SPACE;
        end = StringCopy(end, move == MOVE_NONE ? sEmpty : gMoveNames[move]);
        if (move != MOVE_NONE)
        {
            *end++ = CHAR_SPACE;
            ConvertIntToDecimalStringN(end, GetMonData(mon, MON_DATA_PP1 + i), STR_CONV_MODE_LEFT_ALIGN, 2);
        }
        if (sMoveMenu.choosingSlot && i == sMoveMenu.activeSlot)
            Print(WIN_DETAILS, 0, y, sCursor);
        Print(WIN_DETAILS, 9, y, text);
    }

    Print(WIN_DESCRIPTION, 3, 26, sMoveMenu.choosingSlot ? sChooseSlot : sChooseMove);
    for (i = WIN_MOVES; i <= WIN_DESCRIPTION; i++)
        CopyWindowToVram(i, COPYWIN_GFX);
}

static u8 GetSelectableSlots(void)
{
    struct Pokemon *mon = &gPlayerParty[sMoveMenu.partySlot];
    u16 selected = sMoveMenu.moves[sMoveMenu.selected];
    bool8 equipped = FALSE;
    u8 slots;

    for (slots = 0; slots < MAX_MON_MOVES; slots++)
    {
        u16 move = GetMonData(mon, MON_DATA_MOVE1 + slots);
        if (move == MOVE_NONE)
            return equipped ? slots : slots + 1;
        if (move == selected)
            equipped = TRUE;
    }
    return MAX_MON_MOVES;
}

static void EquipSelectedMove(void)
{
    struct Pokemon *mon = &gPlayerParty[sMoveMenu.partySlot];
    u16 move = sMoveMenu.moves[sMoveMenu.selected];
    u8 slot = sMoveMenu.activeSlot;
    u16 oldMove = GetMonData(mon, MON_DATA_MOVE1 + slot);
    u8 oldPP = GetMonData(mon, MON_DATA_PP1 + slot);
    u8 i;

    if (oldMove == move)
        return;

    for (i = 0; i < MAX_MON_MOVES; i++)
    {
        if (GetMonData(mon, MON_DATA_MOVE1 + i) == move)
        {
            u8 pp = GetMonData(mon, MON_DATA_PP1 + i);
            u8 bonuses = GetMonData(mon, MON_DATA_PP_BONUSES);
            u8 slotBonus = (bonuses >> (2 * slot)) & 3;
            u8 otherBonus = (bonuses >> (2 * i)) & 3;

            bonuses &= ~((3 << (2 * slot)) | (3 << (2 * i)));
            bonuses |= (slotBonus << (2 * i)) | (otherBonus << (2 * slot));
            SetMonData(mon, MON_DATA_MOVE1 + i, &oldMove);
            SetMonData(mon, MON_DATA_PP1 + i, &oldPP);
            SetMonData(mon, MON_DATA_MOVE1 + slot, &move);
            SetMonData(mon, MON_DATA_PP1 + slot, &pp);
            SetMonData(mon, MON_DATA_PP_BONUSES, &bonuses);
            return;
        }
    }

    // The slot carries its remaining PP budget. A change never creates PP,
    // including when a depleted move is removed and immediately re-equipped.
    oldPP = min(oldPP, gBattleMoves[move].pp);
    SetMonData(mon, MON_DATA_MOVE1 + slot, &move);
    SetMonData(mon, MON_DATA_PP1 + slot, &oldPP);
    RemoveMonPPBonus(mon, slot);
}

static void RefreshUnlockedMoves(void)
{
    u16 selectedMove = sMoveMenu.moves[sMoveMenu.selected];
    u16 i;

    GetUnlockedMoves();
    for (i = 0; i < sMoveMenu.count; i++)
    {
        if (sMoveMenu.moves[i] == selectedMove)
        {
            sMoveMenu.selected = i;
            break;
        }
    }

    if (sMoveMenu.selected < sMoveMenu.first)
        sMoveMenu.first = sMoveMenu.selected;
    else if (sMoveMenu.selected >= sMoveMenu.first + VISIBLE_MOVES)
        sMoveMenu.first = sMoveMenu.selected - VISIBLE_MOVES + 1;
}

static void HandleMoveMenuInput(void)
{
    if (JOY_NEW(B_BUTTON))
    {
        PlaySE(SE_SELECT);
        if (sMoveMenu.choosingSlot)
            sMoveMenu.choosingSlot = FALSE;
        else
        {
            sMoveMenu.exiting = TRUE;
            BeginNormalPaletteFade(PALETTES_ALL, 0, 0, 16, RGB_BLACK);
            return;
        }
    }
    else if (JOY_NEW(A_BUTTON) && sMoveMenu.count != 0)
    {
        PlaySE(SE_SELECT);
        if (sMoveMenu.choosingSlot)
        {
            EquipSelectedMove();
            RefreshUnlockedMoves();
        }
        sMoveMenu.choosingSlot = !sMoveMenu.choosingSlot;
        if (sMoveMenu.choosingSlot && sMoveMenu.activeSlot >= GetSelectableSlots())
            sMoveMenu.activeSlot = 0;
    }
    else if (JOY_REPEAT(DPAD_UP | DPAD_DOWN))
    {
        bool8 up = JOY_REPEAT(DPAD_UP) != 0;
        if (sMoveMenu.choosingSlot)
        {
            u8 slots = GetSelectableSlots();
            sMoveMenu.activeSlot = (sMoveMenu.activeSlot + (up ? slots - 1 : 1)) % slots;
        }
        else if (sMoveMenu.count != 0)
        {
            if (up && sMoveMenu.selected > 0)
                sMoveMenu.selected--;
            if (!up && sMoveMenu.selected + 1 < sMoveMenu.count)
                sMoveMenu.selected++;
            if (sMoveMenu.selected < sMoveMenu.first)
                sMoveMenu.first = sMoveMenu.selected;
            if (sMoveMenu.selected >= sMoveMenu.first + VISIBLE_MOVES)
                sMoveMenu.first = sMoveMenu.selected - VISIBLE_MOVES + 1;
        }
        PlaySE(SE_SELECT);
    }
    else
    {
        return;
    }

    DrawMoveMenu();
}

static void MoveMenuMain(void)
{
    if (!gPaletteFade.active)
    {
        if (sMoveMenu.exiting)
        {
            SetVBlankCallback(NULL);
            FreeAllWindowBuffers();
            SetMainCallback2(sMoveMenu.returnCallback);
            return;
        }
        HandleMoveMenuInput();
    }
    UpdatePaletteFade();
}

void OpenRobomonMoveMenu(u8 partySlot, MainCallback returnCallback)
{
    u8 i;

    memset(&sMoveMenu, 0, sizeof(sMoveMenu));
    sMoveMenu.partySlot = partySlot;
    sMoveMenu.returnCallback = returnCallback;
    GetUnlockedMoves();

    SetVBlankCallback(NULL);
    ResetVramOamAndBgCntRegs();
    ResetBgsAndClearDma3BusyFlags(0);
    InitBgsFromTemplates(0, sMoveMenuBg, ARRAY_COUNT(sMoveMenuBg));
    ResetAllBgsCoordinates();
    InitWindows(sMoveMenuWindows);
    LoadMessageBoxAndBorderGfx();
    SetBackdropFromColor(RGB(12, 16, 19));
    for (i = WIN_MOVES; i <= WIN_DESCRIPTION; i++)
        DrawStdWindowFrame(i, FALSE);
    DrawMoveMenu();
    CopyBgTilemapBufferToVram(0);
    ShowBg(0);
    BlendPalettes(PALETTES_ALL, 16, RGB_BLACK);
    BeginNormalPaletteFade(PALETTES_ALL, 0, 16, 0, RGB_BLACK);
    SetVBlankCallback(TransferPlttBuffer);
    SetMainCallback2(MoveMenuMain);
}
