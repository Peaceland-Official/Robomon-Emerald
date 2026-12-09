#!/usr/bin/env python3
"""Build the Ten Forces circle and the charm icon from the original artwork."""
import argparse
from pathlib import Path
import struct
from PIL import Image, ImageFilter
from build_force_species_art import cutout, scaled, palette, indexed, write_pal, save_png

ROOT=Path(__file__).resolve().parents[1]
# Light and Death bookend the circle; Nature is to the upper right.
# Align on 8px boundaries so each tile uses just one 16-color palette.
PLACEMENT=((104,0),(144,8),(176,24),(192,56),(168,72),
           (128,80),(80,80),(40,72),(16,48),(40,16))
BANK=(0,1,2,3,4,5,0,1,2,6)
W,H=15,10
ATLAS=ROOT/'data/tilesets/secondary/force_finale'
MAP=ROOT/'data/layouts/ForceFinale'
ITEMS=ROOT/'graphics/robomon/item_icons'

def words(path, values):
    path.write_bytes(struct.pack('<'+'H'*len(values),*values))

def build_circle(originals):
    atlas=Image.new('P',(128,256),0)
    tiles={}
    # Use index 15 as black on the bottom layer (index zero is transparent).
    floor=Image.new('P',(8,8),15)
    overlay={}
    alt=Image.new('P',(8,8),0)
    ATLAS.mkdir(exist_ok=True,parents=True)
    MAP.mkdir(exist_ok=True,parents=True)
    def encode(tile,bank):
        key=tile.tobytes()
        if key not in tiles:
            i=len(tiles)
            assert i<512
            tiles[key]=i
            atlas.paste(tile,(i%16*8,i//16*8))
        return (bank<<12)|(512+tiles[key])
    base=encode(floor,6)
    blank=encode(alt,6)
    drawings=[]
    bank_colors=[[] for _ in range(7)]
    for i,bank in enumerate(BANK):
        [original]=(originals/f'{i+1:02d}').glob('*.png')
        art=scaled(cutout(original),29)
        drawings.append(art)
        for color in palette(art):
            if color not in bank_colors[bank] and len(bank_colors[bank])<14:
                bank_colors[bank].append(color)
    for bank,pal in enumerate(bank_colors):
        pal += [(0,0,0)]*(14-len(pal))+[(96,85,115) if bank!=6 else (126,116,140),(0,0,0)]
        write_pal(ATLAS/f'circle_{bank:02d}.pal',pal)
    for i,(x,y) in enumerate(PLACEMENT):
        art=drawings[i]
        pal=bank_colors[BANK[i]][:14]
        art_indexed=indexed(art,pal)
        placed=Image.new('P',(32,32),0)
        placed.paste(art_indexed,((32-art.width)//2,(32-art.height)//2))
        mask=Image.frombytes('L',placed.size,bytes(255 if v else 0 for v in placed.tobytes()))
        glow=mask.filter(ImageFilter.MaxFilter(3))
        backing=Image.new('P',(32,32),0)
        backing.paste(14, (0,0,32,32), glow)
        backing.paste(placed, (0,0), mask)
        for dy in range(0,32,8):
            for dx in range(0,32,8):
                tile=backing.crop((dx,dy,dx+8,dy+8))
                if tile.getbbox():
                    at=(x+dx,y+dy)
                    assert at not in overlay, (i,at)
                    overlay[at]=encode(tile,6+BANK[i])
    ids={}
    metas=[]
    attrs=[]
    grid=[]
    for y in range(H):
        for x in range(W):
            ts=tuple(overlay.get((x*16+dx,y*16+dy),blank) for dx,dy in ((0,0),(8,0),(0,8),(8,8)))
            if ts not in ids:
                ids[ts]=len(attrs)
                metas.extend([base]*4+list(ts))
                attrs.append(0)
            grid.append(0x3000|0xC00|(512+ids[ts]))
    assert len(overlay)>85
    assert ids[(blank,)*4]==0
    grid[4*W+7]&=~0xC00
    palette_black=[(0,0,0)]*16
    save_png(atlas.crop((0,0,128,8*((len(tiles)+15)//16))),ATLAS/'tiles.png',palette_black)
    words(ATLAS/'metatiles.bin',metas)
    words(ATLAS/'metatile_attributes.bin',attrs)
    words(MAP/'map.bin',grid)
    words(MAP/'border.bin',[0x3E00]*4)
    print(len(tiles),'tiles and',len(attrs),'metatiles in the Force circle')

def build_item(path):
    art=scaled(cutout(path),23)
    pal=palette(art)
    icon=Image.new('P',(24,24))
    icon.paste(indexed(art,pal),((24-art.width)//2,(24-art.height)//2))
    save_png(icon,ITEMS/'shiny_charm.png',pal)
    write_pal(ITEMS/'shiny_charm.pal',pal)

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--originals',type=Path,required=True)
    ap.add_argument('--charm',type=Path,required=True)
    args=ap.parse_args()
    build_circle(args.originals)
    build_item(args.charm)
