#!/usr/bin/env python3
"""Create indexed, shaded GBA sprites for the 20 original Force designs.

Pass a folder containing base/01/*.png .. base/10/*.png and the same
numbered subfolders under galactic/. Preserve silhouettes, props and colors.
"""
from collections import Counter
from pathlib import Path
import sys
from PIL import Image, ImageDraw, ImageOps
import numpy as np
from scipy import ndimage

FORCES = ('light darkness nature technology chaos peace creation destruction life death').split()
ROOT = Path(__file__).resolve().parents[1] / 'graphics/pokemon'
BKG = (248, 0, 248)
INK = (0, 0, 0)
WHITE = (248, 248, 248)


def dist(a, b):
    return sum(w * (x-y)**2 for w, x, y in zip((2, 4, 2), a, b))


def cutout(path):
    image = Image.open(path).convert('RGBA')
    image.thumbnail((384,384),Image.Resampling.LANCZOS)
    image = ImageOps.expand(image,border=2,fill='white')
    # Preserve white enclosed inside each silhouette (weapon, eyes, Creation).
    # Border-connected near-white belongs to the drawing paper only.
    canvas = Image.new('RGBA', image.size, 'white')
    canvas.alpha_composite(image)
    rgb = canvas.convert('RGB')
    pale = Image.eval(rgb.convert('L'), lambda v: 255 if v >= 235 else 0)
    ImageDraw.floodfill(pale, (0, 0), 127)
    mask = Image.eval(pale, lambda v: 0 if v == 127 else 255)
    # Ignore isolated specks from the drawing canvas. Retain sizeable detached
    # parts (for example, the floating orb and the tip highlights).
    indexes = bytearray(mask.tobytes())
    w,h = mask.size
    components = []
    for i in range(len(indexes)):
        if not indexes[i]:
            continue
        indexes[i] = 0
        stack = [i]
        component = []
        while stack:
            j = stack.pop()
            component.append(j)
            x,y = j % w,j // w
            for k,valid in ((j-1,x>0),(j+1,x+1<w),(j-w,y>0),(j+w,y+1<h)):
                if valid and indexes[k]:
                    indexes[k] = 0
                    stack.append(k)
        components.append(component)
    cutoff = max(8, max(map(len,components),default=0) // 200)
    data = bytearray(w*h)
    for component in components:
        if len(component) >= cutoff:
            for i in component:
                data[i] = 255
    mask = Image.frombytes('L',(w,h),bytes(data))
    box = mask.getbbox()
    if not box:
        raise ValueError(f'No subject detected: {path}')
    rgb.putalpha(mask)
    return rgb.crop(box)


def scaled(image, size):
    bounds = size / max(image.size)
    return image.resize(tuple(max(1, round(v * bounds)) for v in image.size), Image.Resampling.LANCZOS)


def gba(c):
    return tuple(min(248, (v // 8) * 8) for v in c)


def palette(art):
    colors = Counter(gba((r,g,b)) for r,g,b,a in art.getdata() if a >= 224)
    picked = [INK, WHITE]
    # Keep the frequent flat colors, not tiny antialiasing remnants.
    for c, _ in colors.most_common():
        if min(dist(c, p) for p in picked) > 2800:
            picked.append(c)
            if len(picked) == 15:
                break
    return [BKG] + picked


def indexed(art, pal):
    im = Image.new('P',art.size)
    im.putdata([0 if a < 128 else min(range(1,len(pal)),key=lambda i:dist((r,g,b),pal[i]))
                for r,g,b,a in art.getdata()])
    return im


def shade_color(color, tone):
    # Compact, deliberately stepped GBA ramps. Preserve the design colors
    # rather than applying an all-over filter or a dither pattern.
    shade = (21, 15, 39)
    light = (255, 253, 244)
    if max(color) < 22:
        return ((26,23,38),(42,37,56),(76,68,90))[tone]
    dest = shade if tone == 0 else light
    alpha = (0.37, 0.0, 0.56)[tone]
    return gba(tuple(round(c*(1-alpha)+d*alpha) for c,d in zip(color,dest)))


def pixel_sprite(art, seed, pal=None):
    # Treat flat paint islands separately: the sword, potion, binary digits,
    # eyes, etc. should not acquire the shading pattern of the Force body.
    src=np.asarray(indexed(art, seed), dtype=np.uint8)
    result=src.copy()
    general_edge=ndimage.distance_transform_edt(np.pad(src!=0,1))[1:-1,1:-1]
    ramps={}
    final=list(seed) if pal is None else list(pal)
    interior_ink=(src==1)&(general_edge>3.2)
    ink_labels, nk=ndimage.label(interior_ink)
    ink_large=np.zeros(src.shape,dtype=bool)
    for i in range(1,nk+1):
        if np.count_nonzero(ink_labels==i)>=85:
            ink_large|=ink_labels==i
    regions=[ink_large if i==1 else src==i for i in range(1,len(seed))]
    order=sorted(range(1,len(seed)),key=lambda i:-regions[i-1].sum())
    for i in order:
        if regions[i-1].sum()<38: continue
        available=[]
        for tone in range(3):
            target=shade_color(seed[i],tone)
            if target==seed[i] and i!=1:
                available.append(i);continue
            if target in final:
                available.append(final.index(target));continue
            if pal is None and len(final)<16:
                final.append(target)
            available.append(min(range(1,len(final)),key=lambda n:dist(target,final[n])))
        ramps[i]=available
    yy,xx=np.indices(src.shape)
    for i,(shadow,mid,highlight) in ramps.items():
        mask=regions[i-1]
        labels,n=ndimage.label(mask)
        for j in range(1,n+1):
            piece=(labels==j)
            if piece.sum()<27: continue
            ys,xs=np.where(piece)
            top,bottom=ys.min(),ys.max(); left,right=xs.min(),xs.max()
            if right-left<4 or bottom-top<4: continue
            u=(xx-left)/max(1,right-left);v=(yy-top)/max(1,bottom-top)
            depth=ndimage.distance_transform_edt(np.pad(piece,1))[1:-1,1:-1]
            direction=0.68*np.sqrt((u-.23)**2+((v-.27)*.82)**2)+0.32*(u+v)/2
            result[piece]=mid
            result[piece & ((direction>0.60)|((direction>0.49)&(depth<1.6)))]=shadow
            result[piece & (direction<0.34)&(depth>=1.4)&((u>0.08)|(v>0.18))]=highlight
            # One compact inset specular glint on the main form.
            if piece.sum()>300 and len(final)<16 and pal is None:
                glint=gba(tuple(round(c*.28+t*.72) for c,t in zip(seed[i],(255,255,242))))
                if glint not in final: final.append(glint)
                bright=final.index(glint)
                mask_glint=piece & (depth>2.0) & ((u-.25)**2+((v-.31)*.65)**2<.010)
                result[mask_glint]=bright
    out=Image.new('P',art.size)
    out.putdata(result.ravel())
    return out,final


def padded(pal):
    return pal + [INK]*(16-len(pal))


def save_png(im, path, pal):
    im.putpalette([x for c in padded(pal) for x in c])
    im.save(path,bits=4)


def write_pal(path, pal):
    path.write_text('JASC-PAL\n0100\n16\n' + ''.join(' '.join(map(str,c))+'\n' for c in padded(pal)))


def frame(dst, art, w, h, y):
    dst.paste(art, ((w-art.width)//2, y + h-art.height))


def load_party_palette(i):
    p = ROOT/'icon_palettes'/f'icon_palette_{i}.pal'
    return [tuple(map(int,line.split())) for line in p.read_text().splitlines()[3:]]


def build_all(src):
    icon_palettes = [load_party_palette(i) for i in range(3)]
    print('Party icon palette bank assignments:')
    for family,prefix in [('base','force'),('galactic','galactic')]:
        for n, force in enumerate(FORCES, 1):
            [path] = list((src / family / f'{n:02}').glob('*.png'))
            obj = cutout(path)
            target = ROOT / f'{prefix}_{force}'
            target.mkdir(exist_ok=True)
            art = scaled(obj,62)
            seed = palette(art)
            front_sprite,pal = pixel_sprite(art,seed)
            front = Image.new('P',(64,128))
            frame(front,front_sprite,64,62,0)
            frame(front,front_sprite,64,63,64)
            save_png(front,target/'front.png',pal)
            back = Image.new('P',(64,64))
            back_sprite,_ = pixel_sprite(ImageOps.mirror(art),seed,pal)
            frame(back,back_sprite,64,64,0)
            save_png(back,target/'back.png',pal)
            write_pal(target/'normal.pal',pal)
            # No distinct shiny art was supplied; do not recolor the official designs.
            write_pal(target/'shiny.pal',pal)
            icon_art = scaled(obj,26)
            active = Counter((r,g,b) for r,g,b,a in icon_art.getdata() if a >= 128)
            bank = min(range(3),key=lambda i:sum(n*min(dist(c,p) for p in icon_palettes[i][1:]) for c,n in active.items()))
            icon_pal = icon_palettes[bank]
            icon = Image.new('P',(32,64))
            frame(icon,indexed(icon_art,icon_pal),32,29,0)
            frame(icon,indexed(icon_art,icon_pal),32,28,32)
            save_png(icon,target/'icon.png',icon_pal)
            print(f'{prefix}_{force} {bank}')


if __name__ == '__main__':
    build_all(Path(sys.argv[1]))
