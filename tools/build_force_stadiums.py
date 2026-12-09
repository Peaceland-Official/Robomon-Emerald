#!/usr/bin/env python3
"""Build the Force stadiums from reusable 16x16 GBA terrain tiles."""
from pathlib import Path
from PIL import Image, ImageDraw
from build_force_species_art import cutout, scaled, palette, indexed, padded, write_pal
import argparse, json, random, struct

ROOT=Path(__file__).resolve().parents[1]
STAGES=('Light','Darkness','Nature','Technology','Chaos','Peace','Creation','Destruction','Life','Death')
# Stone, floor variation, rim, motif surface, original portal body/accent.
THEMES=(
    ('5c5135','685a3c','ae8c42','dcb566','f3e6a1','ffe000'),
    ('251831','2b1c3b','654488','9a69bf','aa18ed','e893ff'),
    ('253c29','2c4833','597349','88a460','7e4219','dc9e56'),
    ('14252d','192e38','347683','56a2ab','213632','42f45a'),
    ('4b2025','5c2628','9c4542','dc735a','db2417','ffbd63'),
    ('1d3740','25454d','45868c','82afb0','2ef5e8','d6fff3'),
    ('343431','3f3f3b','858584','aaa7a0','8f8781','f1efe5'),
    ('3c262e','4b2d39','8e465e','b47684','bc14ad','ff97fa'),
    ('294324','345126','618343','9fb75c','63df25','f1fa95'),
    ('27232d','332e38','686171','a9a2ab','161019','d6ccd4'),
)
WIDTH,HEIGHT=17,13
CENTER=WIDTH//2
NODE=(CENTER,3)
EXIT=(CENTER,HEIGHT-1)
ENTRY=(CENTER,HEIGHT-2)
def savewords(path,words):
    path.write_bytes(struct.pack('<'+'H'*len(words),*words))

def rgb(hex_):
    return tuple(bytes.fromhex(hex_))

def blend(a,b,weight):
    return tuple(round(x*(1-weight)+y*weight) for x,y in zip(a,b))

def make_palette(theme):
    fl,fl2,rim,mark,portal,pa=map(rgb,theme)
    return [(0,0,0),fl,fl2,blend(fl,(0,0,0),0.24),
            blend(rim,(0,0,0),0.44),rim,blend(rim,mark,0.6),blend(fl,(0,0,0),0.47),
            blend(mark,(5,4,8),0.58),mark,blend(mark,(255,255,255),0.40),(15,11,18),
            portal,blend(portal,(8,3,12),0.60),pa,blend(pa,(255,255,255),0.58)]

# These are tile placements, not paths traced from raster sketches.
# Repeated motifs retain each stadium's landmarks and keep the center lane clear.
MOTIFS=(
    ((3,3,'slab'),(13,4,'slab'),(4,6,'spark'),(3,9,'spire'),(13,9,'slab'),(11,10,'lamp')),
    ((3,3,'spire'),(5,3,'spire'),(12,4,'hook'),(14,3,'spire'),(3,8,'spire'),(5,9,'spire'),(13,8,'crystal')),
    ((3,3,'bush'),(13,3,'bush'),(3,7,'tree'),(13,8,'tree'),(5,10,'root'),(11,10,'root')),
    ((3,3,'one'),(13,3,'zero'),(3,8,'zero'),(13,7,'one'),(5,10,'one'),(13,10,'zero')),
    ((3,3,'vent'),(13,3,'horn'),(3,7,'horn'),(4,8,'horn'),(12,9,'horn'),(13,9,'horn')),
    ((3,3,'tree'),(13,4,'crystal'),(12,5,'crystal'),(3,8,'crystal'),(12,9,'crystal')),
    ((3,3,'house'),(13,3,'house'),(3,6,'house'),(13,6,'house'),(3,9,'house'),(13,9,'house')),
    ((3,3,'ruin'),(13,4,'hook'),(3,8,'slab'),(13,8,'ruin'),(5,10,'rubble'),(14,10,'rubble')),
    ((3,3,'tree'),(13,3,'bush'),(3,7,'bush'),(13,7,'tree'),(4,10,'flower'),(11,9,'flower')),
    ((3,4,'rubble'),(13,3,'bone'),(13,6,'skull'),(3,7,'horn'),(4,9,'bone'),(13,10,'bone')),
)

def terrain(tile, index, variant):
    d=ImageDraw.Draw(tile)
    stroke=d.line
    fill=d.rectangle
    poly=d.polygon
    if index==3:  # Circuit flooring
        stroke([(0,4),(5,4),(8,7),(15,7)],fill=3)
        stroke([(3,0),(3,3),(5,5)],fill=8)
        fill((10,10,11,11),fill=2)
    elif index in (2,8):  # Small tufts and pebbles
        for x,y in ((2,4),(10,8),(6,13)):
            x=(x+variant*3)%14
            stroke([(x,y),(x+1,y+1),(x+2,y-1)],fill=2)
            d.point((x+1,y+2),fill=3)
    elif index in (1,4,7,9):
        x=2+3*variant
        stroke([(x,5),(x+2,6),(x+2,9),(x+5,12)],fill=3)
        d.point((x+5,11),fill=2)
        if index==4 and variant==2: d.point((x+2,8),fill=8)
    else:
        stroke([(0,7),(7,7),(7,0)],fill=3)
        stroke([(0,15),(12,15),(12,8)],fill=3)
        stroke([(1,8),(5,8)],fill=2)
        d.point((10,4),fill=2)

def prop(tile, kind, half=0):
    d=ImageDraw.Draw(tile)
    r=d.rectangle
    l=d.line
    p=d.polygon
    e=d.ellipse
    if kind in ('spire','crystal','horn','hook'):
        pts={'spire':[(2,13),(5,8),(6,3),(8,6),(9,1),(13,10),(14,13)],
             'crystal':[(3,12),(5,5),(9,1),(13,6),(12,12),(8,14)],
             'horn':[(1,13),(4,9),(5,2),(8,9),(11,7),(13,2),(14,13)],
             'hook':[(2,13),(7,10),(9,6),(7,4),(5,5),(6,2),(11,2),(14,5),(12,11),(8,14)]}[kind]
        p([(2,14),(5,11),(13,11),(15,14),(12,15),(4,15)],fill=7)
        p(pts, fill=8, outline=4)
        l(pts[:3],fill=9)
        p([(7,12),(9,4),(11,9),(10,12)],fill=5)
        l([(8,10),(9,7)],fill=10)
    elif kind in ('bush','tree','root','flower'):
        e((1,12,14,15),fill=7)
        if kind in ('tree','root'):
            p([(5,14),(7,6),(9,6),(11,14),(8,12),(6,14)],fill=4)
            l([(7,13),(8,8)],fill=6)
        if kind in ('tree','bush'):
            y=1 if kind=='tree' else 5
            p([(1,y+5),(3,y+2),(5,y+2),(7,y),(11,y+1),(12,y+3),(14,y+5),(13,y+8),(4,y+9),(2,y+8)],fill=5,outline=4)
            l([(3,y+5),(5,y+3),(8,y+3),(9,y+1)],fill=9)
            l([(5,y+7),(9,y+7),(11,y+5)],fill=6)
        if kind=='flower':
            l([(7,13),(8,6)],fill=5)
            p([(4,12),(3,9),(7,10)],fill=9)
            for x,y in ((8,3),(5,6),(11,6),(8,8)):
                r((x-1,y-1,x+1,y+1),fill=10)
            r((7,5,9,7),fill=14)
    elif kind in ('slab','ruin','rubble','house'):
        if kind=='house':
            r((3,9,12,14),fill=8,outline=4)
            p([(1,9),(6,3),(11,3),(14,9),(12,10),(2,10)],fill=5,outline=4)
            l([(3,8),(7,4),(10,4)],fill=10)
            r((7,10,9,14),fill=11); d.point((8,12),fill=14)
        elif kind=='rubble':
            for x,y in ((4,10),(10,7),(11,12)):
                p([(x-2,y),(x,y-2),(x+2,y),(x+1,y+1),(x-2,y+1)],fill=5)
                d.point((x,y-1),fill=10)
        else:
            shape=[(1,12),(3,6),(10,4),(14,5),(13,12),(10,14),(3,14)]
            p(shape,fill=8,outline=4)
            p(shape[:5]+[(9,11),(2,11)],fill=5,outline=4)
            l([(3,8),(4,7),(10,5),(12,6)],fill=9)
            l([(7,7),(8,8),(10,8),(11,10)],fill=8)
            if kind=='ruin': r((5,9,6,12),fill=11)
    elif kind in ('zero','one','vent','skull','bone'):
        if kind in ('zero','one','vent'):
            r((2,3,13,13),fill=4,outline=8)
            r((3,4,12,11),fill=11,outline=5)
            if kind=='zero':
                r((6,5,9,10),outline=14)
                d.point((7,5),fill=15)
            elif kind=='one':
                l([(6,7),(8,5),(8,10)],fill=14)
                l([(6,10),(10,10)],fill=14)
            else:
                for x,y in ((5,6),(9,6),(6,9)):
                    l([(x,y),(x+1,y)],fill=9)
        elif kind=='bone':
            l([(4,11),(11,5)],fill=4,width=5)
            l([(4,11),(11,5)],fill=9,width=2)
            e((2,9,5,13),fill=10,outline=8)
            e((10,3,13,7),fill=10,outline=8)
        else:
            p([(2,6),(4,3),(10,2),(13,5),(13,9),(10,11),(10,14),(5,14),(5,11),(2,9)],fill=9,outline=4)
            l([(4,5),(5,4),(9,3)],fill=10)
            r((4,7,6,9),fill=11);r((9,7,11,9),fill=11)
            l([(7,12),(7,14)],fill=8)
    elif kind in ('spark','lamp'):
        if kind=='lamp':
            r((3,12,12,14),fill=4)
            r((6,6,9,12),fill=5)
        p([(8,2),(9,5),(12,6),(9,7),(8,11),(7,7),(4,6),(7,5)],fill=14)
        d.point((8,6),fill=15)

def build(index,stage,original):
    pal=make_palette(THEMES[index])
    img=Image.new('P',(WIDTH*16,HEIGHT*16),1)
    im_palette=[channel for pixel in pal for channel in pixel]
    img.putpalette(im_palette+[0]*(768-len(im_palette)))
    def tile(kind,x,y):
        t=Image.new('P',(16,16),1)
        t.putpalette(img.getpalette())
        d=ImageDraw.Draw(t)
        stone=kind in ('wall','pillar','edge')
        terrain(t,index,0 if kind!='field' else (x+2*y+x*y)%4)
        if stone:
            d.rectangle((0,0,15,15),fill=7)
            d.rectangle((1,1,14,13),fill=4)
            d.line((1,1,14,1),fill=6)
            d.line((2,12,13,12),fill=5)
            d.line((0,14,15,14),fill=11)
            if kind=='pillar':
                d.rectangle((4,2,11,11),fill=5,outline=8)
                d.line((5,3,5,10),fill=6)
                d.rectangle((6,4,9,8),fill=12,outline=8)
                d.point((7,5),fill=14)
        if kind=='lane':
            d.rectangle((0,0,15,15),fill=2)
            if x==7 or x==9:
                b=0 if x==7 else 15
                d.line((b,0,b,15),fill=4)
                b=1 if x==7 else 14
                d.line((b,0,b,15),fill=6)
            d.line((2,15,13,15),fill=1)
            if x==8 and y%2==0:
                d.polygon([(8,5),(10,8),(8,11),(6,8)],fill=5)
        if kind=='seats':
            d.rectangle((0,1,15,13),fill=7)
            d.rectangle((1,2,14,6),fill=5,outline=4)
            d.rectangle((2,8,13,12),fill=8,outline=4)
            d.line((2,2,13,2),fill=6)
            d.line((3,8,12,8),fill=5)
        img.paste(t,(x*16,y*16))
    # Reusable wall, ring bleacher, floor, and runner metatiles.
    for y in range(HEIGHT):
        for x in range(WIDTH):
            rim=x in (0,WIDTH-1) or y in (0,HEIGHT-1)
            kind=('pillar' if (x+y)%3==0 else 'wall') if rim else 'seats' if ((y==1 or y==11) and 2<=x<=14 and not 6<=x<=10) else 'lane' if 7<=x<=9 and y>=4 else 'field'
            tile(kind,x,y)
    prop_positions={(x,y) for x,y,kind in MOTIFS[index] if kind not in ('spark','root','rubble','flower','zero','one')}
    for x,y,kind in MOTIFS[index]:
        t=img.crop((x*16,y*16,x*16+16,y*16+16))
        prop(t,kind)
        img.paste(t,(x*16,y*16))
    # Show the artist's actual unshaded Force at the encounter point;
    # the separate south portal still returns the player to the hub.
    d=ImageDraw.Draw(img)
    cx=CENTER*16+8
    d.ellipse((cx-23,49,cx+23,63),fill=7,outline=4)
    d.ellipse((cx-19,49,cx+19,60),fill=5,outline=6)
    d.ellipse((cx-15,51,cx+15,57),fill=4)
    original=scaled(cutout(original),50)
    force_palette=palette(original)
    force=indexed(original,force_palette)
    overlay=Image.new('P',img.size,0)
    overlay.paste(force,(cx-force.width//2,61-force.height))
    d.rectangle((cx-8,191,cx+7,207),fill=4,outline=6)
    d.polygon([(cx-4,196),(cx+3,196),(cx+6,200),(cx+6,204),(cx-7,204),(cx-7,200)],fill=13,outline=14)
    d.line((cx-4,201,cx+3,201),fill=15)

    where=ROOT/'data/tilesets/secondary'/f'force_{stage.lower()}'
    where.mkdir(parents=True,exist_ok=True)
    (where/'arena.pal').write_text('JASC-PAL\n0100\n16\n'+'\n'.join(' '.join(map(str,c)) for c in pal)+'\n')
    write_pal(where/'encounter.pal',force_palette)
    atlas=Image.new('P',(128,256))
    atlas.putpalette(img.getpalette())
    coords=((0,0),(8,0),(0,8),(8,8))
    tile_codes={bytes(64):0}; metatile_codes={}; metatiles=[]; attrs=[]; map_tiles=[]
    def encode(tile,bank):
        key=tile.tobytes()
        if key not in tile_codes:
            i=len(tile_codes)
            assert i<512,(stage,i)
            tile_codes[key]=i
            atlas.paste(tile,(i%16*8,i//16*8))
        return (bank<<12)|(512+tile_codes[key])
    for y in range(HEIGHT):
        for x in range(WIDTH):
            positions=[(x*16+dx,y*16+dy,x*16+dx+8,y*16+dy+8) for dx,dy in coords]
            bg=[encode(img.crop(box),6) for box in positions]
            fg=[encode(overlay.crop(box),7) for box in positions]
            combo=tuple(bg+fg)
            if combo not in metatile_codes:
                metatile_codes[combo]=len(attrs)
                metatiles.extend(combo)
                attrs.append(0)
            solid=(x in (0,WIDTH-1) or y in (0,HEIGHT-1) or (x,y)==NODE or (x,y) in prop_positions
                   or (y in (1,11) and x in (2,3,4,5,11,12,13,14)))
            map_tiles.append(0x3000|(0x0c00 if solid else 0)|512|metatile_codes[combo])
    atlas.crop((0,0,128,max(8,8*((len(tile_codes)+15)//16)))).save(where/'tiles.png',bits=4)
    savewords(where/'metatiles.bin',metatiles)
    savewords(where/'metatile_attributes.bin',attrs)
    layout=ROOT/'data/layouts'/f'Force{stage}Stadium'
    layout.mkdir(parents=True,exist_ok=True)
    savewords(layout/'map.bin',map_tiles)
    savewords(layout/'border.bin',[map_tiles[0]]*4)
    print(stage,len(tile_codes),'8x8 tiles',len(attrs),'metatiles')
    composite=img.convert('RGB')
    overlay.putpalette([c for rgb in padded(force_palette) for c in rgb])
    composite.paste(overlay.convert('RGB'),mask=overlay.point(lambda i: 255 if i else 0).convert('L'))
    return composite

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--originals',type=Path,required=True,help='Original base Force PNGs in numbered 01–10 folders')
    parser.add_argument('--preview',type=Path)
    args=parser.parse_args()
    stages=[]
    for index,stage in enumerate(STAGES):
        [original]=(args.originals/f'{index+1:02d}').glob('*.png')
        stages.append(build(index,stage,original))
    if args.preview:
        w,h=WIDTH*16,HEIGHT*16
        contact=Image.new('RGB',(w*5,h*2))
        for i,im in enumerate(stages):contact.paste(im.convert('RGB'),(i%5*w,i//5*h))
        contact.save(args.preview)
