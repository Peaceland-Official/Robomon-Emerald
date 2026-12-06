#!/usr/bin/env python3
"""Convert the supplied Baby Billy, Baby Bob and Sapling art into GBA sprites.

Only scales and palette-quantizes existing user artwork; no new designs.
The installer is deterministic and leaves all supplied original PNGs untouched.\nPrefer the previously approved detailed pixel-art fronts when available.
The same 16-colour palette is used for front and back, including the animated
front sheet, so the battle view never falls back to the placeholder Pokemon.
"""
from pathlib import Path
from collections import deque
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
STARTERS = (
    # Species' actual gMonIconPaletteIndices in src/pokemon_icon.c.
    ("Baby_Billy", "aron", 2),
    ("Baby_Bob", "zigzagoon", 2),
    ("Sapling", "treecko", 1),
)

def remove_edge_background(source):
    im = Image.open(source).convert("RGBA")
    w, h = im.size
    px = im.load()
    seen = bytearray(w * h)
    todo = deque()
    for x in range(w):
        todo.extend(((x, 0), (x, h - 1)))
    for y in range(h):
        todo.extend(((0, y), (w - 1, y)))
    while todo:
        x, y = todo.popleft()
        pos = y * w + x
        if seen[pos]:
            continue
        r, g, b, a = px[x, y]
        # Some approved pixel sprites have a navy backdrop; remove only
        # edge-connected background pixels, preserving enclosed black eyes.
        light_bg = min(r, g, b) >= 235 and max(r, g, b) - min(r, g, b) < 24
        navy_bg = b > r + 8 and b > g + 4 and r < 80 and g < 100 and b < 135
        if a > 32 and not (light_bg or navy_bg):
            continue
        seen[pos] = 1
        if x: todo.append((x - 1, y))
        if x + 1 < w: todo.append((x + 1, y))
        if y: todo.append((x, y - 1))
        if y + 1 < h: todo.append((x, y + 1))
    for y in range(h):
        for x in range(w):
            if seen[y * w + x]:
                px[x, y] = (0, 0, 0, 0)
    bounds = im.getbbox()
    if bounds is None:
        raise ValueError(f"No artwork remains in {source}")
    im = im.crop(bounds)
    # The supplied artwork is pixel art. LANCZOS blends opaque black
    # outline pixels with white source backgrounds during downsampling,
    # producing pale halos in Delta. NEAREST preserves the approved hard
    # colour boundaries before the shared 16-colour GBA quantisation.
    im.thumbnail((58, 58), Image.Resampling.NEAREST)
    canvas = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    canvas.alpha_composite(im, ((64 - im.width) // 2, 64 - im.height))
    return canvas

def install_icon(front, outdir, palette_index):
    """Build a true two-frame 32x64 party icon from approved ROBOMON art.

    Party icons use runtime palettes selected by species, not the
    palette embedded in the source PNG. Mapping against the latter can
    display a distorted/miscoloured Sapling even when its pixels are valid.
    Never paste a 64x64 battle front into the 32x32 icon frame.
    """
    path = outdir / "icon.png"
    with Image.open(path) as original:
        if original.size != (32, 64):
            raise ValueError(f"{path}: expected 32x64 two-frame party icon")
    pal_path = ROOT / "graphics" / "pokemon" / "icon_palettes" / (
        f"icon_palette_{palette_index}.pal")
    lines = pal_path.read_text().splitlines()
    if lines[:3] != ["JASC-PAL", "0100", "16"]:
        raise ValueError(f"{pal_path}: invalid runtime icon palette")
    colors = [tuple(map(int, line.split())) for line in lines[3:19]]
    if len(colors) != 16 or any(len(rgb) != 3 for rgb in colors):
        raise ValueError(f"{pal_path}: expected exactly 16 RGB colours")
    palette = [channel for rgb in colors for channel in rgb] + [0] * (768 - 48)
    subject = front.crop(front.getbbox())
    subject.thumbnail((16, 16), Image.Resampling.NEAREST)
    output = Image.new("P", (32, 64), 0)
    output.putpalette(palette)
    # Fit the narrow area left of the name, including the idle offset and bounce.
    x0, y0 = (32 - subject.width) // 2 + 4, (32 - subject.height) // 2 + 1
    for y in range(subject.height):
        for x in range(subject.width):
            r, g, b, a = subject.getpixel((x, y))
            if a < 128:
                continue
            index = min(range(1, 16), key=lambda i:
                        (r - colors[i][0]) ** 2 +
                        (g - colors[i][1]) ** 2 +
                        (b - colors[i][2]) ** 2)
            output.putpixel((x0 + x, y0 + y), index)
            output.putpixel((x0 + x, 32 + y0 + y), index)
    # Both frames must be independently valid 32x32 GBA tiles.
    assert output.crop((0, 0, 32, 32)).tobytes() == (
        output.crop((0, 32, 32, 64)).tobytes())
    assert max(output.getdata()) <= 15
    output.save(path, transparency=0, optimize=True)

def repair_white_outline(sprite, aggressive=False, light_threshold=110):
    """Repair connected pale/grey outline fragments without touching enclosed eyes.

    Pale grey and white pixels from the recovered artwork survive quantisation two or
    more pixels inside the silhouette. Recolour the *entire connected white
    fragment* only when it touches the transparent outside of the sprite.
    Fully enclosed white eyes and highlights remain exactly as supplied.
    """
    palette = sprite.getpalette()
    black = min(range(1, 16), key=lambda i: sum(palette[3*i:3*i+3]))
    w, h = sprite.size
    old = list(sprite.getdata())
    white = set()
    for i, slot in enumerate(old):
        if slot == 0:
            continue
        r, g, b = palette[3*slot:3*slot+3]
        if ((aggressive and min(r, g, b) >= 115 and
             max(r, g, b) - min(r, g, b) <= 95) or
            (not aggressive and min(r, g, b) >= light_threshold and
             max(r, g, b) - min(r, g, b) <= 28)):
            white.add(i)
    # Seed only visible white pixels on the external silhouette. Flood
    # through connected white pixels, not through transparent pixels or
    # differently coloured art. This also catches multi-pixel white fringes.
    neighbors = ((-1,0),(1,0),(0,-1),(0,1),
                 (-1,-1),(-1,1),(1,-1),(1,1))
    fringe = deque()
    for i in white:
        x, y = i % w, i // w
        if any(not (0 <= x+dx < w and 0 <= y+dy < h) or
               old[(y+dy)*w + (x+dx)] == 0
               for dx, dy in neighbors):
            fringe.append(i)
    repaired = old.copy()
    visited = set(fringe)
    while fringe:
        i = fringe.popleft()
        repaired[i] = black
        x, y = i % w, i // w
        for dx, dy in neighbors:
            nx, ny = x+dx, y+dy
            ni = ny*w + nx
            if (0 <= nx < w and 0 <= ny < h and
                    ni in white and ni not in visited):
                visited.add(ni)
                fringe.append(ni)
    sprite.putdata(repaired)
    return sprite


def enforce_black_silhouette(sprite):
    """Make the existing Bob/Sapling silhouette edge solid black, in place.

    The approved rear-view source art contains no outline, and quantization
    leaves pale/green gaps in Sapling's front outline. Recolour ONLY the
    outermost opaque pixels (8-neighbour boundary), without changing the
    silhouette, transparent background, internal colours, eyes or mouth.
    This is intentionally NOT applied to approved Baby Billy.
    """
    palette = sprite.getpalette()
    black = min(range(1, 16), key=lambda i: sum(palette[3*i:3*i+3]))
    w, h = sprite.size
    original = list(sprite.getdata())
    result = original.copy()
    neighbors = ((-1, 0), (1, 0), (0, -1), (0, 1),
                 (-1, -1), (-1, 1), (1, -1), (1, 1))
    for y in range(h):
        for x in range(w):
            pos = y*w + x
            if original[pos] == 0:
                continue
            if any(not (0 <= x+dx < w and 0 <= y+dy < h) or
                   original[(y+dy)*w + x+dx] == 0
                   for dx, dy in neighbors):
                result[pos] = black
    sprite.putdata(result)
    return sprite


def remove_detached_artifacts(sprite):
    """Discard isolated background flecks while keeping the main sprite intact."""
    w, h = sprite.size
    pixels = list(sprite.getdata())
    remaining = {i for i, p in enumerate(pixels) if p != 0}
    components = []
    while remaining:
        seed = remaining.pop()
        component = {seed}
        queue = [seed]
        while queue:
            i = queue.pop()
            x, y = i % w, i // w
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1),
                           (-1, -1), (1, 1), (1, -1), (-1, 1)):
                nx, ny = x + dx, y + dy
                j = ny * w + nx
                if 0 <= nx < w and 0 <= ny < h and j in remaining:
                    remaining.remove(j)
                    component.add(j)
                    queue.append(j)
        components.append(component)
    if components:
        main = max(components, key=len)
        sprite.putdata([p if i in main else 0 for i, p in enumerate(pixels)])
    return sprite

def match_rear_materials(name, front, back):
    # The approved rear drawings used different paint for the same materials.
    # Use the front's indexed shades so both views also match with a shiny palette.
    palette = front.getpalette()
    front_pixels = list(front.getdata())
    primary_slots = sorted(set(front_pixels) - {0}, key=front_pixels.count, reverse=True)

    def dominant(matches):
        return next(slot for slot in primary_slots if matches(*palette[slot * 3:slot * 3 + 3]))

    def blue(r, g, b):
        return b > r + 20 and g > r + 20

    def gray(r, g, b):
        return 75 < r < 175 and max(r, g, b) - min(r, g, b) < 30

    def gold(r, g, b):
        return r > 200 and g > 150 and b < 135

    def green(r, g, b):
        return g > r + 45 and g > b + 45

    if name == "Baby_Billy":
        materials = (gray, blue)
    elif name == "Baby_Bob":
        materials = (gold, blue)
    else:
        materials = (green,)

    remap = list(range(256))
    for matches in materials:
        shade = dominant(matches)
        for slot in range(1, 16):
            if matches(*palette[slot * 3:slot * 3 + 3]):
                remap[slot] = shade
    back.putdata([remap[slot] for slot in back.getdata()])


def install(name, species, icon_palette_index):
    # Use the original approved front drawings in the front slot, never the back.\n    # The alternative auto-pixelated
    # sources introduce unwanted facial details and noisy textures.
    # Source labels in the recovered artwork are reversed relative to
    # the GBA front/back slots. The front slot must show the character face,
    # while the back slot must show the character from behind in battle.
    front_source = ROOT / "graphics" / (name + "_back.png")
    back_source = ROOT / "graphics" / (name + "_front.png")
    front = remove_edge_background(front_source)
    back = remove_edge_background(back_source)
    combined = Image.new("RGBA", (128, 64))
    combined.alpha_composite(front, (0, 0))
    combined.alpha_composite(back, (64, 0))
    flat = Image.new("RGB", combined.size, (255, 255, 255))
    flat.paste(combined.convert("RGB"), mask=combined.getchannel("A"))
    quantized = flat.quantize(colors=15, method=Image.Quantize.MEDIANCUT)
    rgb_palette = quantized.getpalette()[:45]
    mapping_palette = Image.new("P", (1, 1))
    mapping_palette.putpalette(rgb_palette + [0] * (768 - len(rgb_palette)))
    output_palette = [0, 0, 0] + rgb_palette + [0] * (768 - 3 - len(rgb_palette))
    # Only Bob and Sapling need the extra outline repair. Billy is approved.
    if name in ("Baby_Bob", "Sapling"):
        darkest = min(range(1, 16), key=lambda i: sum(output_palette[3*i:3*i+3]))
        output_palette[3*darkest:3*darkest+3] = [0, 0, 0]
    outdir = ROOT / "graphics" / "pokemon" / species
    outdir.mkdir(parents=True, exist_ok=True)
    indexed = []
    for source, filename in ((front, "front.png"), (back, "back.png")):
        mapped = source.convert("RGB").quantize(palette=mapping_palette, dither=Image.Dither.NONE)
        image = Image.new("P", (64, 64), 0)
        image.putpalette(output_palette)
        # Pillow may select padded palette index 15 (black) because
        # mapping_palette has 256 entries, although only 0..14 are valid.
        # Adding 1 would create index 16: GBA 4bpp silently drops that
        # pixel, producing the broken/transparent black outlines in Delta.
        # Remap padded entries to the actual darkest VALID palette slot.
        valid_black = min(range(1, 16), key=lambda i:
                          sum(output_palette[3*i:3*i+3]))
        # Preserve the original solid dark outlines explicitly. Palette
        # quantization can map near-black source pixels to a light colour,
        # especially when the 15-colour budget is shared by both views.
        # Only apply to Bob/Sapling; Billy's approved artwork is untouched.
        source_pixels = list(source.getdata())
        mapped_pixels = list(mapped.getdata())
        restored = []
        for i, (red, green, blue, alpha) in zip(mapped_pixels, source_pixels):
            if alpha < 128:
                restored.append(0)
            elif name in ("Baby_Bob", "Sapling") and max(red, green, blue) <= 65:
                restored.append(valid_black)
            else:
                if name == "Baby_Billy":
                    # Match opaque source RGB directly to valid shared slots.
                    # Never let padded black entries swallow blue head pixels.
                    restored.append(min(range(1, 16), key=lambda j:
                        sum((a-b)**2 for a,b in zip((red,green,blue),
                            output_palette[3*j:3*j+3]))))
                else:
                    restored.append(valid_black if i >= 15 else i + 1)
        image.putdata(restored)
        assert max(image.getdata()) < 16, "GBA 4bpp palette index overflow"
        # Billy’s rear head is intentionally gray up to the silhouette.
        # Flood-filling its edge as a light fringe turns the whole head black.
        light_threshold = 235 if name == "Baby_Billy" and filename == "back.png" else 110
        repair_white_outline(image, aggressive=name in ("Baby_Bob", "Sapling"),
                             light_threshold=light_threshold)
        if name in ("Baby_Bob", "Sapling"):
            remove_detached_artifacts(image)
            enforce_black_silhouette(image)
        if filename == "back.png":
            match_rear_materials(name, indexed[0], image)
        image.save(outdir / filename, transparency=0, bits=4)
        indexed.append(image)
    animated = Image.new("P", (64, 128), 0)
    animated.putpalette(output_palette)
    animated.paste(indexed[0], (0, 0))
    animated.paste(indexed[0], (0, 64))
    animated.save(outdir / "anim_front.png", transparency=0, bits=4)
    paltext = "JASC-PAL\n0100\n16\n" + "".join(
        f"{output_palette[3*i]} {output_palette[3*i+1]} {output_palette[3*i+2]}\n"
        for i in range(16)
    )
    (outdir / "normal.pal").write_text(paltext)
    (outdir / "shiny.pal").write_text(paltext)
    # Sapling has a hand-pixelled icon sized for the native party slots.
    if species != "treecko":
        install_icon(front, outdir, icon_palette_index)
    print(f"{name}: installed original front/back art for {species}, 64x64, shared 16-colour palette")

if __name__ == "__main__":
    for name, species, icon_palette_index in STARTERS:
        install(name, species, icon_palette_index)
