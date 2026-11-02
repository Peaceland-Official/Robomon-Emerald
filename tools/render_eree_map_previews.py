#!/usr/bin/env python3
"""Render deterministic, tile-only Etty/Eree map previews for visual review.

These are reconstructed map/tileset images, NOT emulator screenshots.
The optional event overlay marks script/NPC positions, not in-game sprites.
"""
import json
import struct
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "visual-diagnostics"
OUT.mkdir(exist_ok=True)


def load_palette(directory, index):
    lines = (directory / "palettes" / f"{index:02}.pal").read_text().splitlines()[3:]
    return [tuple(map(int, line.split())) for line in lines if len(line.split()) == 3]


def render(map_name, primary, secondary):
    map_data = json.loads((ROOT / "data/maps" / map_name / "map.json").read_text())
    layouts = json.loads((ROOT / "data/layouts/layouts.json").read_text())["layouts"]
    layout = next(entry for entry in layouts if entry["id"] == map_data["layout"])
    width, height = layout["width"], layout["height"]
    raw = (ROOT / layout["blockdata_filepath"]).read_bytes()
    assert len(raw) == width * height * 2
    cells = struct.unpack(f"<{width * height}H", raw)
    sources = [
        ROOT / "data/tilesets/primary" / primary,
        ROOT / "data/tilesets/secondary" / secondary,
    ]
    tile_images = [Image.open(path / "tiles.png") for path in sources]
    metatiles = [(path / "metatiles.bin").read_bytes() for path in sources]
    palettes = [[load_palette(path, i) for i in range(16)] for path in sources]
    canvas = Image.new("RGB", (width * 16, height * 16), (220, 220, 220))
    tile_cache = {}

    def draw_tile(encoded):
        if encoded in tile_cache:
            return tile_cache[encoded]
        tile_id, palette_id = encoded & 1023, (encoded >> 12) & 15
        source_id = 0 if tile_id < 512 else 1
        local_id = tile_id if source_id == 0 else tile_id - 512
        source = tile_images[source_id]
        columns, rows = source.width // 8, source.height // 8
        if not 0 <= local_id < columns * rows:
            # Some inherited Petalburg metatiles reference absent bottom-layer
            # graphics beneath an opaque top layer. Make any exposed gaps
            # unmistakable rather than crashing the preview renderer.
            placeholder = Image.new("RGBA", (8, 8), (255, 0, 255, 255))
            tile_cache[encoded] = placeholder
            return placeholder
        x, y = (local_id % columns) * 8, (local_id // columns) * 8
        cropped = source.crop((x, y, x + 8, y + 8))
        palette = palettes[1 if palette_id >= 6 else 0][palette_id]
        rgba = Image.new("RGBA", (8, 8))
        rgba.putdata([(*palette[pixel], 0 if pixel == 0 else 255)
                      for pixel in cropped.getdata()])
        if encoded & 0x400:
            rgba = rgba.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        if encoded & 0x800:
            rgba = rgba.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        tile_cache[encoded] = rgba
        return rgba

    for row in range(height):
        for col in range(width):
            block = cells[row * width + col] & 1023
            source_id = 0 if block < 512 else 1
            block_id = block if source_id == 0 else block - 512
            entries = struct.unpack_from("<8H", metatiles[source_id], block_id * 16)
            for layer in range(2):
                for subrow in range(2):
                    for subcol in range(2):
                        tile = draw_tile(entries[layer * 4 + subrow * 2 + subcol])
                        pos = (col * 16 + subcol * 8, row * 16 + subrow * 8)
                        canvas.paste(tile, pos, tile)
    # An absent inherited underlayer is harmless only when fully hidden
    # beneath an opaque upper tile. Fail if the diagnostic placeholder is
    # actually visible in the final static map preview.
    exposed_missing_pixels = sum(rgb == (255, 0, 255) for rgb in canvas.getdata())
    if exposed_missing_pixels:
        raise AssertionError(
            f"{map_name}: {exposed_missing_pixels} exposed magenta missing-graphics pixels")
    scale = 3
    preview = canvas.resize((width * 16 * scale, height * 16 * scale),
                            Image.Resampling.NEAREST)
    preview.save(OUT / f"{map_name}-tiles-only.png")

    annotated = preview.copy()
    pen = ImageDraw.Draw(annotated)
    # Mark map events at their actual 16x16-tile coordinates.
    # These overlays are for debugging; they are not rendered by the game.
    for kind, key, color in (
        ("NPC", "object_events", "#ff5a5a"),
        ("sign", "bg_events", "#ffdf40"),
        ("warp", "warp_events", "#60baff"),
        ("trigger", "coord_events", "#dd77ff"),
    ):
        for event in map_data.get(key, []):
            x, y = int(event["x"]), int(event["y"])
            cx, cy = (x * 16 + 8) * scale, (y * 16 + 8) * scale
            pen.ellipse((cx - 7, cy - 7, cx + 7, cy + 7),
                        fill=color, outline="black", width=2)
            label = str(event.get("local_id") or event.get("script") or kind)
            pen.text((cx + 9, cy - 9), label.replace("Etty_EreeLab_EventScript_", ""),
                     fill="black", stroke_width=2, stroke_fill="white")
    annotated.save(OUT / f"{map_name}-events-overlay.png")
    print(f"Rendered {map_name}: {width}x{height}, "
          f"{len(map_data['object_events'])} NPCs, "
          f"{len(map_data['bg_events'])} background events")


render("Etty", "general", "petalburg")
render("Etty_EreeLab", "building", "lab")
print("These previews are static tile renders, not emulator screenshots.")
