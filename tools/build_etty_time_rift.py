#!/usr/bin/env python3
"""Add a blue two-metatile Time Rift to Etty's shared secondary tileset."""
from pathlib import Path
from struct import pack, unpack
from PIL import Image, ImageDraw

ROOT=Path(__file__).resolve().parents[1]
T=ROOT/'data/tilesets/secondary/eternal_desert'
G=ROOT/'data/tilesets/primary/general'
AT=504
METAS=177

def u16(path):
    data=path.read_bytes()
    return list(unpack('<'+'H'*(len(data)//2),data))

def save(path,values):
    path.write_bytes(pack('<'+'H'*len(values),*values))

tiles=T/'tiles.png'
atlas=Image.open(tiles)
assert atlas.size==(128,256)
metas=u16(T/'metatiles.bin')
attr=u16(T/'metatile_attributes.bin')
assert len(attr) in (METAS,METAS+2)
assert len(metas)==len(attr)*8
assert all((v&0x3ff)<512+AT for v in metas[:METAS*8])
p=Image.new('P',(16,32),0)
draw=ImageDraw.Draw(p)
draw.ellipse((1,25,14,30),fill=7,outline=8)
draw.polygon([(2,24),(1,10),(4,5),(7,2),(10,1),(14,5),(14,22),(11,27),(5,28)],fill=8)
draw.polygon([(3,22),(3,11),(6,5),(10,3),(12,6),(12,21),(10,25),(6,26)],fill=10)
draw.polygon([(4,22),(4,12),(7,6),(10,5),(11,8),(11,21),(9,24),(6,25)],fill=8)
draw.line([(5,23),(9,19),(6,16),(10,10),(8,9)],fill=10,width=2)
draw.line([(6,21),(9,18),(6,15),(10,10)],fill=9)
draw.point((7,8),fill=11)
draw.point((10,22),fill=11)
base=u16(G/'metatiles.bin')[8:12]
for row in range(2):
    refs=[]
    for i,(x,y) in enumerate(((0,0),(8,0),(0,8),(8,8))):
        index=AT+row*4+i
        atlas.paste(p.crop((x,y+row*16,x+8,y+row*16+8)),(index%16*8,index//16*8))
        refs.append(9<<12 | (512+index))
    metas[8*(METAS+row):8*(METAS+row)+8]=base+refs
    attr[METAS+row:METAS+row+1]=[0]
atlas.save(tiles,bits=4)
save(T/'metatiles.bin',metas)
save(T/'metatile_attributes.bin',attr)
