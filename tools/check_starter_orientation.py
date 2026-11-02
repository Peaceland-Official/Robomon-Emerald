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

for name, species in STARTERS:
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
            if animated.size != (64, 128) or animated.crop((0, 0, 64, 64)).tobytes() != front.tobytes():
                raise AssertionError(f"{name}: animated battle front differs from approved face")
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
