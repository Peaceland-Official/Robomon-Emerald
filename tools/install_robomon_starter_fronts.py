#!/usr/bin/env python3
"""Install the user's original starter art as GBA-compatible front sprites.

Existing starter selection uses Aron, Zigzagoon and Treecko as internal slots.
No artwork is generated. The original high-resolution PNGs are left untouched.\nThis script is also the automatic workflow trigger.
"""
from pathlib import Path
from collections import deque
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
STARTERS = (
    ("Baby_Billy_front.png", "aron"),
    ("Baby_Bob_front.png", "zigzagoon"),
    ("Sapling_front.png", "treecko"),
)
RESAMPLE = Image.Resampling.LANCZOS

def prepare(source):
    im = Image.open(source).convert("RGBA")
    # Remove only light, edge-connected background. Do not erase white
    # details enclosed within the character.
    w, h = im.size
    pixels = im.load()
    visited = bytearray(w * h)
    queue = deque()
    for x in range(w):
        queue.extend(((x, 0), (x, h - 1)))
    for y in range(h):
        queue.extend(((0, y), (w - 1, y)))
    while queue:
        x, y = queue.popleft()
        idx = y * w + x
        if visited[idx]:
            continue
        r, g, b, a = pixels[x, y]
        if a > 32 and not (min(r, g, b) >= 235 and max(r, g, b) - min(r, g, b) < 24):
            continue
        visited[idx] = 1
        if x: queue.append((x - 1, y))
        if x + 1 < w: queue.append((x + 1, y))
        if y: queue.append((x, y - 1))
        if y + 1 < h: queue.append((x, y + 1))
    for y in range(h):
        for x in range(w):
            if visited[y * w + x]:
                pixels[x, y] = (0, 0, 0, 0)
    box = im.getbbox()
    if box is None:
        raise ValueError(f"No artwork remains in {source}")
    im = im.crop(box)
    im.thumbnail((58, 58), RESAMPLE)
    canvas = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    canvas.alpha_composite(im, ((64 - im.width) // 2, 64 - im.height))
    # Quantize only the visible art to 15 colours; index 0 is transparent.
    alpha = canvas.getchannel("A")
    flattened = Image.new("RGB", canvas.size, (255, 255, 255))
    flattened.paste(canvas.convert("RGB"), mask=alpha)
    indexed = flattened.quantize(colors=15, method=Image.Quantize.MEDIANCUT)
    rawpal = indexed.getpalette()
    result = Image.new("P", (64, 64))
    result.putpalette([0, 0, 0] + rawpal[:45] + [0] * (768 - 48))
    result.putdata([0 if a < 128 else i + 1
                    for i, a in zip(indexed.getdata(), alpha.getdata())])
    result.info["transparency"] = 0
    palette = result.getpalette()
    paltext = "JASC-PAL\n0100\n16\n" + "".join(
        f"{palette[i*3]} {palette[i*3+1]} {palette[i*3+2]}\n"
        for i in range(16)
    )
    return result, paltext

for filename, species in STARTERS:
    source = ROOT / "graphics" / filename
    if not source.is_file():
        raise FileNotFoundError(f"Missing user artwork: {source}")
    sprite, palette = prepare(source)
    destination = ROOT / "graphics" / "pokemon" / species
    sprite.save(destination / "front.png")
    (destination / "normal.pal").write_text(palette)
    print(f"Installed {filename} -> {species}/front.png (64x64, 16 colours)")
