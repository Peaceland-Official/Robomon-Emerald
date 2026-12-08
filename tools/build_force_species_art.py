#!/usr/bin/env python3
"""Convert the 20 original Force drawings to indexed GBA assets.

Pass a folder containing base/01/*.png .. base/10/*.png and the same
numbered subfolders under galactic/. No source art is synthesized.
"""
from collections import Counter
from pathlib import Path
import sys
from PIL import Image, ImageDraw, ImageOps

FORCES = ('light darkness nature technology chaos peace creation destruction life death').split()
ROOT = Path(__file__).resolve().parents[1] / 'graphics/pokemon'
SRC = Path(sys.argv[1])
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


icon_palettes = [load_party_palette(i) for i in range(3)]
print('Party icon palette bank assignments:')
for family,prefix in [('base','force'),('galactic','galactic')]:
    for n, force in enumerate(FORCES, 1):
        [path] = list((SRC / family / f'{n:02}').glob('*.png'))
        obj = cutout(path)
        target = ROOT / f'{prefix}_{force}'
        target.mkdir(exist_ok=True)
        art = scaled(obj,62)
        pal = palette(art)
        front = Image.new('P',(64,128))
        frame(front,indexed(art,pal),64,62,0)
        frame(front,indexed(art,pal),64,63,64)
        save_png(front,target/'front.png',pal)
        back = Image.new('P',(64,64))
        frame(back,indexed(ImageOps.mirror(art),pal),64,64,0)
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
