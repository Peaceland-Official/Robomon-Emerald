#!/usr/bin/env python3
"""Check that the approved starter faces appear in the battle FRONT slots.

The recovered source files use reversed filenames: *_back.png depicts the
face, and *_front.png depicts the rear. Compare generated sprites against
both source views so a future installer change cannot silently reverse them.
This is an image-data check, not a substitute for an emulator screenshot.
"""
from pathlib import Path
from PIL import Image
from install_robomon_starter_fronts import STARTERS, remove_edge_background

ROOT = Path(__file__).resolve().parents[1]

def difference(generated, original):
    """Mean pixel distance, including transparency silhouette mismatches."""
    a = generated.convert("RGBA")
    b = original.convert("RGBA")
    assert a.size == b.size == (64, 64)
    total = 0
    for p, q in zip(a.getdata(), b.getdata()):
        visible_a = p[3] >= 128
        visible_b = q[3] >= 128
        if visible_a != visible_b:
            total += 255 * 3
        elif visible_a:
            total += sum(abs(p[i] - q[i]) for i in range(3))
    return total / (64 * 64 * 3)

for starter in STARTERS:
    name, species = starter[:2]
    # These filenames are backwards in the recovered source material.
    face = remove_edge_background(ROOT / "graphics" / (name + "_back.png"))
    rear = remove_edge_background(ROOT / "graphics" / (name + "_front.png"))
    directory = ROOT / "graphics" / "pokemon" / species
    for slot, expected, other in (
        ("front.png", face, rear),
        ("back.png", rear, face),
    ):
        path = directory / slot
        with Image.open(path) as installed:
            if installed.size != (64, 64) or installed.mode != "P":
                raise AssertionError(f"{path}: not an indexed 64x64 battle sprite")
            intended = difference(installed, expected)
            reversed_view = difference(installed, other)
            if not intended < reversed_view:
                raise AssertionError(
                    f"{name} {slot} appears reversed: approved-view difference "
                    f"{intended:.1f}, wrong-view difference {reversed_view:.1f}")
            if slot == "back.png":
                # Rear paint is matched to the front. Compare the original outline
                # independently of pigment to catch silhouette changes.
                expected_mask = expected.convert("RGBA").getchannel("A")
                rear_mask = installed.convert("RGBA").getchannel("A")
                differing = sum((a >= 128) != (b >= 128)
                                for a, b in zip(expected_mask.getdata(), rear_mask.getdata()))
                if differing > 80:
                    raise AssertionError(f"{name}: rear silhouette differs by {differing} pixels")
            elif name in ("Baby_Bob", "Sapling") and intended > 5.0:
                raise AssertionError(
                    f"{name} {slot}: approved face changed ({intended:.1f} mean RGB error)")
            # The user's Delta screenshots showed white pixels where the
            # black outer outline should be. White eyes and interior
            # highlights are allowed; white perimeter pixels are not.
            palette = installed.getpalette()
            pixels = list(installed.getdata())
            # 4bpp GBA graphics have ONLY palette slots 0..15. Previously
            # Bob and Sapling contained index 16 for black outlines, which
            # looked fine in PNG previews but vanished in the actual ROM.
            if max(pixels) >= 16:
                raise AssertionError(f"{name} {slot}: invalid 4bpp palette index {max(pixels)}")
            # Check every actual silhouette edge, including diagonal gaps.
            # Earlier successful builds still had 182/186 Bob back edge
            # pixels and 195/214 Sapling back edge pixels NOT black.
            # ROM payload presence alone cannot detect this visible defect.
            if name in ("Baby_Bob", "Sapling"):
                black = min(range(1, 16), key=lambda i:
                            sum(palette[3*i:3*i+3]))
                for yy in range(64):
                    for xx in range(64):
                        index = yy * 64 + xx
                        if pixels[index] == 0:
                            continue
                        neighbors = ((-1,0),(1,0),(0,-1),(0,1),
                                     (-1,-1),(-1,1),(1,-1),(1,1))
                        is_edge = any(
                            not (0 <= xx+dx < 64 and 0 <= yy+dy < 64) or
                            pixels[(yy+dy)*64 + xx+dx] == 0
                            for dx, dy in neighbors)
                        if is_edge and pixels[index] != black:
                            raise AssertionError(
                                f"{name} {slot}: non-black silhouette pixel "
                                f"at ({xx},{yy}), palette index {pixels[index]}")
            for y in range(64):
                for x in range(64):
                    idx = pixels[y * 64 + x]
                    if idx == 0:
                        continue
                    r, g, b = palette[3*idx:3*idx+3]
                    if name in ("Baby_Bob", "Sapling"):
                        pale = min(r, g, b) >= 115 and max(r, g, b) - min(r, g, b) <= 95
                    else:
                        pale = min(r, g, b) >= 235 and max(r, g, b) - min(r, g, b) <= 16
                    if not pale:
                        continue
                    if any(0 <= x+dx < 64 and 0 <= y+dy < 64 and
                           pixels[(y+dy)*64 + (x+dx)] == 0
                           for dx, dy in ((-1,0),(1,0),(0,-1),(0,1),
                                          (-1,-1),(-1,1),(1,-1),(1,1))):
                        raise AssertionError(f"{name} {slot}: white perimeter "
                                             f"outline pixel at ({x},{y})")
            print(f"PASS {name} {slot}: approved-view error {intended:.1f} "
                  f"< reversed-view error {reversed_view:.1f}")
    with Image.open(directory / "anim_front.png") as animated:
        with Image.open(directory / "front.png") as front:
            if animated.size != (64, 128) or animated.mode != "P":
                raise AssertionError(f"{name}: animated battle front is not indexed 64x128")
            if animated.crop((0, 0, 64, 64)).tobytes() != front.tobytes():
                raise AssertionError(f"{name}: animated battle front differs from approved face")
            # Check both animation frames: GBA 4bpp cannot display palette index 16+.
            animated_indices = list(animated.getdata())
            if max(animated_indices) >= 16:
                raise AssertionError(
                    f"{name}: animated battle frame contains invalid 4bpp index "
                    f"{max(animated_indices)}")
            if animated.getpalette()[:48] != front.getpalette()[:48]:
                raise AssertionError(
                    f"{name}: animated front palette differs from approved front palette")
print("PASS: all three starters retain the approved battle front/back orientation")
# Wem's introduction uses an uncompressed PNG .gbapal. Loading it through
# the compressed-palette loader garbles the Roboboard colours on hardware.
intro = (ROOT / "src/pokeball.c").read_text(encoding="utf-8")
release = intro.split("static void CreateIntroReleaseSprite(", 1)[1].split("void CreatePokeballSpriteToReleaseMon(", 1)[0]
assert 'sIntroRoboboardPal[] = INCGFX_U16("graphics/intro_roboboard.png", ".gbapal")' in intro
assert "const struct SpritePalette palette = {sIntroRoboboardPal, GFX_TAG_INTRO_ROBOBOARD};" in release
assert "LoadSpritePalette(&palette);" in release
assert "const struct CompressedSpritePalette palette = {sIntroRoboboardPal" not in release
print("PASS: Wem's intro Roboboard uses the correct raw palette loader")


# Verify the intro release graphic itself, not just the C palette loader.
# The art installer must commit this 3-frame image alongside the palette;
# otherwise the ROM can compile with stale or corrupted Roboboard pixels.
with Image.open(ROOT / "graphics/intro_roboboard.png") as board:
    assert board.size == (16, 48) and board.mode == "P", (
        "Intro Roboboard must be an indexed 16x48 three-frame sprite")
    for frame in range(3):
        visible = sum(index != 0 for index in
                      board.crop((0, frame * 16, 16, (frame + 1) * 16)).getdata())
        assert visible >= 5, f"Intro Roboboard frame {frame} is blank"
print("PASS: intro Roboboard has three visible indexed frames")

ball_graphics = (ROOT / "src/data/graphics/pokeballs.h").read_text()
assert 'gBallGfx_Poke[] = INCGFX_U32("graphics/intro_roboboard.png", ".4bpp.lz")' in ball_graphics
assert 'gBallPal_Poke[] = INCGFX_U32("graphics/intro_roboboard.png", ".gbapal.lz")' in ball_graphics
ball_loader = intro.split("void LoadBallGfx(u8 ballId)", 1)[1].split("void FreeBallGfx", 1)[0]
assert "case BALL_POKE:" in ball_loader.split("default:", 1)[0]
print("PASS: battle capture loads the Roboboard and retains its open frame")


# The approved Bob/Sapling drawings occupy a full 64x64 battle canvas.
# Their original Pokemon species used smaller coordinate boxes; retaining
# those values can crop/reposition the replacement art in an actual battle.
# Billy is intentionally excluded: his already-approved coordinates stay put.
import re
for coord_file in ("front_pic_coordinates.h", "back_pic_coordinates.h"):
    coords = (ROOT / "src/data/pokemon_graphics" / coord_file).read_text()
    for species in ("TREECKO", "ZIGZAGOON"):
        pattern = (r"\[SPECIES_" + species +
                   r"\]\s*=\s*\{\s*\.size\s*=\s*"
                   r"MON_COORDS_SIZE\(64,\s*64\),\s*\.y_offset\s*=\s*0\s*\}")
        assert re.search(pattern, coords), (
            f"{coord_file}: {species} must use full 64x64 approved art coordinates")
print("PASS: Baby Bob and Sapling use full 64x64 front/back battle coordinates")

# The Controller is a separate unique species, not the old question-mark
# Unown graphics. Verify the actual GBA graphics tables and indexed source
# art installed by the build step, not just the encounter dialogue.
graphics_root = ROOT / "src/data/pokemon_graphics"
for table, expected in (
    ("front_pic_table.h", "gMonFrontPic_TheController"),
    ("back_pic_table.h", "gMonBackPic_TheController"),
    ("still_front_pic_table.h", "gMonStillFrontPic_TheController"),
    ("palette_table.h", "gMonPalette_TheController"),
    ("shiny_palette_table.h", "gMonShinyPalette_TheController"),
):
    contents = (graphics_root / table).read_text()
    if "pic_table" in table:
        expected_entry = f"SPECIES_SPRITE(OLD_UNOWN_C, {expected})"
    elif table == "palette_table.h":
        expected_entry = f"SPECIES_PAL(OLD_UNOWN_C, {expected})"
    else:
        expected_entry = f"SPECIES_SHINY_PAL(OLD_UNOWN_C, {expected})"
    assert expected_entry in contents, (
        f"{table}: The Controller still points to placeholder artwork")
controller_dir = ROOT / "graphics/pokemon/the_controller"
with Image.open(controller_dir / "front.png") as f, Image.open(controller_dir / "back.png") as b:
    assert f.mode == b.mode == "P" and f.size == b.size == (64, 64)
    front_pixels, back_pixels = list(f.getdata()), list(b.getdata())
    assert max(front_pixels + back_pixels) < 16, "Controller sprite exceeds GBA 4bpp palette"
    assert {6, 7, 8, 9, 11}.issubset(set(front_pixels)), (
        "Controller front must retain coloured buttons and angry red-and-white mouth")
    assert set(back_pixels).issubset({0, 1, 2, 5, 14}), (
        "Controller back must be plain blue with no face/buttons")
    mismatched_shape = sum((x == 0) != (y == 0)
                           for x, y in zip(front_pixels, back_pixels))
    assert mismatched_shape <= 4, (
        f"Controller front/back silhouette differs at {mismatched_shape} pixels")
with Image.open(controller_dir / "icon.png") as icon:
    assert icon.mode == "P" and icon.size == (32, 64)
    assert sum(pixel != 0 for pixel in icon.getdata()) > 40
print("PASS: The Controller uses approved front/back sprites, GBA palette, icon and species tables")
