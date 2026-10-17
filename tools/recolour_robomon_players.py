#!/usr/bin/env python3
"""Recolour the original walking/running sheets, preserving every animation frame."""
from pathlib import Path
from PIL import Image
import colorsys

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "graphics/object_events/pics/people"

def hsv(rgb):
    return colorsys.rgb_to_hsv(*(c / 255 for c in rgb))

def new_colour(rgb, hue, saturation):
    _, _, v = hsv(rgb)
    return tuple(round(c * 255) for c in colorsys.hsv_to_rgb(hue, saturation, v))

def recolour(path, character):
    im = Image.open(path).convert("RGBA")
    p = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = p[x, y]
            if a < 32:
                continue
            h, s, v = hsv((r, g, b))
            result = (r, g, b)
            if character == "riku":
                if (h < .07 or h > .94) and s > .32:
                    result = new_colour((r,g,b), .69, .91)  # blue clothing
                elif .07 <= h < .19 and s > .40:
                    result = new_colour((r,g,b), .15, .92)  # yellow accents
            else:
                if (h < .07 or h > .94) and s > .32:
                    result = new_colour((r,g,b), .77, .88)  # purple clothing
                elif .07 <= h < .19 and s > .45:
                    result = new_colour((r,g,b), .01, .90)  # red accents
            p[x, y] = (*result, a)

    if character == "mei":
        # Add tiny red heart motifs only over purple fabric, never skin or hair.
        # Emerald's overworld animation sheets are arranged in 16x32 frames.
        fw, fh = 16, 32
        for top in range(0, im.height - fh + 1, fh):
            for left in range(0, im.width - fw + 1, fw):
                # Find purple fabric near the torso; avoid guessing the frame's facing.
                candidates = []
                for yy in range(top + 11, min(top + 23, im.height)):
                    for xx in range(left + 3, min(left + 13, im.width)):
                        rr, gg, bb, aa = p[xx, yy]
                        hh, ss, vv = hsv((rr, gg, bb))
                        if aa > 200 and .70 < hh < .87 and ss > .4:
                            candidates.append((xx, yy))
                if len(candidates) < 7:
                    continue
                # Choose a fabric pixel near the upper torso; all heart pixels
                # must already belong to the purple clothing mask.
                cx = sorted(x for x, y in candidates)[len(candidates)//2]
                cy = min(y for x, y in candidates) + 2
                for dx, dy in ((-1,0),(1,0),(0,1)):
                    xx, yy = cx + dx, cy + dy
                    if (xx, yy) not in candidates:
                        continue
                    rr, gg, bb, aa = p[xx, yy]
                    p[xx, yy] = (220, 48, 72, aa)

    # GBA object graphics treat palette entry zero as transparent. PNG alpha
    # alone is not sufficient: preserve the source sheet's background as index 0.
    # In older generated sheets, the transparent region was accidentally made
    # opaque. Recover it by flood-filling the edge-connected corner colour.
    from collections import deque
    width, height = im.size
    corner = im.getpixel((0, 0))[:3]
    transparent = bytearray(width * height)
    queue = deque()
    for x in range(width):
        queue.extend(((x, 0), (x, height - 1)))
    for y in range(height):
        queue.extend(((0, y), (width - 1, y)))
    while queue:
        x, y = queue.popleft()
        idx = y * width + x
        if transparent[idx]:
            continue
        r, g, b, a = im.getpixel((x, y))
        if a >= 32 and (r, g, b) != corner:
            continue
        transparent[idx] = 1
        if x: queue.append((x - 1, y))
        if x + 1 < width: queue.append((x + 1, y))
        if y: queue.append((x, y - 1))
        if y + 1 < height: queue.append((x, y + 1))

    # Quantize ONLY opaque character pixels to 15 colours. The transparent
    # background must not consume a colour slot or get merged with the sprite.
    opaque = Image.new("RGB", im.size, (255, 0, 255))
    mask = Image.new("L", im.size, 0)
    mask.putdata([0 if transparent[i] else 255 for i in range(width * height)])
    opaque.paste(im.convert("RGB"), (0, 0), mask)
    indexed = opaque.quantize(colors=15, method=Image.Quantize.MEDIANCUT)
    palette = indexed.getpalette()[:45]
    pixels = list(indexed.getdata())
    out = Image.new("P", im.size)
    out.putpalette([255, 0, 255] + palette + [0] * (768 - 48))
    out.putdata([0 if transparent[i] else pixels[i] + 1 for i in range(width * height)])
    out.info["transparency"] = 0
    out.save(path)
    print("Updated", path.relative_to(ROOT), im.size, "indexed PNG; transparent background index 0")

for character, original in (("riku", "brendan"), ("mei", "may")):
    for animation in ("walking", "running"):
        recolour(BASE / original / (animation + ".png"), character)
