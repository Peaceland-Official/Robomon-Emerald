#!/usr/bin/env python3
"""Draw the four Eternal Desert ROBOMON as indexed, tile-ready pixel art."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageOps

root = Path(__file__).resolve().parents[1] / 'graphics/pokemon'
sizes = [42, 53, 57, 61]
names = ['sage', 'sageclaw', 'sage_realm', 'sands_of_time']
base = [
    ('241424','634031','b06c31','dc8a38','f8a94d','ffc667','ffdf91','e63b28','a93325','ff6736'),
    ('221217','523024','693900','8e531e','ac6729','bf7d3c','e0a467','e63b28','a93325','ff6736'),
    ('231621','89502d','e58b34','ffe047','fff269','ffed8a','fff5a5','ff4332','9b291a','ff8e2f'),
    ('221626','78503d','ba663b','df853b','fca145','ffb75c','ffce80','e63b28','a93325','ff6736'),
]
shiny = [
    ('181a21','13452e','0d8643','14bb2c','23ef0b','6dff53','b5ff8a','e63b28','a93325','ff6736'),
    ('171920','133c1b','135611','106809','1b870a','37ad2b','72d761','e63b28','a93325','ff6736'),
    ('171e20','214927','309e23','253be0','69ff48','9bff68','bcff8a','2296ee','1356b7','2dd5fd'),
    ('222129','305e67','427c85','539b9e','68b6ad','98d1bd','c4e6ce','e63b28','a93325','ff6736'),
]

def curve(points):
    """Small Catmull-Rom spline convenience for smoothing authored silhouettes."""
    pts = [points[0], *points, points[-1]]
    out = []
    for a,b,c,d in zip(pts,pts[1:],pts[2:],pts[3:]):
        for n in range(6):
            t = n / 6
            out.append(tuple(round(0.5*((2*b[i])+(-a[i]+c[i])*t+(2*a[i]-5*b[i]+4*c[i]-d[i])*t*t+(-a[i]+3*b[i]-3*c[i]+d[i])*t*t*t)) for i in (0,1)))
    return [*out,points[-1]]

def art(i, back=False):
    im = Image.new('P',(64,64),0); draw=ImageDraw.Draw(im)
    def stroke(points, width=3, ink=1):
        draw.line(curve(points), fill=ink, width=width, joint='curve')
        r=(width-1)//2
        for x,y in (points[0],points[-1]):
            draw.ellipse((x-r,y-r,x+r,y+r),fill=ink)
    def shape(points, ink, width=2):
        path=curve([*points,points[0]])
        draw.polygon(path,fill=ink)
        draw.line(path, fill=1, width=width, joint='curve')
    if i < 3:
        # Clockwise curls preserve the sketch's individual prong silhouettes.
        limbs = [
            [[(29,27),(25,20),(17,16),(10,15)],[(36,26),(33,19),(32,13),(29,6)],[(43,36),(48,29),(52,16)],[(35,46),(43,51),(52,51),(57,47)],[(24,43),(21,48),(22,55),(26,62)],[(21,33),(13,32),(8,34),(5,40)]],
            [[(29,25),(18,22),(12,22)],[(37,24),(32,14),(28,11)],[(46,29),(50,20),(49,14)],[(48,36),(55,35),(59,31)],[(46,47),(53,51),(59,49)],[(38,49),(43,56),(48,57)],[(29,47),(27,54),(28,58)],[(22,46),(15,51),(14,55)],[(21,36),(12,40),(7,47)]],
            [[(23,24),(21,17),(21,11),(23,6)],[(32,19),(33,13),(39,8)],[(45,23),(51,19),(57,18)],[(48,33),(55,37),(60,47)],[(47,43),(51,52),(47,58)],[(44,49),(37,59),(32,62)],[(30,49),(24,55),(14,55),(10,52)],[(20,45),(12,44),(7,39),(5,34)],[(18,33),(12,29),(9,24),(10,17)]],
        ][i]
        for pts in limbs:
            stroke(pts,3 if i<2 else 2)
        if i == 1:
            claws=[[(6,18),(5,23),(7,27)],[(24,7),(21,9),(23,13)],[(46,9),(50,8),(51,11)],[(61,26),(63,29),(63,33)],[(59,45),(63,47),(63,51)],[(46,54),(50,53),(52,57)],[(32,56),(31,60),(28,63)],[(16,53),(14,59),(10,57)],[(8,43),(5,49),(3,45)]]
            for pts,ends in zip(limbs,claws):
                tip=pts[-1]
                for end in ends:
                    stroke([tip,end],2)
        body = [(30,20),(40,21),(46,29),(47,39),(42,47),(34,51),(25,49),(19,43),(17,35),(22,26)] if i==2 else [(30,19),(39,20),(44,26),(46,35),(44,42),(38,48),(32,49),(23,46),(18,41),(18,32),(22,24)]
        shape(body,4,2)
        stroke([(21,38),(24,44),(31,47),(36,47),(42,42)],3,3)
        stroke([(26,24),(31,22),(36,22)],2,5)
        if i == 2:
            stroke([(23,45),(29,48),(36,48),(41,45)],3,3)
            if not back:
                draw.ellipse((30,26,40,36),fill=1)
                stroke([(32,29),(35,28),(38,29)],1,8)
                stroke([(32,32),(34,33),(38,32)],1,10)
                stroke([(33,35),(37,35)],1,4)
                for seg in [[(27,26),(30,25)],[(26,31),(25,34)],[(38,38),(35,39)],[(43,30),(43,33)],[(29,42),(27,40)],[(23,41),(22,43)],[(33,43),(32,44)]]:
                    stroke(seg,2)
            else:
                for seg in [[(26,27),(31,26)],[(39,34),(41,37)],[(27,41),(29,42)],[(32,41),(35,40)]]:
                    stroke(seg,2,3)
    else:
        # Raised sand claws and a ragged hem. Long flat coloured faces read at GBA scale.
        shape([(18,24),(13,14),(8,12),(4,15),(1,26),(4,22),(5,28),(7,25),(9,30),(11,24),(13,22),(17,29)],4,2)
        shape([(43,29),(49,18),(55,14),(61,18),(62,24),(60,28),(58,24),(56,26),(54,23),(51,26),(44,34)],4,2)
        path=[(17,26),(21,15),(27,8),(34,6),(42,8),(46,15),(48,22),(46,50),(44,60),(42,53),(40,52),(36,58),(34,60),(33,51),(31,52),(29,55),(28,50),(26,52),(23,56),(21,59),(20,56),(18,49)]
        # Preserve pointed sand tips rather than smoothing the hem away.
        pc=curve(path[:9])+path[9:]+curve([path[-1],(17,38),path[0]])
        draw.polygon(pc,fill=4)
        draw.line([*pc,pc[0]],fill=1,width=2,joint='curve')
        stroke([(45,22),(44,43),(42,52)],2,3)
        stroke([(23,18),(28,11),(34,9)],2,5)
        stroke([(6,19),(8,16),(10,17)],2,5)
        stroke([(53,19),(56,17),(59,19)],2,5)
        if not back:
            stroke([(28,17),(32,21),(35,16)],2)
            stroke([(27,21),(29,26)],2)
            stroke([(36,19),(38,24)],2)
            stroke([(29,32),(30,29),(34,28),(39,28)],2)
        else:
            stroke([(25,25),(30,23),(34,24),(37,23)],2,3)
            stroke([(29,37),(34,36),(39,33)],1,5)
            stroke([(22,46),(26,43)],2,3)
    if back:
        im=ImageOps.mirror(im)
    return im

def fit(im, bounds, size, y):
    im=im.crop(im.getbbox())
    im.thumbnail((size,size),Image.Resampling.NEAREST)
    out=Image.new('P',bounds,0)
    out.paste(im,((bounds[0]-im.width)//2,y+(size-im.height)//2))
    return out

def palette(entry):
    return [tuple(bytes.fromhex(rgb)) for rgb in ('5b817d',*entry)] + [(0,0,0)]*5

def write_pal(path, pal):
    path.write_text('JASC-PAL\n0100\n16\n'+'\n'.join(' '.join(map(str,r)) for r in pal)+'\n')

def save_png(im,path,pal):
    rgb = [v for c in pal for v in c]
    im.putpalette(rgb+[0]*(768-len(rgb)))
    im.save(path,bits=4)

for i,name in enumerate(names):
    folder=root/name
    folder.mkdir(exist_ok=True)
    norm=palette(base[i]); alt=palette(shiny[i])
    write_pal(folder/'normal.pal',norm); write_pal(folder/'shiny.pal',alt)
    front=Image.new('P',(64,128),0); icon=Image.new('P',(32,64),0)
    for frame in range(2):
        front.paste(fit(art(i),(64,64),sizes[i],61-sizes[i]-frame),(0,64*frame))
        icon.paste(fit(art(i),(32,32),26,4-frame),(0,32*frame))
    save_png(front,folder/'front.png',norm)
    save_png(fit(art(i,True),(64,64),min(sizes[i]+5,62),62-min(sizes[i]+5,62)),folder/'back.png',norm)
    # Icons use shared OBJ palettes rather than battle palettes.
    icon_pal=int(i == 1)
    icon_colors=[tuple(map(int,line.split())) for line in (root/'icon_palettes'/f'icon_palette_{icon_pal}.pal').read_text().splitlines()[3:]]
    def distance(c,d):
        return sum(weights*(x-y)**2 for weights,x,y in zip((2,3,2),c,d))
    lookup=[0]+[min(range(1,16),key=lambda v:distance(c,icon_colors[v])) for c in norm[1:]]
    icon=Image.frombytes('P',icon.size,bytes(lookup[c] for c in icon.tobytes()))
    save_png(icon,folder/'icon.png',icon_colors)
