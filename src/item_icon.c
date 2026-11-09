#include "global.h"
#include "decompress.h"
#include "graphics.h"
#include "item_icon.h"
#include "malloc.h"
#include "sprite.h"
#include "constants/items.h"

// EWRAM vars
EWRAM_DATA u8 *gItemIconDecompressionBuffer = NULL;
EWRAM_DATA u8 *gItemIcon4x4Buffer = NULL;

// Sprite::template remains live until the sprite is destroyed. The original
// code freed its heap template immediately after CreateSprite, leaving a
// dangling pointer used by FreeSpriteTiles/FreeSpritePalette. Keep templates
// in a reusable EWRAM pool and never overwrite one referenced by a live sprite.
static EWRAM_DATA struct SpriteTemplate sItemIconTemplates[MAX_SPRITES];

static struct SpriteTemplate *GetFreeItemIconTemplate(void)
{
    u8 i, j;

    for (i = 0; i < MAX_SPRITES; i++)
    {
        for (j = 0; j < MAX_SPRITES; j++)
        {
            if (gSprites[j].inUse && gSprites[j].template == &sItemIconTemplates[i])
                break;
        }
        if (j == MAX_SPRITES)
            return &sItemIconTemplates[i];
    }
    return NULL;
}


// const rom data
#include "data/item_icon_table.h"

static const struct OamData sOamData_ItemIcon =
{
    .y = 0,
    .affineMode = ST_OAM_AFFINE_OFF,
    .objMode = ST_OAM_OBJ_NORMAL,
    .mosaic = FALSE,
    .bpp = ST_OAM_4BPP,
    .shape = SPRITE_SHAPE(32x32),
    .x = 0,
    .matrixNum = 0,
    .size = SPRITE_SIZE(32x32),
    .tileNum = 0,
    .priority = 1,
    .paletteNum = 2,
    .affineParam = 0
};

static const union AnimCmd sSpriteAnim_ItemIcon[] =
{
    ANIMCMD_FRAME(0, 0),
    ANIMCMD_END
};

static const union AnimCmd *const sSpriteAnimTable_ItemIcon[] =
{
    sSpriteAnim_ItemIcon
};

const struct SpriteTemplate gItemIconSpriteTemplate =
{
    .tileTag = 0,
    .paletteTag = 0,
    .oam = &sOamData_ItemIcon,
    .anims = sSpriteAnimTable_ItemIcon,
    .images = NULL,
    .affineAnims = gDummySpriteAffineAnimTable,
    .callback = SpriteCallbackDummy,
};

// code
bool8 AllocItemIconTemporaryBuffers(void)
{
    // ROBOMON includes 32x32 Bag icons (0x200 bytes), alongside 24x24
    // Emerald icons (0x120 bytes). The old 0x120 allocation was overwritten
    // by LZDecompressWram when the shop opened on a 32x32 icon.
    gItemIconDecompressionBuffer = Alloc(0x200);
    if (gItemIconDecompressionBuffer == NULL)
        return FALSE;

    gItemIcon4x4Buffer = AllocZeroed(0x200);
    if (gItemIcon4x4Buffer == NULL)
    {
        Free(gItemIconDecompressionBuffer);
        gItemIconDecompressionBuffer = NULL;
        return FALSE;
    }

    return TRUE;
}

void FreeItemIconTemporaryBuffers(void)
{
    // Both the Bag and RoboMart allocate these scratch buffers repeatedly.
    // Never leave dangling EWRAM pointers after releasing a preview icon.
    Free(gItemIconDecompressionBuffer);
    Free(gItemIcon4x4Buffer);
    gItemIconDecompressionBuffer = NULL;
    gItemIcon4x4Buffer = NULL;
}

void CopyItemIconPicTo4x4Buffer(const void *src, void *dest)
{
    u8 i;

    for (i = 0; i < 3; i++)
        CpuCopy16(src + i * 96, dest + i * 128, 0x60);
}

// The LZ77 header stores the uncompressed byte count in bytes 1..3.
// Vanilla 24x24 icons need their 3 tile rows padded to a 4x4 sprite.
// Approved ROBOMON 32x32 icons already occupy the complete 4x4 sprite.
static bool8 CopyItemIconToSpriteBuffer(const void *compressedPic)
{
    const u8 *header = compressedPic;
    u32 size = header[1] | (header[2] << 8) | (header[3] << 16);

    if (header[0] != 0x10 || (size != 0x120 && size != 0x200))
        return FALSE;

    LZDecompressWram(compressedPic, gItemIconDecompressionBuffer);
    if (size == 0x200)
        CpuCopy16(gItemIconDecompressionBuffer, gItemIcon4x4Buffer, 0x200);
    else
        CopyItemIconPicTo4x4Buffer(gItemIconDecompressionBuffer, gItemIcon4x4Buffer);
    return TRUE;
}

u8 AddItemIconSprite(u16 tilesTag, u16 paletteTag, u16 itemId)
{
    if (!AllocItemIconTemporaryBuffers())
    {
        return MAX_SPRITES;
    }
    else
    {
        u8 spriteId;
        struct SpriteSheet spriteSheet;
        struct CompressedSpritePalette spritePalette;
        // The engine retains sprite->template after CreateSprite returns.
        struct SpriteTemplate *spriteTemplate;

        if (!CopyItemIconToSpriteBuffer(GetItemIconPicOrPalette(itemId, 0)))
        {
            FreeItemIconTemporaryBuffers();
            return MAX_SPRITES;
        }
        spriteSheet.data = gItemIcon4x4Buffer;
        spriteSheet.size = 0x200;
        spriteSheet.tag = tilesTag;
        LoadSpriteSheet(&spriteSheet);
        // If OBJ VRAM is full, LoadSpriteSheet silently returns 0 and
        // registers no tile tag. Do not create a sprite with missing tiles.
        if (GetSpriteTileStartByTag(tilesTag) == 0xFFFF)
        {
            FreeItemIconTemporaryBuffers();
            return MAX_SPRITES;
        }

        spritePalette.data = GetItemIconPicOrPalette(itemId, 1);
        spritePalette.tag = paletteTag;
        LoadCompressedSpritePalette(&spritePalette);
        // A failed palette allocation is equally unsafe: the sprite would
        // otherwise use an unrelated palette or an invalid palette index.
        if (IndexOfSpritePaletteTag(paletteTag) == 0xFF)
        {
            FreeSpriteTilesByTag(tilesTag);
            FreeItemIconTemporaryBuffers();
            return MAX_SPRITES;
        }

        spriteTemplate = GetFreeItemIconTemplate();
        if (spriteTemplate == NULL)
        {
            FreeSpriteTilesByTag(tilesTag);
            FreeSpritePaletteByTag(paletteTag);
            FreeItemIconTemporaryBuffers();
            return MAX_SPRITES;
        }
        CpuCopy16(&gItemIconSpriteTemplate, spriteTemplate, sizeof(*spriteTemplate));
        spriteTemplate->tileTag = tilesTag;
        spriteTemplate->paletteTag = paletteTag;
        spriteId = CreateSprite(spriteTemplate, 0, 0, 0);
        if (spriteId == MAX_SPRITES)
        {
            FreeSpriteTilesByTag(tilesTag);
            FreeSpritePaletteByTag(paletteTag);
        }

        FreeItemIconTemporaryBuffers();

        return spriteId;
    }
}

u8 AddCustomItemIconSprite(const struct SpriteTemplate *customSpriteTemplate, u16 tilesTag, u16 paletteTag, u16 itemId)
{
    if (!AllocItemIconTemporaryBuffers())
    {
        return MAX_SPRITES;
    }
    else
    {
        u8 spriteId;
        struct SpriteSheet spriteSheet;
        struct CompressedSpritePalette spritePalette;
        // The engine retains sprite->template after CreateSprite returns.
        struct SpriteTemplate *spriteTemplate;

        if (!CopyItemIconToSpriteBuffer(GetItemIconPicOrPalette(itemId, 0)))
        {
            FreeItemIconTemporaryBuffers();
            return MAX_SPRITES;
        }
        spriteSheet.data = gItemIcon4x4Buffer;
        spriteSheet.size = 0x200;
        spriteSheet.tag = tilesTag;
        LoadSpriteSheet(&spriteSheet);
        // If OBJ VRAM is full, LoadSpriteSheet silently returns 0 and
        // registers no tile tag. Do not create a sprite with missing tiles.
        if (GetSpriteTileStartByTag(tilesTag) == 0xFFFF)
        {
            FreeItemIconTemporaryBuffers();
            return MAX_SPRITES;
        }

        spritePalette.data = GetItemIconPicOrPalette(itemId, 1);
        spritePalette.tag = paletteTag;
        LoadCompressedSpritePalette(&spritePalette);
        // A failed palette allocation is equally unsafe: the sprite would
        // otherwise use an unrelated palette or an invalid palette index.
        if (IndexOfSpritePaletteTag(paletteTag) == 0xFF)
        {
            FreeSpriteTilesByTag(tilesTag);
            FreeItemIconTemporaryBuffers();
            return MAX_SPRITES;
        }

        spriteTemplate = GetFreeItemIconTemplate();
        if (spriteTemplate == NULL)
        {
            FreeSpriteTilesByTag(tilesTag);
            FreeSpritePaletteByTag(paletteTag);
            FreeItemIconTemporaryBuffers();
            return MAX_SPRITES;
        }
        CpuCopy16(customSpriteTemplate, spriteTemplate, sizeof(*spriteTemplate));
        spriteTemplate->tileTag = tilesTag;
        spriteTemplate->paletteTag = paletteTag;
        spriteId = CreateSprite(spriteTemplate, 0, 0, 0);
        if (spriteId == MAX_SPRITES)
        {
            FreeSpriteTilesByTag(tilesTag);
            FreeSpritePaletteByTag(paletteTag);
        }

        FreeItemIconTemporaryBuffers();

        return spriteId;
    }
}

const void *GetItemIconPicOrPalette(u16 itemId, u8 which)
{
    if (itemId == ITEM_LIST_END)
        itemId = ITEMS_COUNT; // Use last icon, the "return to field" arrow
    else if (itemId >= ITEMS_COUNT)
        itemId = 0;

    return gItemIconTable[itemId][which];
}

// Keep the approved 32x32 ROBOMON item drawings inside the smaller Bag and
// RoboMart preview panels without shifting vanilla 24x24 icons. Read the
// uncompressed size from the existing LZ77 header; no sprite data is changed.
bool8 IsItemIcon32x32(u16 itemId)
{
    const u8 *pic = GetItemIconPicOrPalette(itemId, 0);
    return pic[0] == 0x10 && pic[1] == 0x00 && pic[2] == 0x02 && pic[3] == 0x00;
}
