#!/usr/bin/env python3
"""Rebuild the native Force stadium maps from the user's numbered PNGs."""
from pathlib import Path
from PIL import Image, ImageDraw
import argparse, json, random, struct
import numpy as np
from scipy import ndimage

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
TRANSPARENT_TILE=(6<<12)|512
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

def artwork(path,canvas,index,pal):
    # Isolate connected hand-drawn marks and retain their orientation and
    # relative position. Flood-fill enclosed spaces to add pixel-art color
    # without altering the silhouettes supplied by the author.
    source=np.array(Image.open(path).convert('RGB').resize((256,256),Image.Resampling.LANCZOS))
    black=source.min(axis=2)<160
    labels,_=ndimage.label(black,structure=np.ones((3,3)))
    zones=ndimage.find_objects(labels)
    centered=[]
    for j,s in enumerate(zones,1):
        if s is None: continue
        count=int((labels[s]==j).sum())
        cx=(s[1].start+s[1].stop)/2
        if 90<cx<152 and s[0].start<28 and s[0].stop-s[0].start>35:
            centered.append((count,j,s))
    assert centered, f'No original portal in {path}'
    _,p_id,portal=max(centered)
    for j,s in enumerate(zones,1):
        if s is None or j==p_id:continue
        outline=(labels[s]==j)
        count=outline.sum()
        if count<38: continue
        # Preserve internal markings (Technology digits, Chaos's face,
        # Creation's doors and Death's eye sockets) enclosed by this mark.
        enclosed=ndimage.binary_fill_holes(outline)
        mark=np.zeros(outline.shape,dtype=np.uint8)
        mark[enclosed]=9
        mark[black[s] & enclosed]=8
        mark[outline]=8
        if index==3:
            mark[:]=0
            mark[outline]=10
        w=s[1].stop-s[1].start
        h=s[0].stop-s[0].start
        scale=0.61
        dest=(max(3,round(w*scale)),max(3,round(h*scale)))
        mask_img=Image.fromarray(mark,'P').resize(dest,Image.Resampling.NEAREST)
        mid_x=(s[1].start+s[1].stop)/2
        mid_y=(s[0].start+s[0].stop)/2
        x=round(22+mid_x*0.89-dest[0]/2)
        y=round(21+mid_y*0.63-dest[1]/2)
        # Keep the reach point and center walking lane comfortably readable.
        if x<CENTER*16+21 and x+dest[0]>(CENTER-1)*16+6:
            x = min(x,(CENTER-1)*16+4-dest[0]) if mid_x<128 else max(x,(CENTER+1)*16+5)
        mask_img.putpalette(canvas.getpalette())
        coverage=Image.fromarray((np.asarray(mask_img)!=0).astype(np.uint8)*255,'L')
        canvas.paste(mask_img,(x,y),coverage)

    # Convert the actual oval/marks, rather than replacing all ten portals
    # with a recolored common sprite. Lowest palette values form outlines.
    src=source[portal]
    mask=ndimage.binary_fill_holes(labels[portal]==p_id)
    mark=np.zeros(mask.shape,dtype=np.uint8)
    raw=np.int32(src)
    candidates=np.int32([pal[i] for i in (11,12,13,14,15)])
    closest=np.argmin(((raw[:,:,None,:]-candidates[None,None,:,:])**2).sum(axis=3),axis=2)
    mark[mask]=np.array([11,12,13,14,15],dtype=np.uint8)[closest[mask]]
    # Restrict expression width/height to the originally tall slim ovals.
    ratio=(portal[1].stop-portal[1].start)/(portal[0].stop-portal[0].start)
    portal_size=(max(10,min(21,round(45*ratio))),39)
    portal_img=Image.fromarray(mark,'P').resize(portal_size,Image.Resampling.NEAREST)
    x=CENTER*16+8-portal_size[0]//2
    y=20
    d=ImageDraw.Draw(canvas)
    d.ellipse((CENTER*16-8,55,CENTER*16+23,66),fill=7,outline=5)
    d.ellipse((CENTER*16-2,57,CENTER*16+17,63),fill=6)
    portal_img.putpalette(canvas.getpalette())
    coverage=Image.fromarray((np.asarray(portal_img)!=0).astype(np.uint8)*255,'L')
    canvas.paste(portal_img,(x,y),coverage)

def build(index,stage,source):
    pal=make_palette(THEMES[index])
    rng=random.Random(3421+index)
    img=Image.new('P',(WIDTH*16,HEIGHT*16),1)
    im_palette=[channel for pixel in pal for channel in pixel]
    img.putpalette(im_palette+[0]*(768-len(im_palette)))
    draw=ImageDraw.Draw(img)
    # Repeat a few small stone patterns. Keep final atlas inside GBA limits.
    patches=[]
    for k in range(4):
        patch=Image.new('P',(16,16),1);pd=ImageDraw.Draw(patch)
        for i in range(8):
            x,y=rng.randrange(16),rng.randrange(16)
            pd.point((x,y),fill=2)
            if i%3==0 and x<15:pd.point((x+1,y),fill=2)
        pd.line((0,15,15,15),fill=3)
        patches.append(patch)
    for y in range(HEIGHT):
        for x in range(WIDTH):
            img.paste(patches[(x+3*y+(x*y)%7)%4],(x*16,y*16))
    # Decorative architecture: sub-tile border relief evokes a stadium
    # courtyard without breaking the paths up to the Force or back home.
    draw.rectangle((0,0,271,207),outline=7,width=7)
    draw.rectangle((7,7,264,200),outline=5,width=2)
    draw.rectangle((10,10,261,197),outline=4,width=2)
    draw.rectangle((14,14,257,193),outline=6,width=1)
    for y in (1,4,7,10):
        for x in (0,WIDTH-1):
            px,py=x*16,y*16
            draw.rectangle((px+4,py+2,px+11,py+13),fill=4,outline=5)
            draw.line((px+6,py+3,px+6,py+12),fill=6)
    for x in range(3,WIDTH-2,3):
        draw.line((x*16+1,8,x*16+14,8),fill=6)
        draw.line((x*16+1,199,x*16+14,199),fill=6)
    # Subtle center runner, with an unobstructed route of at least three tiles.
    draw.line((111,68,111,184),fill=4)
    draw.line((160,68,160,184),fill=4)
    for y in range(74,181,14):
        draw.line((113,y,116,y+3,113,y+6),fill=5)
        draw.line((158,y,155,y+3,158,y+6),fill=5)
    artwork(source,img,index,pal)
    # A doorway back to the hub is distinct from the original challenge oval.
    cx=WIDTH*8
    draw.rectangle((cx-8,190,cx+8,205),fill=4,outline=5)
    draw.ellipse((cx-6,191,cx+6,205),fill=7,outline=14,width=2)
    draw.ellipse((cx-3,194,cx+3,202),fill=13,outline=5)
    draw.point((cx,198),fill=15)

    where=ROOT/'data/tilesets/secondary'/f'force_{stage.lower()}'
    where.mkdir(parents=True,exist_ok=True)
    (where/'arena.pal').write_text('JASC-PAL\n0100\n16\n'+'\n'.join(' '.join(map(str,c)) for c in pal)+'\n')
    atlas=Image.new('P',(128,256))
    atlas.putpalette(img.getpalette())
    coords=((0,0),(8,0),(0,8),(8,8))
    tile_codes={bytes(64):0}; metatile_codes={}; metatiles=[]; attrs=[]; map_tiles=[]
    for y in range(HEIGHT):
        for x in range(WIDTH):
            combo=[]
            for dx,dy in coords:
                xx,yy=x*16+dx,y*16+dy
                tile=img.crop((xx,yy,xx+8,yy+8))
                key=tile.tobytes()
                if key not in tile_codes:
                    i=len(tile_codes)
                    assert i<512,(stage,i)
                    tile_codes[key]=i
                    atlas.paste(tile,(i%16*8,i//16*8))
                combo.append((6<<12)|(512+tile_codes[key]))
            combo=tuple(combo)
            if combo not in metatile_codes:
                metatile_codes[combo]=len(attrs)
                metatiles.extend(combo + (TRANSPARENT_TILE,)*4)
                attrs.append(0)
            solid=x in (0,WIDTH-1) or y in (0,HEIGHT-1) or (x,y)==NODE
            map_tiles.append(0x3000|(0x0c00 if solid else 0)|512|metatile_codes[combo])
    atlas.crop((0,0,128,max(8,8*((len(tile_codes)+15)//16)))).save(where/'tiles.png',bits=4)
    savewords(where/'metatiles.bin',metatiles)
    savewords(where/'metatile_attributes.bin',attrs)
    layout=ROOT/'data/layouts'/f'Force{stage}Stadium'
    layout.mkdir(parents=True,exist_ok=True)
    savewords(layout/'map.bin',map_tiles)
    savewords(layout/'border.bin',[map_tiles[0]]*4)
    print(stage,len(tile_codes),'8x8 tiles',len(attrs),'metatiles')
    return img

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--originals',type=Path,required=True,help='Path to numbered stadium art folders (01–10)')
    parser.add_argument('--preview',type=Path)
    args=parser.parse_args()
    stages=[]
    for index,stage in enumerate(STAGES):
        pages=list((args.originals/f'{index+1:02d}').glob('*.png'))
        assert len(pages)==1,(stage,pages)
        stages.append(build(index,stage,pages[0]))
    if args.preview:
        w,h=WIDTH*16,HEIGHT*16
        contact=Image.new('RGB',(w*5,h*2))
        for i,im in enumerate(stages):contact.paste(im.convert('RGB'),(i%5*w,i//5*h))
        contact.save(args.preview)
