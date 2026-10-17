#!/usr/bin/env python3
"""Recolour existing Emerald overworld animation sheets without changing frame layout."""
from pathlib import Path
from PIL import Image
import colorsys

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "graphics/object_events/pics/people"

def hsv(rgb):
    return colorsys.rgb_to_hsv(*(c / 255 for c in rgb))

def colourize(rgb, hue, saturation=0.88, value_scale=1):
    h, s, v = hsv(rgb)
    r, g, b = colorsys.hsv_to_rgb(hue, saturation, min(1, v * value_scale))
    return tuple(round(x * 255) for x in (r, g, b))

def recolour(path, character):
    im = Image.open(path).convert("RGBA")
    pixels = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = pixels[x, y]
            if a < 32 or max(r, g, b) < 38:
                continue
            h, s, v = hsv((r, g, b))
            out = (r, g, b)
            if character == "riku":
                # Brendan's red clothing becomes electric blue; bright accents yellow.
                if (h < .07 or h > .94) and s > .32:
                    out = colourize((r, g, b), .69, .92)
                elif .07 <= h < .19 and s > .40:
                    out = colourize((r, g, b), .15, .92)
            else:
                # May's red outfit becomes purple; yellow highlights become red.
                if (h < .07 or h > .94) and s > .32:
                    out = colourize((r, g, b), .77, .86)
                elif .07 <= h < .20 and s > .35:
                    out = colourize((r, g, b), .01, .88)
            pixels[x, y] = (*out, a)
    im.save(path)
    print("Updated", path.relative_to(ROOT))

for character, source in (("riku", "brendan"), ("mei", "may")):
    for motion in ("walking", "running"):
        recolour(BASE / source / (motion + ".png"), character)
