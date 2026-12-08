#!/usr/bin/env python3
"""Rebuild the two Eternal Desert maps and their original GBA tile art."""
from pathlib import Path
from random import Random
import math
import struct
from PIL import Image, ImageDraw
from robomon_portal_art import draw_portal

root = Path(__file__).resolve().parents[1]
out = root / 'data/tilesets/secondary/eternal_desert'
out.mkdir(exist_ok=True)
palettes = [
    ('000000','eec481','f4d399','ddb273','cc9760','b67c49','8e603d','523a34','fff0ab','f9df63','edb331','d08f27','9d641f','f5d8aa','ffeb00','e3d969'),
    ('000000','eec481','f4d399','ddb273','cc9760','b67c49','8e603d','523a34','b7ac63','80a653','618440','436840','31513b','a7c96c','e8a064','fff0ab'),
    ('000000','96a66b','abb479','859b60','627853','7c8860','535e49','343c32','d8ccab','b5a581','a08e72','786e59','594e44','eee3be','988267','d2bf93'),
]
petalburg = root / 'data/tilesets/secondary/petalburg'
# All three connected maps use the same tileset. Keep the full Petalburg
# metatiles and raw graphics at their original indices for Etty. This also
# keeps already drawn VRAM tiles valid while the camera crosses a seam.
sand_bank, cactus_bank, gate_bank = 7, 11, 12
for bank,pal in zip((sand_bank,cactus_bank,gate_bank),palettes):
    rgb=[tuple(bytes.fromhex(c)) for c in pal]
    (out/f'{bank:02d}.pal').write_text('JASC-PAL\n0100\n16\n'+'\n'.join(' '.join(map(str,c)) for c in rgb)+'\n')
for bank in (6,8,9,10):
    (out/f'{bank:02d}.pal').write_bytes((petalburg/'palettes'/f'{bank:02d}.pal').read_bytes())
rng = Random(512)
tiles=[]
lookup={}
def read_words(path):
    return [w for w, in struct.iter_unpack('<H',path.read_bytes())]
metas=read_words(petalburg/'metatiles.bin')
attributes=read_words(petalburg/'metatile_attributes.bin')
original=Image.open(petalburg/'tiles.png')
assert original.width==128
original_count=(original.width//8)*(original.height//8)
# Petalburg's highest legacy graphics reference is local tile 307.
# Allocate desert assets after local tile 320, beyond all legacy references.
first_custom_tile=320
assert max((w&0x3ff)-512 for w in metas) < first_custom_tile
assert len(metas) == 8*len(attributes)

def tile(bytes_):
    if bytes_ not in lookup:
        lookup[bytes_]=len(tiles)
        tiles.append(bytes_)
    return lookup[bytes_]+512+first_custom_tile

transparent=tile(bytes(64))

def block(pic,bank=sand_bank,attr=0,overlay=None):
    def layer(img,palette):
        quads=[img.crop((x,y,x+8,y+8)).tobytes() for x,y in [(0,0),(8,0),(0,8),(8,8)]]
        return [tile(q)|(palette<<12) for q in quads]
    metas.extend(layer(pic,bank)+(layer(*overlay) if overlay else [transparent]*4))
    attributes.append(attr)
    return 511+len(attributes)

def ground(base=1, n=22):
    pic=Image.new('P',(16,16),base)
    draw=ImageDraw.Draw(pic)
    light, dark = base+1, base+2
    for i in range(n):
        x,y=rng.randrange(16),rng.randrange(16)
        draw.point((x,y),fill=rng.choice([light,dark]))
        if i%4==0 and x<14: draw.point((x+1,y),fill=light)
    return pic

variants=[block(ground()) for _ in range(8)]
tracks=[]
for n in range(7):
    p=ground()
    d=ImageDraw.Draw(p)
    for j in range(3):
        y=(n*4+j*5)%17
        for x in range(16):
            yy=y+math.floor(1.2*math.sin((x+n)/4))
            if 0<yy<15:
                d.point((x,yy),fill=3)
                if x%4!=1:d.point((x,yy+1),fill=2)
    tracks.append(block(p,attr=6))

p=ground()
d=ImageDraw.Draw(p)
d.ellipse((1,11,14,15),fill=4)
d.line((8,13,8,3),fill=12,width=5)
d.line((4,9,8,9),fill=12,width=3)
d.line((3,8,3,5),fill=12,width=3)
d.line((9,10,13,10),fill=12,width=3)
d.line((13,9,13,6),fill=12,width=3)
d.line((8,11,8,2),fill=10,width=3)
d.line((7,10,7,3),fill=13)
d.line((4,5,4,8),fill=9)
d.line((4,8,6,8),fill=10)
d.line((12,6,12,9),fill=9)
d.line((11,9,12,9),fill=10)
d.point((8,6),fill=11)
d.point((7,9),fill=11)
cactus=block(p,cactus_bank)

p=ground(); d=ImageDraw.Draw(p)
d.ellipse((2,9,14,14),fill=4)
d.polygon([(2,10),(4,6),(8,3),(12,5),(14,10),(9,12)],fill=6)
d.polygon([(3,9),(6,5),(9,4),(11,5),(8,7)],fill=5)
d.line((9,9,12,9),fill=7)
rock=block(p)

p=ground(); d=ImageDraw.Draw(p)
d.arc((1,3,14,13),10,352,fill=6,width=1)
d.arc((3,4,12,11),-80,240,fill=11,width=1)
d.point((8,8),fill=8)
swirl=block(p)
p=ground(); d=ImageDraw.Draw(p)
d.ellipse((1,1,14,14),fill=6,outline=8)
d.arc((2,2,13,13),15,341,fill=10,width=2)
d.arc((4,4,11,11),-80,250,fill=8,width=2)
storm=block(p)
gate_grass=[block(ground(),gate_bank) for _ in range(4)]

def paving(seed):
    p=Image.new('P',(16,16),9); d=ImageDraw.Draw(p)
    for y in [0,8]:
        off=(seed+y)%7
        d.line((0,y,15,y),fill=11)
        d.line((off,y,off,y+7),fill=11)
        d.line((off+8,y,off+8,y+7),fill=11)
        d.line((0,y+1,15,y+1),fill=8)
    return p
road=[block(paving(q),gate_bank) for q in range(3)]
p=Image.new('P',(16,16),12);d=ImageDraw.Draw(p)
for y in range(0,16,5):
    d.rectangle((0,y,15,y+3),fill=10)
    d.line((0,y,15,y),fill=8)
    for x in range((y%3)*2,16,8):d.line((x,y+1,x,y+4),fill=11)
wall=block(p,gate_bank)
arch=[]
for k in range(3):
    p=paving(1);d=ImageDraw.Draw(p)
    if k==1:
        d.rectangle((0,0,15,4),fill=12);d.line((0,4,15,4),fill=8)
    else:
        x=0 if k==0 else 15
        d.rectangle((min(x,x+ (5 if k==0 else -5)),0,max(x,x+(5 if k==0 else -5)),15),fill=12)
        d.line((x+(5 if k==0 else -5),0,x+(5 if k==0 else -5),15),fill=10)
    arch.append(block(p,gate_bank))

p=paving(2);d=ImageDraw.Draw(p);d.line((0,13,7,4,15,13),fill=12,width=3);d.line((0,14,7,5,15,14),fill=8)
arrow=block(p,gate_bank)

# Use the same upright, four-mark artwork as the other realm portals.
# Keep the sand bank so both links use the same yellow body and gold marks.
desert_portal=block(draw_portal(ground(),14,15),sand_bank)
gate_portal=block(paving(2),gate_bank,overlay=(draw_portal(Image.new('P',(16,16)),14,15),sand_bank))

encode=lambda values:struct.pack('<'+'H'*len(values),*values)
def save_map(name,rows,border):
    p=root/'data/layouts'/name;p.mkdir(exist_ok=True)
    (p/'map.bin').write_bytes(encode(sum(rows,[])))
    (p/'border.bin').write_bytes(encode(border))
def mk(m,solid=False):return 0x3000|m|(0xc00 if solid else 0)

# Open sand on an 80x52 map: cactus patches break the horizon without
# turning the desert into a maze. The safe southern pass leads north.
width,height=80,52
desert=[]
for y in range(height):
    row=[]
    for x in range(width):
        dense=(4<(x+3*(y//8))%19<13 and 2<y%9<7) or (x+2*y)%26<5
        base=rng.choice(tracks if dense and 17<y<46 else variants)
        solid=False
        if 1<x<width-2 and 1<y<height-2 and not(36<=x<=44):
            if rng.random() < (.035 if y%9<6 else .065):base,solid=cactus,True
            elif rng.random() < .014:base,solid=rock,True
        row.append(mk(base,solid))
    desert.append(row)
desert[13][40]=mk(swirl,True)
desert[49][40]=mk(desert_portal,True)
# Rocks along the rest of the lip signal where the walkable trail ends.
for x in range(width):
    desert[-1][x]=mk(rock,True)
save_map('EternalDesert',desert,[mk(q) for q in variants[:4]])

# North Gate: a single-tile passage blocks the approach until the guard moves.
width,height=31,21
gate=[[mk(rng.choice(gate_grass)) for _ in range(width)] for _ in range(height)]
for y in range(height):
    for x in range(13,18):
        gate[y][x]=mk(road[(x+y)%3])
for x in range(width):
    for y in [8,9,10]:
        gate[y][x]=mk(wall,True)
for x in (14,15,16):
    gate[9][x]=mk(arch[x-14],x!=15)
    gate[8][x]=mk(arch[x-14])
    gate[10][x]=mk(arch[x-14],x!=15)
for y in range(12,21):
    for x in (0,width-1):gate[y][x]=mk(wall,True)
gate[4][15]=mk(gate_portal,True)
gate[5][15]=mk(road[0])
# The entry road is grass and native paving on the Etty side of the seam.
# Use primary General tree pairs for a readable outside boundary, rather
# than leaving an invisible wall or rendering desert tiles in Petalburg.
for y in range(14,21):
    for x in range(width):
        gate[y][x]=0x3201 if x in range(13,18) else 0x3001
for x in range(width):
    if x==14:
        # x15 cuts the tree pair in half at the Etty footpath.
        gate[19][x]=0x3001
        gate[20][x]=0x3c01
    elif x!=15:
        gate[19][x]=0x05D4+x%2
        gate[20][x]=0x05E4+x%2
    gate[0][x]=mk(wall,True)
# The A-facing guard and arch remain at (15,10); an unbroken wooden wall
# across rows 8..10 leaves no alternate route around them.
save_map('EttyNorthGate',gate,[mk(wall,True)]*4)

atlas=Image.new('P',(128,256))
atlas.putpalette([v for c in palettes[0] for v in bytes.fromhex(c)]+[0]*720)
atlas.paste(original,(0,0))
for i,t in enumerate(tiles, first_custom_tile):
    atlas.paste(Image.frombytes('P',(8,8),t),(i%16*8,i//16*8))
atlas.save(out/'tiles.png')
(out/'metatiles.bin').write_bytes(encode(metas))
(out/'metatile_attributes.bin').write_bytes(encode(attributes))
print('Swirl/Storm metatiles:',swirl,storm,'tiles:',len(tiles))
assert len(tiles)+first_custom_tile<=512 and len(attributes)<=512
