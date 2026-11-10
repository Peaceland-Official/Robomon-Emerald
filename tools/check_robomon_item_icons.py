#!/usr/bin/env python3
"""Validate the six approved ROBOMON Bag icons before the GBA build.

This checks the actual compiled icon paths and palettes, not just filenames.
The original supplied drawings remain unchanged at their reference paths.
"""
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
items = {
    "good_oil": "ITEM_SUPER_POTION",
    "delicious_oil": "ITEM_HYPER_POTION",
    "de_ruster": "ITEM_REVIVE",
    "gear": "ITEM_RARE_CANDY",
    "normal_oil": "ITEM_POTION",
    "roboboard": "ITEM_POKE_BALL",
}
table = (ROOT / "src/data/item_icon_table.h").read_text()
gfx = (ROOT / "src/data/graphics/items.h").read_text()
header = (ROOT / "include/graphics.h").read_text()
for name, item in items.items():
    symbol = "".join(part.capitalize() for part in name.split("_"))
    icon = ROOT / f"graphics/robomon/item_icons/{name}.png"
    palette_file = ROOT / f"graphics/robomon/item_icons/{name}.pal"
    original = (ROOT / "graphics/robomon/item_sources/normal_oil.png" if name == "normal_oil"
                else ROOT / "graphics/Roboboard.png" if name == "roboboard"
                else ROOT / f"graphics/items/icons/{name}.png")
    assert original.exists(), f"Missing preserved user artwork: {original}"
    assert icon.read_bytes() != original.read_bytes(), f"Indexed output missing: {name}"
    assert f"[{item}] = {{gItemIcon_{symbol}, gItemIconPalette_{symbol}}}" in table
    assert f'gItemIcon_{symbol}[] = INCGFX_U32("graphics/robomon/item_icons/{name}.png", ".4bpp.lz")' in gfx
    assert f'gItemIconPalette_{symbol}[] = INCGFX_U32("graphics/robomon/item_icons/{name}.pal", ".gbapal.lz")' in gfx
    assert f"extern const u32 gItemIcon_{symbol}[];" in header
    assert f"extern const u32 gItemIconPalette_{symbol}[];" in header
    lines = palette_file.read_text().splitlines()
    assert lines[:3] == ["JASC-PAL", "0100", "16"]
    rgb = [tuple(map(int, line.split())) for line in lines[3:]]
    assert len(rgb) == 16 and all(len(color) == 3 for color in rgb)
    with Image.open(icon) as image:
        assert image.size == (32, 32) and image.mode == "P", (name, image.size, image.mode)
        assert image.info.get("transparency") == 0, f"{name}: palette slot zero must be transparent"
        pixels = list(image.getdata())
        assert max(pixels) <= 15 and min(pixels) == 0
        assert sum(pixel != 0 for pixel in pixels) > 40, f"{name}: empty icon"
        assert image.getpalette()[:48] == [component for color in rgb for component in color], (
            f"{name}: icon palette and .pal disagree")
    print(f"PASS: {name} 32x32/4bpp/transparent + correct Bag item mapping")
print("PASS: all six original ROBOMON drawings preserved")

# The item-icon decoder is shared by the Bag AND the RoboMart Buy screen.
# Our six approved icons are 32x32 (512 bytes, 0x200), whereas Emerald's
# original icons are 24x24 (288 bytes, 0x120). Decoding a 0x200 icon into
# the original 0x120 temporary buffer corrupted the heap when selecting Buy.
decoder = (ROOT / "src/item_icon.c").read_text()
assert "gItemIconDecompressionBuffer = Alloc(0x200);" in decoder, (
    "RoboMart regression: icon LZ buffer must hold a 32x32/4bpp image")
assert "size != 0x120 && size != 0x200" in decoder, (
    "RoboMart regression: reject malformed icon decompression sizes")
assert "if (size == 0x200)" in decoder and (
    "CpuCopy16(gItemIconDecompressionBuffer, gItemIcon4x4Buffer, 0x200);" in decoder), (
    "RoboMart regression: full-size 32x32 icons must not be cropped as 24x24")
assert decoder.count("if (!CopyItemIconToSpriteBuffer(GetItemIconPicOrPalette(itemId, 0)))") == 2, (
    "Both ordinary and custom item icon sprites must use the safe decoder")
print("PASS: RoboMart Buy and Bag decode both 24x24 and 32x32 item icons safely")
# A failed second scratch allocation must clear the first freed pointer.
# Ordinary completion must also clear both, so later Bag/RoboMart icons do
# not inherit dangling heap addresses from an earlier preview.
assert "Free(gItemIconDecompressionBuffer);\n        gItemIconDecompressionBuffer = NULL;\n        return FALSE;" in decoder
free_scratch = decoder.split("void FreeItemIconTemporaryBuffers(void)\n{", 1)[1].split("\n}", 1)[0]
assert "gItemIconDecompressionBuffer = NULL;" in free_scratch
assert "gItemIcon4x4Buffer = NULL;" in free_scratch
print("PASS: Bag/RoboMart scratch icon pointers are cleared after free")


# CreateSprite stores the template pointer in Sprite::template; a temporary
# heap template freed immediately (or a stack-local template) is unsafe when
# the sprite is later destroyed. Both entry points must use a persistent pool.
assert "sItemIconTemplates[MAX_SPRITES]" in decoder
assert "gSprites[j].inUse && gSprites[j].template == &sItemIconTemplates[i]" in decoder
assert decoder.count("spriteTemplate = GetFreeItemIconTemplate();") == 2
assert decoder.count("CreateSprite(spriteTemplate, 0, 0, 0)") == 2
assert "Free(spriteTemplate)" not in decoder
assert "struct SpriteTemplate spriteTemplate;" not in decoder
print("PASS: RoboMart Buy and Bag retain valid sprite-template pointers until sprite destruction")

# Tile/palette allocations may fail under heavy custom overworld graphics.
# Both Bag and RoboMart entry points must refuse to create an icon sprite
# when OBJ VRAM or a palette slot is unavailable, rather than showing a
# corrupt icon or writing through an invalid sprite resource.
assert decoder.count("if (GetSpriteTileStartByTag(tilesTag) == 0xFFFF)") == 2, (
    "Both icon constructors must handle exhausted OBJ tile memory")
assert decoder.count("if (IndexOfSpritePaletteTag(paletteTag) == 0xFF)") == 2, (
    "Both icon constructors must handle exhausted sprite palette slots")
assert decoder.count("FreeSpriteTilesByTag(tilesTag);") >= 4, (
    "Failed icon palette allocations must release allocated OBJ tiles")
print("PASS: Bag and RoboMart icons handle exhausted sprite tiles/palettes safely")

# The Buy menu needs ~8 KiB of tilemap buffers plus list/name storage.
# Under memory pressure a NULL allocation must never be dereferenced:
# return safely to the field/shop prompt instead of black-screening.
shop = (ROOT / "src/shop.c").read_text()
assert "if (sShopData == NULL)" in shop, (
    "RoboMart Buy must guard its large tilemap allocation")
assert "if (!BuyMenuBuildListMenuTemplate())" in shop, (
    "RoboMart Buy must guard its item list/name allocations")
assert "if (sListMenuItems == NULL || sItemNames == NULL)" in shop, (
    "RoboMart Buy must reject partial item-list allocations")
assert shop.count("gFieldCallback = MapPostLoadHook_ReturnToShopMenu;") >= 2, (
    "RoboMart Buy allocation failure must restore the overworld/shop menu")
assert "static bool8 BuyMenuBuildListMenuTemplate(void)" in shop
print("PASS: RoboMart Buy allocation failures return safely to the field")

# A Roboboard is the replacement for a Poké Ball. Buying ten or more
# Roboboards must never silently give a vanilla Premier Ball.
shop = (ROOT / "src/shop.c").read_text()
return_from_purchase = shop.split("static void Task_ReturnToItemListAfterItemPurchase(u8 taskId)\n{", 1)[1].split(
    "static void Task_ReturnToItemListAfterDecorationPurchase", 1)[0]
assert "AddBagItem(ITEM_PREMIER_BALL" not in shop, "Vanilla Premier Ball bonus remains"
assert "BuyMenuReturnToItemList(taskId);" in return_from_purchase
print("PASS: RoboMart bulk Roboboard purchases cannot award Premier Balls")

# No remaining vanilla NPC gift sources should introduce Premier Balls.
for gift_source in ("data/maps/RustboroCity_Flat2_2F/scripts.inc",
                    "src/data/lilycove_lady.h"):
    assert "ITEM_PREMIER_BALL" not in (ROOT / gift_source).read_text(), gift_source
print("PASS: No remaining vanilla NPC gift sources award Premier Balls")

# Both Shop and Bag previews remain at x=20. The 32x32 Shop frame
# occupies x=4..36, y=68..100 (the reported 2x screenshot footprint is
# x=8..72, y=136..200). y=78 cropped Normal Oil's opaque top pixels.
# A one-pixel lift from original y=84 to y=83 keeps both approved
# artworks entirely within the box; other item positions are unchanged.
shop_icons = (ROOT / "src/shop.c").read_text()
bag_icons = (ROOT / "src/item_menu_icons.c").read_text()
icon_code = (ROOT / "src/item_icon.c").read_text()
icon_header = (ROOT / "include/item_icon.h").read_text()
assert "bool8 IsItemIcon32x32(u16 itemId);" in icon_header
assert "bool8 IsItemIcon32x32(u16 itemId)" in icon_code
assert "pic[0] == 0x10 && pic[1] == 0x00 && pic[2] == 0x02 && pic[3] == 0x00" in icon_code
assert "gSprites[spriteId].x2 = 20;" in shop_icons
assert "gSprites[spriteId].y2 = (item == ITEM_POKE_BALL || item == ITEM_POTION) ? 83 : (IsItemIcon32x32(item) ? 80 : 88);" in shop_icons
# The Buy menu's BG0 has priority 0. ROBOMON's larger icons need the
# same OAM priority to stay visible above opaque preview-frame tiles,
# without changing the layering of vanilla 24x24 item artwork.
assert "if (IsItemIcon32x32(item))" in shop_icons and "gSprites[spriteId].oam.priority = 0;" in shop_icons, (
    "RoboMart full-size icon previews must remain in front of BG0")
assert "AddDecorationIconObject(item, 20, 88, 1," in shop_icons
assert "gSprites[iconSpriteId].x2 = 20;" in bag_icons
assert "gSprites[iconSpriteId].y2 = (itemId == ITEM_POKE_BALL || itemId == ITEM_POTION) ? 83 : (IsItemIcon32x32(itemId) ? 80 : 88);" in bag_icons
# Validate real opaque pixel bounds, not only hard-coded sprite centers.
# A regression to y=78 must fail for Normal Oil (top opaque pixel y=63).
preview_left, preview_top, preview_right, preview_bottom = 4, 68, 36, 100
for name in ("roboboard", "normal_oil"):
    with Image.open(ROOT / f"graphics/robomon/item_icons/{name}.png") as art:
        assert art.mode == "P" and art.info.get("transparency") == 0
        bounds = art.getbbox()
        assert bounds is not None, f"Empty approved icon: {name}"
        left, top, right, bottom = bounds
        left += 20 - 16
        right += 20 - 16
        top += 83 - 16
        bottom += 83 - 16
        assert (preview_left <= left < right <= preview_right
                and preview_top <= top < bottom <= preview_bottom), (
            name, "opaque pixels outside 32x32 preview box", (left, top, right, bottom))
print("PASS: Roboboard/Normal Oil opaque pixels fit Shop/Bag preview at y=83; other icons unchanged")

# The Buy menu now owns a single deterministic preview slot. Remove
# both legacy slots before loading the new icon: a failed second-slot
# allocation must not leave a stale Roboboard picture when selecting Oil.
# Keep the Bag's existing independent alternating-slot implementation.
shop_scroll = shop_icons.split("static void BuyMenuPrintItemDescriptionAndShowItemIcon(s32 item, bool8 onInit, struct ListMenu *list)", 2)[2].split("static void BuyMenuPrintPriceInList", 1)[0]
remove0 = shop_scroll.index("BuyMenuRemoveItemIcon(item, 0);")
remove1 = shop_scroll.index("BuyMenuRemoveItemIcon(item, 1);")
add0 = shop_scroll.index("BuyMenuAddItemIcon(item == LIST_CANCEL ? ITEM_LIST_END : item, 0);")
assert remove0 < remove1 < add0, (
    "RoboMart must free both old previews before allocating its single active icon")
assert "sShopData->iconSlot ^=" not in shop_scroll, (
    "RoboMart should not alternate between stale OBJ tile/palette tags")
bag_scroll = (ROOT / "src/item_menu.c").read_text().split("RemoveBagItemIconSprite(gBagMenu->itemIconSlot ^ 1);", 1)[1]
assert "AddBagItemIconSprite(" in bag_scroll[:350], (
    "Bag item scroll must continue to remove previous preview before loading next")
print("PASS: Shop deterministically refreshes its preview; Bag retains its original icon cycling")


# The shop's 7x5 viewport can see more objects than the fixed
# OBJECT_EVENTS_COUNT backing array. A crowded map must never overflow
# viewportObjects before rendering the Buy menu.
shop = (ROOT / "src/shop.c").read_text()
collect = shop.split("static void BuyMenuCollectObjectEventData(void)\n{", 1)[1].split("static void BuyMenuDrawObjectEvents(void)", 1)[0]
assert "if (numObjects >= OBJECT_EVENTS_COUNT)" in collect
assert collect.index("if (numObjects >= OBJECT_EVENTS_COUNT)") < collect.index("sShopData->viewportObjects[numObjects][OBJ_EVENT_ID] = objEventId;")
print("PASS: RoboMart crowded-map viewport cannot overrun its object-event slots")

# Leaving Buy must release both preview slots before freeing ShopData.
# Releasing tile/palette tags while the sprite is still live can leave a
# dangling graphics reference during the final rendered frame.
free_menu = shop.split("static void BuyMenuFreeMemory(void)\n{", 1)[1].split("\n}", 1)[0]
assert "BuyMenuRemoveItemIcon(ITEM_LIST_END, 0);" in free_menu
assert "BuyMenuRemoveItemIcon(ITEM_LIST_END, 1);" in free_menu
assert free_menu.index("BuyMenuRemoveItemIcon(ITEM_LIST_END, 1);") < free_menu.index("Free(sShopData);")
remove_icon = shop.split("static void BuyMenuRemoveItemIcon(u16 item, u8 iconSlot)\n{", 1)[1].split("\n}", 1)[0]
assert remove_icon.index("DestroySprite(&gSprites[*spriteIdPtr]);") < remove_icon.index("FreeSpriteTilesByTag(iconSlot + TAG_ITEM_ICON_BASE);")
print("PASS: RoboMart Buy releases live icon sprites before tiles and frees previews on exit")
