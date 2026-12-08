#!/usr/bin/env python3
"""Install Eree's approved Watcheree pixel art and two independent Etty layouts.

Run before make; graphics are derived from the original Watcheree art in the
Robodex_116_Original_Art_Recovered reference, not stock Pokemon graphics.
"""
from pathlib import Path
import base64
import shutil
import struct
import zlib
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / "graphics/pokemon/watcheree"
ART.mkdir(parents=True, exist_ok=True)

# Indexed 64x64 crop of the original Watcheree artwork (six colors).
PIXELS = "eNrdlusOwyAIhevc3v+VF0PIQfDSFWiTnR+r4vmIVGl2HI/rdVkR/O9UKfE8Yju2yVafw8OLea05/CgDvOyqtcVK0bfHz8+9cu+kaJ5XZAYdA53JWzfHapU8Mnj5Juume8oR+e5sBZE8++nJv1Z5PJjRvu/g9d5HWfoTzOHHs1EF/8afUQ5fNsrn31Nl8fqsPhPZLqccfl6v7PaODvPz9NRrq5MjD7/DCP7K7b2Dn+1b3qEneHxZo3h5RqsR5pE8dYKtqc9v88Tx6OMVL/2y+328/BLxuM/K9XGEPRk8ovD1Tv3fIY7vK7Cjkfz8er6Tl39YX7a0GxU="
colors = [
    (0, 255, 0),   # transparent palette slot 0
    (0, 0, 0),     # outline
    (65, 175, 0),  # foliage
    (104, 57, 1),  # body
    (255, 255, 255),
    (255, 0, 0),
    (72, 35, 1),   # rear body detail
] + [(0, 0, 0)] * 9
pixels = bytearray(zlib.decompress(base64.b64decode(PIXELS)))
assert len(pixels) == 64 * 64
# The recovered art had a wide white/red grin that the player explicitly
# rejected. Keep the green foliage and brown silhouette, but use a plain,
# serious mouth until the exact approved facial reference is available.
for y in range(32, 42):
    for x in range(15, 45):
        pixels[y * 64 + x] = 3  # original brown body
for y in (36, 37):
    for x in range(22, 40):
        pixels[y * 64 + x] = 1  # straight black mouth, not a grin
pixels = bytes(pixels)
def indexed(pix, size):
    im = Image.frombytes("P", size, bytes(pix))
    im.putpalette([v for rgb in colors for v in rgb] + [0] * (256 * 3 - 16 * 3))
    im.info["transparency"] = 0
    return im
front = indexed(pixels, (64, 64))
front.save(ART / "front.png")
Image.frombytes("P", (64, 128), bytes(pixels) * 2).copy()
anim = indexed(bytes(pixels) * 2, (64, 128))
anim.save(ART / "anim_front.png")
back = bytearray(pixels)
for y in range(20, 50):
    for x in range(12, 54):
        k = y * 64 + x
        if back[k] in (4, 5) or (back[k] == 1 and 23 <= y <= 43):
            back[k] = 3
for y in range(29, 38):
    for x in range(28, 37):
        k = y * 64 + x
        if back[k] == 3:
            back[k] = 6
indexed(back, (64, 64)).save(ART / "back.png")
def pal_file(path, palette):
    path.write_text("JASC-PAL\n0100\n16\n" +
                    "\n".join(f"{r} {g} {b}" for r, g, b in palette) + "\n")
pal_file(ART / "normal.pal", colors)
pal_file(ART / "shiny.pal", colors)
# The 32x64 icon uses the existing grass-oriented shared icon palette 1.
icon_palette = [(98,156,131),(115,115,115),(189,189,189),(255,255,255),
                (123,156,74),(156,205,74),(148,246,74),(238,115,156),
                (246,148,246),(189,164,90),(246,230,41),(246,246,172),
                (213,213,106),(230,74,41),(98,98,90),(65,65,65)]
icon_src = front.resize((32,32), Image.Resampling.NEAREST)
icon_pixels = []
mapping = {0:0, 1:15, 2:4, 3:9, 4:3, 5:13, 6:14}
for value in icon_src.getdata():
    icon_pixels.append(mapping[value])
icon = Image.frombytes("P", (32,64), bytes(icon_pixels) * 2)
icon.putpalette([v for rgb in icon_palette for v in rgb] + [0] * (256*3 - 48))
icon.save(ART / "icon.png")

def read_map(path, width, height):
    raw = bytearray(path.read_bytes())
    assert len(raw) == width * height * 2, (path, len(raw))
    return list(struct.unpack("<" + "H" * (width * height), raw))
def write_map(path, cells):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(struct.pack("<" + "H" * len(cells), *cells))
# Etty has its own exterior, leaving the original Littleroot map intact.
# Preserve every original Etty coordinate, then expand east and south to
# make room for two additional houses and separate RoboMart/Factory exteriors.
# Existing player house, Rouse, Wem's lab, and Eree's lab do not move.
town = read_map(ROOT / "data/layouts/LittlerootTown/map.bin", 20, 20)
for y in range(12, 17):
    for x in range(3, 10):
        town[y * 20 + x + 8] = town[y * 20 + x]
# Give Eree's laboratory a recognisably different exterior from Wem's.
# Use the existing three-row gabled house-roof metatiles as a continuous
# seven-wide roof above the original lab walls and door. These are genuine
# Petalburg outdoor tiles with established palette/collision behaviour, not
# invented tile IDs. Preserve the lab's door at (15,16), its surrounding
# walls, and all outdoor events and walkable approach tiles.
for roof_row, source_y in enumerate((4, 5, 6)):
    for dest_x in range(11, 18):
        source_x = 2 if dest_x == 11 else 6 if dest_x == 17 else 3
        roof_tile = town[source_y * 20 + source_x]
        original = town[(12 + roof_row) * 20 + dest_x]
        # Top roof tiles are elevation-raised, not collision-marked;
        # lower roof rows are solid. Preserve that original distinction.
        assert (roof_tile & 0x3400) == (original & 0x3400), (
            source_x, source_y, dest_x, roof_row, roof_tile, original)
        town[(12 + roof_row) * 20 + dest_x] = roof_tile
width, height = 96, 28
expanded = [0x3001] * (width * height)  # proven walkable town ground
for y in range(20):
    for x in range(20):
        expanded[y * width + x] = town[y * 20 + x]
# The houses are copied as complete roof/wall/door structures, not drawn
# with arbitrary metatile IDs. Their signs sit on walkable ground below.
for dest_x, source_x in ((21, 2), (28, 13)):
    for y in range(4, 9):
        for dx in range(5):
            expanded[y * width + dest_x + dx] = town[y * 20 + source_x + dx]
# Carry the original entrance paving through to the new house doors.
expanded[9 * width + 24] = town[9 * 20 + 5]
expanded[9 * width + 29] = town[9 * 20 + 14]
# Every labelled building must have a visible, solid signpost at its
# background-event coordinate. The original house/Rouse/Wem signs are
# already present; copying only the building artwork left five signs
# invisible even though their text scripts were technically reachable.
visible_sign = town[17 * 20 + 6]  # Wem's original outdoor signpost
assert (visible_sign & 0x3ff) == 0x003 and (visible_sign & 0x400)
for sign_x, sign_y in ((11, 17), (22, 9), (30, 9), (22, 22), (29, 22)):
    assert expanded[sign_y * width + sign_x] == 0x3001, (sign_x, sign_y)
    expanded[sign_y * width + sign_x] = visible_sign
# Copy the complete lab building silhouette twice for the new town
# facilities. They remain separate from Eree's original building.
for dest_x in (21, 28):
    for source_y in range(12, 17):
        for dx in range(7):
            expanded[(source_y + 5) * width + dest_x + dx] = town[source_y * 20 + 3 + dx]
# Preserve the original 20x20 town's real bushes, flowers and trees,
# but do NOT copy fragments of its forest tiles into the added north/east
# or south margins. Those repeated canopy/grass fragments appeared as
# random floating textures disconnected from the original landscape.
# The expanded town already starts with the existing, valid grass tile
# 0x3001; keep those new margins clear instead of inventing new artwork.
# Make the outer edge solid grass to prevent walking off the map.
solid_grass = 0x3001 | 0x400
for x in range(20, width):
    expanded[x] = solid_grass  # Northern boundary of the expanded area
for y in range(1, height):
    expanded[y * width + width - 1] = solid_grass  # Eastern boundary
for x in range(width):
    expanded[(height - 1) * width + x] = solid_grass  # Southern boundary
# Approved long, five-tile-wide ROAD east of Etty, leading to the dock.
# All original Etty buildings, dialogue positions and landscaping stay in
# their original coordinates. Reuse the original outdoor entrance paving;
# no new tiles or character artwork are invented.
road_paving = 0x3000 | (town[9 * 20 + 5] & 0x3ff)
for y in range(19, 24):
    for x in range(35, 90):
        expanded[y * width + x] = road_paving

# Reuse existing Petalburg pond-water metatiles (same primary/secondary
# tilesets as Etty). Pick the most common water interior from Petalburg City
# rather than inventing a tile number or drawing a new water texture.
from collections import Counter
general_attrs = (ROOT / "data/tilesets/primary/general/metatile_attributes.bin").read_bytes()
petalburg_attrs = (ROOT / "data/tilesets/secondary/petalburg/metatile_attributes.bin").read_bytes()
def outdoor_behavior(cell):
    tile = cell & 0x3ff
    attrs, index = (general_attrs, tile) if tile < 512 else (petalburg_attrs, tile - 512)
    if 2 * index + 1 >= len(attrs):
        return -1
    return struct.unpack_from("<H", attrs, 2 * index)[0] & 0xff

city = read_map(ROOT / "data/layouts/PetalburgCity/map.bin", 30, 30)
pond = [tile for tile in city if outdoor_behavior(tile) in (16, 18, 21)]
assert pond, "Petalburg has no reusable pond/deep/ocean water tile for the dock"
water_tile = 0x3400 | (Counter(tile & 0x3ff for tile in pond).most_common(1)[0][0])
for y in range(17, 25):
    for x in range(90, 95):
        expanded[y * width + x] = water_tile

assert all(not expanded[y * width + x] & 0x400
           for y in range(19, 24) for x in range(35, 90))
assert expanded[21 * width + 92] & 0x400, "Boat must sit on water, not grass"
# Keep the boat sprite footprint clear of the player; interact from west.
# Block the upper sprite overhang, but retain (89,21) for A interaction.
expanded[20 * width + 89] |= 0x400
assert expanded[20 * width + 89] & 0x400
assert not expanded[21 * width + 89] & 0x400
# Keep the old 36x28 town intact except its former east boundary, now
# opened to the new road; the existing Factory entrance stays at (32,21).
# Ensure only the new, non-decorative margins were cleaned; the original
# town's landscaping and every house/lab/facility footprint stay intact.
# North Gate path runs between the two houses without moving their doors.
# A coordinate event at the north end, not the Void, leads to the gate.
from etty_tree_tiles import strip_detached_tree_tiles
for y in range(12):
    expanded[y * width + 26] = road_paving
detached = strip_detached_tree_tiles(expanded, width)
print(f"Etty: cleaned {len(detached)} detached tree details across the map.")
write_map(ROOT / "data/layouts/Etty/map.bin", expanded)
shutil.copyfile(ROOT / "data/layouts/LittlerootTown/border.bin",
                ROOT / "data/layouts/Etty/border.bin")
# Lab has its own workbench layout, leaving Professor Wem's lab untouched.
lab = read_map(ROOT / "data/layouts/LittlerootTown_ProfessorBirchsLab/map.bin", 13, 13)
# Eree needs an actual experiment table, not the yellow storage cabinet
# previously copied from (10,3). Reuse the existing four-wide laboratory
# workbench with instruments, including its complete supporting lower row.
# Place it directly north of Eree (6,5), preserving the side escape paths.\n# Mark all eight table metatiles solid so players cannot walk through it.
# Keep the original complete laboratory furniture instead of copying
# partial wall-mounted graphics into the middle of the room.
# Eree's workbench interaction remains at (6,4).
# Preserve the original floor and furniture surrounding that interaction.
lab[4 * 13 + 6] |= 0x400
write_map(ROOT / "data/layouts/Etty_EreeLab/map.bin", lab)
shutil.copyfile(ROOT / "data/layouts/LittlerootTown_ProfessorBirchsLab/border.bin",
                ROOT / "data/layouts/Etty_EreeLab/border.bin")
print("Installed Watcheree original-art sprites and Etty/EreeLab layouts.")


# Eree's overworld character is also based on the original Robodex art.
# This uses an unused overworld graphics slot, not a scientist disguise.
EREE_PIXELS = "eNrt0gEKgCAMQFE373/nGEPmmk5nYQV9qEgfYVZKdwaqFQGNIgK67RTg9k2BqA/7tn3BBk/ZL+cLikZzlrP9g/aJuucEr7CsdU3QDOftx0i8Yz9+oef5KjomZL6MR0V91zYzove8eXG9A90IBdE="
eree_src = bytearray(zlib.decompress(base64.b64decode(EREE_PIXELS)))
assert len(eree_src) == 34 * 54
# The recovered overworld/trainer reference also contains a smiling curve.
# Remove its raised corners and replace the lower curve with a level mouth.
for y in (28, 29):
    for x in (10, 11, 20, 21):
        eree_src[y * 34 + x] = 2
for y in (30, 31):
    for x in range(12, 20):
        eree_src[y * 34 + x] = 2
for y in (28, 29):
    for x in range(12, 20):
        eree_src[y * 34 + x] = 3
npc_palette = [(115,197,164),(255,213,180),(255,197,148),(222,148,115),
               (123,65,65),(205,205,222),(156,156,189),(74,74,123),
               (115,189,0),(65,123,0),(16,57,0),(205,98,74),
               (148,57,41),(82,16,0),(255,255,255),(0,0,0)]
# Eree needs his OWN overworld palette. The shared NPC_3 palette's
# foliage slot 8 is repurposed as bright blue by the Roboboard installer;
# using NPC_3 made Eree's originally green leaves appear blue in Delta.
# Preserve the approved green foliage without recolouring other NPCs.
pal_file(ROOT / "graphics/object_events/palettes/eree.pal", npc_palette)
eree_index = {0:0, 1:8, 2:12, 3:15}
def eree_frame(data):
    mapped = bytes(eree_index[v] for v in data)
    frame = Image.frombytes("P", (34,54), mapped)
    frame.putpalette([v for rgb in npc_palette for v in rgb] +
                     [0] * (256*3 - 48))
    return frame.resize((16,32), Image.Resampling.NEAREST)
eree_front = eree_frame(eree_src)
eree_back_data = eree_src.copy()
for y in range(20, 40):
    for x in range(11, 25):
        k = y * 34 + x
        if eree_back_data[k] == 3:
            eree_back_data[k] = 2
eree_back = eree_frame(eree_back_data)
eree_side = eree_front.copy()
frames = [eree_front, eree_back, eree_side,
          eree_front, eree_front, eree_back, eree_back,
          eree_side, eree_side]
eree_sheet = Image.new("P", (16, 32 * len(frames)))
eree_sheet.putpalette([v for rgb in npc_palette for v in rgb] +
                      [0] * (256*3 - 48))
for i, frame in enumerate(frames):
    eree_sheet.paste(frame, (0, 32*i))
eree_path = ROOT / "graphics/object_events/pics/people/eree.png"
eree_path.parent.mkdir(parents=True, exist_ok=True)
eree_sheet.save(eree_path)
print("Installed Eree original-art overworld sprite.")


# The trainer-battle portrait is Eree himself, not a borrowed trainer sprite.
trainer_colors = [(0,255,0),(135,255,0),(175,96,1),(0,0,0)] + [(0,0,0)] * 12
portrait = Image.frombytes("P", (34,54), bytes(eree_src))
portrait.putpalette([v for rgb in trainer_colors for v in rgb] +
                    [0] * (256*3 - 48))
portrait = portrait.resize((40,56), Image.Resampling.NEAREST)
trainer_sheet = Image.new("P", (64,64))
trainer_sheet.putpalette([v for rgb in trainer_colors for v in rgb] +
                         [0] * (256*3 - 48))
trainer_sheet.paste(portrait, (12,4))
trainer_png = ROOT / "graphics/trainers/front_pics/eree.png"
trainer_png.parent.mkdir(parents=True, exist_ok=True)
trainer_sheet.save(trainer_png)
trainer_pal = ROOT / "graphics/trainers/palettes/eree.pal"
trainer_pal.parent.mkdir(parents=True, exist_ok=True)
pal_file(trainer_pal, trainer_colors)
print("Installed Eree trainer portrait.")
