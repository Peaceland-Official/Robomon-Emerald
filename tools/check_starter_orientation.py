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
            print(f"PASS {name} {slot}: approved-view error {intended:.1f} "
                  f"< reversed-view error {reversed_view:.1f}")
    with Image.open(directory / "anim_front.png") as animated:
        with Image.open(directory / "front.png") as front:
            if animated.size != (64, 128) or animated.crop((0, 0, 64, 64)).tobytes() != front.tobytes():
                raise AssertionError(f"{name}: animated battle front differs from approved face")
print("PASS: all three starters retain the approved battle front/back orientation")
