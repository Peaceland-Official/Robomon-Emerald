#include "global.h"
#include "bg.h"
#include "decompress.h"
#include "event_data.h"
#include "gpu_regs.h"
#include "international_string_util.h"
#include "main.h"
#include "malloc.h"
#include "menu.h"
#include "palette.h"
#include "sprite.h"
#include "text.h"
#include "text_window.h"
#include "window.h"
#include "constants/rgb.h"

/*
 * ROBOMON WORLD MAP
 *
 * Every wall-map interaction already calls FieldInitRegionMap through
 * FieldShowRegionMap. The WORLD MAP key item calls the same screen.
 * Artwork: user-approved IMG_0189(1).jpeg, reduced to a GBA 16-colour
 * 240x160 indexed image without moving/redrawing its icons or paths.
 *
 * The original region map engine remains available for Fly/Pokenav.
 */

#define CURSOR_TILE 0x1F0
#define LOCATION_PIN_TILE 0x1F1
#define MAP_TILE_COUNT (30 * 20)

enum {
    WIN_LOCATION,
};

enum {
    NODE_ETTY,
    NODE_MININGVILLE,
    NODE_SKYLANDS,
    NODE_KRITTY,
    NODE_RUSTY_REALM,
    NODE_FOOD_REALM,
    NODE_CHIBI_VERSE,
    NODE_UNDERWORLD,
    NODE_INFERNAL_DESERT,
    NODE_CORRUPTED_REALM,
    NODE_COUNT,
};

enum {
    NAV_UP,
    NAV_DOWN,
    NAV_LEFT,
    NAV_RIGHT,
};

static const u32 sWorldMapGfx[] = INCGFX_U32("graphics/robomon/world_map.png", ".4bpp.lz");
static const u16 sWorldMapPal[] = INCGFX_U16("graphics/robomon/world_map.png", ".gbapal");

static const u32 sCursorTile[] = {
    0x00002000, 0x00021200, 0x00211120, 0x02111112,
    0x00211120, 0x00021200, 0x00002000, 0x00000000
};
static const u16 sCursorPal[16] = {
    RGB_BLACK, RGB(31, 27, 0), RGB_BLACK
};

// A small red map pin above the actual location, distinct from the yellow
// movable selection cursor. This draws on BG1, leaving user map art intact.
static const u32 sLocationPinTile[8] = {
    0x00011000, 0x00122100, 0x01233210, 0x01233210,
    0x00122100, 0x00011000, 0x00011000, 0x00010000
};
static const u16 sLocationPinPal[16] = {
    RGB_BLACK, RGB(22, 0, 0), RGB(31, 0, 0), RGB(31, 28, 28)
};

static const u8 sNameEtty[] = _("ETTY");
static const u8 sNameMiningville[] = _("MININGVILLE");
static const u8 sNameSkylands[] = _("SKYLANDS");
static const u8 sNameKritty[] = _("KRITTY");
static const u8 sNameRustyRealm[] = _("RUSTY REALM");
static const u8 sNameFoodRealm[] = _("FOOD REALM");
static const u8 sNameChibiVerse[] = _("CHIBI VERSE");
static const u8 sNameUnderworld[] = _("UNDERWORLD");
static const u8 sNameInfernalDesert[] = _("ETERNAL DESERT");
static const u8 sNameCorruptedRealm[] = _("CORRUPTED REALM");

static const u8 *const sNodeNames[NODE_COUNT] = {
    sNameEtty, sNameMiningville, sNameSkylands, sNameKritty,
    sNameRustyRealm, sNameFoodRealm, sNameChibiVerse, sNameUnderworld,
    sNameInfernalDesert, sNameCorruptedRealm,
};

/* Selector positions (8x8 tile coordinates) match the approved art. */
static const u8 sCursorPos[NODE_COUNT][2] = {
    { 5,  1},  // Etty, Billy
    {12,  1},  // Miningville, pickaxe
    {21,  1},  // Skylands, winged sun
    {12,  6},  // Kritty, crown
    { 2,  7},  // Rusty Realm, gear
    { 9, 11},  // Food Realm, burger
    {18, 11},  // Chibi Verse, green face
    { 2, 15},  // Underworld, skull
    {24,  7},  // Eternal Desert, cactus
    {22, 15},  // Corrupted Realm, purple face
};

/*
 * D-pad selection follows only the approved connections in
 * data/robomon_world_map.json, not nearby-looking locations.
 * MiningVille -> SkyLands is NOT a direct connection: select Kritty first.
 * This is a selector, not physical travel; reaching SkyLands in gameplay
 * will require the approved technological aerial transport, never a road.
 * Underworld DOWN follows the lower U-shaped path to Corrupted Realm.
 * -1 means no approved connection in that direction.
 */
static const s8 sNavigation[NODE_COUNT][4] = {
    /* up,                 down,                 left,               right */
    {-1,                    -1,                   -1,                 NODE_MININGVILLE}, // Etty
    {-1,                    NODE_KRITTY,          NODE_ETTY,          -1}, // Miningville
    {-1,                    NODE_CHIBI_VERSE,     NODE_KRITTY,        -1}, // Skylands
    { NODE_MININGVILLE,     -1,                   -1,                 NODE_SKYLANDS}, // Kritty
    {-1,                    NODE_UNDERWORLD,      -1,                 -1}, // Rusty Realm
    {-1,                    -1,                   NODE_UNDERWORLD,    NODE_CHIBI_VERSE}, // Food Realm
    { NODE_SKYLANDS,        -1,                   NODE_FOOD_REALM,    -1}, // Chibi Verse
    { NODE_RUSTY_REALM,     NODE_CORRUPTED_REALM, -1,                NODE_FOOD_REALM}, // Underworld
    {-1,                    NODE_CORRUPTED_REALM, -1,                 -1}, // Eternal Desert
    { NODE_INFERNAL_DESERT, -1,                   NODE_UNDERWORLD,    -1}, // Corrupted Realm
};

static const struct BgTemplate sBgTemplates[] = {
    {
        .bg = 0,
        .charBaseIndex = 0,
        .mapBaseIndex = 30,
        .screenSize = 0,
        .paletteMode = 0,
        .priority = 1,
        .baseTile = 0
    },
    {
        .bg = 1,
        .charBaseIndex = 2,
        .mapBaseIndex = 29,
        .screenSize = 0,
        .paletteMode = 0,
        .priority = 0,
        .baseTile = 0
    }
};

static const struct WindowTemplate sWindowTemplates[] = {
    [WIN_LOCATION] = {
        .bg = 1,
        .tilemapLeft = 0,
        .tilemapTop = 18,
        .width = 30,
        .height = 2,
        .paletteNum = 15,
        .baseBlock = 1
    },
    DUMMY_WIN_TEMPLATE
};

static EWRAM_DATA u16 sBg0Map[32 * 32];
static EWRAM_DATA u16 sBg1Map[32 * 32];
static EWRAM_DATA struct {
    MainCallback callback;
    u8 state;
    u8 selected;
    s8 currentNode;
} *sMapHandler = NULL;

static void InitWorldMapScreen(void);
static void VBlankCB_WorldMap(void);
static void CB2_WorldMap(void);
static void UpdateWorldMap(void);
static void PrintSelectedName(void);
static void DrawCursor(bool8 clearOld, u8 oldNode);
static void DrawCurrentLocationPin(void);
static s8 GetCurrentWorldMapNode(void);

// Use the player's actual saved map, not the selector position. The other
// world regions do not yet have approved playable maps: show no pin rather
// than falsely reporting Etty when the player is on an unmapped area.
static s8 GetCurrentWorldMapNode(void)
{
    u16 currentMap = ((u16)(u8)gSaveBlock1Ptr->location.mapGroup << 8)
                   | (u8)gSaveBlock1Ptr->location.mapNum;

    switch (currentMap)
    {
    case MAP_ETTY:
    case MAP_ETTY_PLAYER_HOUSE_1F:
    case MAP_ETTY_PLAYER_HOUSE_2F:
    case MAP_ETTY_ROUSE_1F:
    case MAP_ETTY_ROUSE_2F:
    case MAP_ETTY_EREE_LAB:
    case MAP_ETTY_ROBO_MART:
    case MAP_ETTY_FACTORY:
    // Professor Wem's laboratory is physically in Etty but retains its
    // original Emerald map ID. Keep the red pin on Etty while inside.
    case MAP_LITTLEROOT_TOWN_PROFESSOR_BIRCHS_LAB:
        return NODE_ETTY;
    case MAP_MINING_VILLE_ARRIVAL:
    case MAP_MINING_VILLE_CASTLE_BASEMENT:
    case MAP_MINING_VILLE_DUNGEON:
    case MAP_MINING_VILLE_CASTLE_HALL:
    case MAP_MINING_VILLE_CASTLE_GUEST_ROOM1:
    case MAP_MINING_VILLE_CASTLE_GUEST_ROOM2:
    case MAP_MINING_VILLE_CASTLE_GUEST_ROOM3:
    case MAP_MINING_VILLE_CASTLE_GUEST_ROOM4:
    case MAP_MINING_VILLE_CASTLE_THRONE_ROOM:
    case MAP_MINING_VILLE_CASTLE_KINGS_BEDROOM:
    case MAP_MINING_VILLE_CASTLE_CAFETERIA:
        return NODE_MININGVILLE;
    case MAP_KRITTY_DOCKS:
    case MAP_KRITTY_HALL:
    case MAP_KRITTY_DUNGEON:
    case MAP_KRITTY_JULIET_ROOM:
    case MAP_KRITTY_TRAINING_STATION:
        return NODE_KRITTY;
    case MAP_SKYLANDS_DESTROYED:
    case MAP_SKYLANDS_RESTORED:
    case MAP_SKYLANDS_PALACE:
    case MAP_SKYLANDS_RESIDENCE:
    case MAP_SKYLANDS_PLAZA:
        return NODE_SKYLANDS;
    case MAP_CHIBI_VERSE:
    case MAP_CHIBI_HOME:
    case MAP_CHIBI_SOCK_HOME:
    case MAP_CHIBI_PALACE:
    case MAP_CHIBI_BUILD_EAST:
    case MAP_CHIBI_SOCK_EAST:
    case MAP_CHIBI_BUILD_SOUTH:
    case MAP_CHIBI_SOCK_SOUTH:
        return NODE_CHIBI_VERSE;
    case MAP_FOOD_REALM:
    case MAP_FOOD_INVESTIGATION:
    case MAP_FOOD_MANSION:
    case MAP_FOOD_MARKET:
    case MAP_FOOD_COURT:
        return NODE_FOOD_REALM;
    default:
        return -1;
    }
}

static void DrawCurrentLocationPin(void)
{
    s8 node = sMapHandler->currentNode;

    if (node >= 0 && node < NODE_COUNT && sCursorPos[node][1] > 0)
    {
        // The pin points down at the actual location. Its tile is separate
        // from the cursor tile, so D-pad movement cannot erase the marker.
        FillBgTilemapBufferRect(1, LOCATION_PIN_TILE,
                                sCursorPos[node][0], sCursorPos[node][1] - 1,
                                1, 1, 13);
        CopyBgTilemapBufferToVram(1);
    }
}

void FieldInitRegionMap(MainCallback callback)
{
    // Allocation can fail when the Bag is already using most of EWRAM.
    // Do not disable the field's VBlank callback until we know the map
    // can open: returning with VBlank disabled leaves the field unrendered.
    sMapHandler = AllocZeroed(sizeof(*sMapHandler));
    if (sMapHandler == NULL)
    {
        SetMainCallback2(callback);
        return;
    }
    SetVBlankCallback(NULL);
    sMapHandler->callback = callback;
    sMapHandler->currentNode = GetCurrentWorldMapNode();
    sMapHandler->selected = sMapHandler->currentNode >= 0
                          ? sMapHandler->currentNode : NODE_ETTY;
    SetMainCallback2(InitWorldMapScreen);
}

static void InitWorldMapScreen(void)
{
    u16 x, y;

    SetGpuReg(REG_OFFSET_DISPCNT, 0);
    ResetSpriteData();
    FreeAllSpritePalettes();
    ResetBgsAndClearDma3BusyFlags(0);
    InitBgsFromTemplates(0, sBgTemplates, ARRAY_COUNT(sBgTemplates));
    SetBgTilemapBuffer(0, sBg0Map);
    // BG1 holds both the selection cursor and the location-name window.
    // Without its own tilemap buffer, cursor/window writes are discarded.
    SetBgTilemapBuffer(1, sBg1Map);
    CpuFill16(0, sBg1Map, sizeof(sBg1Map));
    // BG1 sits above the artwork. Tile 0 must be transparent; otherwise
    // stale VRAM from the intro shows up as vertical stripes over the map.
    // Clear BG1 character memory before writing the cursor/window glyphs.
    CpuFill32(0, (void *)BG_CHAR_ADDR(2), 0x4000);
    InitWindows(sWindowTemplates);
    DeactivateAllTextPrinters();

    LZ77UnCompVram(sWorldMapGfx, (void *)BG_CHAR_ADDR(0));
    LoadPalette(sWorldMapPal, BG_PLTT_ID(0), PLTT_SIZE_4BPP);
    LoadPalette(gStandardMenuPalette, BG_PLTT_ID(15), PLTT_SIZE_4BPP);
    LoadPalette(sCursorPal, BG_PLTT_ID(14), PLTT_SIZE_4BPP);
    LoadPalette(sLocationPinPal, BG_PLTT_ID(13), PLTT_SIZE_4BPP);
    CpuCopy32(sCursorTile, (void *)((u8 *)BG_CHAR_ADDR(2) + CURSOR_TILE * 32), sizeof(sCursorTile));
    CpuCopy32(sLocationPinTile, (void *)((u8 *)BG_CHAR_ADDR(2) + LOCATION_PIN_TILE * 32), sizeof(sLocationPinTile));

    CpuFill16(0, sBg0Map, sizeof(sBg0Map));
    for (y = 0; y < 20; y++)
        for (x = 0; x < 30; x++)
            sBg0Map[y * 32 + x] = y * 30 + x;
    CopyBgTilemapBufferToVram(0);

    PutWindowTilemap(WIN_LOCATION);
    PrintSelectedName();
    DrawCursor(FALSE, NODE_ETTY);
    DrawCurrentLocationPin();
    // ShowBg updates DISPCNT to make both artwork and cursor visible.
    // Never clear DISPCNT after ShowBg: that hides the entire WORLD MAP.
    ShowBg(0);
    ShowBg(1);
    BeginNormalPaletteFade(PALETTES_ALL, 0, 16, 0, RGB_BLACK);
    SetVBlankCallback(VBlankCB_WorldMap);
    SetMainCallback2(CB2_WorldMap);
}

static void VBlankCB_WorldMap(void)
{
    LoadOam();
    ProcessSpriteCopyRequests();
    TransferPlttBuffer();
}

static void CB2_WorldMap(void)
{
    UpdateWorldMap();
    AnimateSprites();
    BuildOamBuffer();
    UpdatePaletteFade();
    DoScheduledBgTilemapCopiesToVram();
}

static void PrintSelectedName(void)
{
    const u8 *name = sNodeNames[sMapHandler->selected];
    u8 x = GetStringCenterAlignXOffset(FONT_NORMAL, name, 240);

    FillWindowPixelBuffer(WIN_LOCATION, PIXEL_FILL(1));
    AddTextPrinterParameterized(WIN_LOCATION, FONT_NORMAL, name, x, 0, 0, NULL);
    CopyWindowToVram(WIN_LOCATION, COPYWIN_FULL);
}

static void DrawCursor(bool8 clearOld, u8 oldNode)
{
    u8 node = sMapHandler->selected;

    if (clearOld)
        FillBgTilemapBufferRect(1, 0, sCursorPos[oldNode][0], sCursorPos[oldNode][1], 1, 1, 0);
    FillBgTilemapBufferRect(1, CURSOR_TILE, sCursorPos[node][0], sCursorPos[node][1], 1, 1, 14);
    CopyBgTilemapBufferToVram(1);
}

static void UpdateWorldMap(void)
{
    u8 oldNode;
    s8 next = -1;

    switch (sMapHandler->state)
    {
    case 0:
        if (!gPaletteFade.active)
            sMapHandler->state = 1;
        break;
    case 1:
        if (gMain.newKeys & B_BUTTON)
        {
            BeginNormalPaletteFade(PALETTES_ALL, 0, 0, 16, RGB_BLACK);
            sMapHandler->state = 2;
            break;
        }

        if (gMain.newAndRepeatedKeys & DPAD_UP)
            next = sNavigation[sMapHandler->selected][NAV_UP];
        else if (gMain.newAndRepeatedKeys & DPAD_DOWN)
            next = sNavigation[sMapHandler->selected][NAV_DOWN];
        else if (gMain.newAndRepeatedKeys & DPAD_LEFT)
            next = sNavigation[sMapHandler->selected][NAV_LEFT];
        else if (gMain.newAndRepeatedKeys & DPAD_RIGHT)
            next = sNavigation[sMapHandler->selected][NAV_RIGHT];

        if (next >= 0 && next < NODE_COUNT)
        {
            oldNode = sMapHandler->selected;
            sMapHandler->selected = next;
            DrawCursor(TRUE, oldNode);
            PrintSelectedName();
        }
        break;
    case 2:
        if (!gPaletteFade.active)
        {
            MainCallback callback = sMapHandler->callback;
            SetVBlankCallback(NULL);
            FreeAllWindowBuffers();
            UnsetBgTilemapBuffer(0);
            UnsetBgTilemapBuffer(1);
            TRY_FREE_AND_SET_NULL(sMapHandler);
            SetMainCallback2(callback);
        }
        break;
    }
}
