#!/usr/bin/env python3
"""Pixel-art bag icons based on the ROBOMON oil and chicken designs."""
from pathlib import Path
from PIL import Image, ImageDraw

root = Path('graphics/robomon/item_icons')
def save(pic, name, colors):
    colors = [tuple(bytes.fromhex(c)) for c in colors] + [(0,0,0)]*(16-len(colors))
    pic.putpalette([v for rgb in colors for v in rgb]+[0]*720)
    pic.save(root/f'{name}.png', transparency=0)
    (root/f'{name}.pal').write_text('JASC-PAL\n0100\n16\n'+''.join(' '.join(map(str,rgb))+'\n' for rgb in colors))

for name, liquid, shine, shadow in [('good_oil','28cb16','5ee137','15931c'),('delicious_oil','b0900d','c3a336','876518')]:
    im=Image.new('P',(32,32),0)
    d=ImageDraw.Draw(im)
    d.polygon([(8,10),(5,3),(8,2),(13,9),(23,9),(25,10),(23,26),(21,29),(10,27),(8,26)], fill=1)
    d.polygon([(9,10),(7,3),(8,3),(12,9),(23,10),(24,11),(22,25),(21,27),(10,26),(9,25)],fill=2)
    d.line([(10,11),(22,11),(23,12),(21,26)],fill=3)
    d.polygon([(9,20),(11,18),(13,18),(15,21),(16,21),(18,18),(19,19),(20,21),(21,21),(22,19),(21,27),(10,26),(9,25)],fill=4)
    d.line([(9,20),(11,18),(13,18),(15,21),(16,21),(18,18),(19,19),(20,21),(21,21),(22,19)],fill=1)
    d.line([(10,25),(20,26),(21,24)],fill=6)
    d.point([(12,22),(13,22),(17,23),(11,23)],fill=5)
    d.line([(10,12),(10,16)],fill=7)
    save(im,name,['ff00ff','182037','05c3d5','008baf',liquid,shine,shadow,'9ff3ff'])

im=Image.new('P',(32,32),0)
d=ImageDraw.Draw(im)
d.ellipse((4,14,27,27),fill=1)
d.ellipse((5,15,26,26),fill=2)
d.ellipse((7,16,24,24),fill=3)
d.ellipse((8,9,24,22),fill=1)
d.ellipse((9,10,23,21),fill=4)
d.ellipse((11,10,20,16),fill=5)
d.polygon([(7,16),(12,13),(14,17),(11,21),(7,21),(5,18)],fill=1)
d.polygon([(8,16),(12,15),(13,17),(10,20),(7,20),(6,18)],fill=6)
save(im,'chicken',['ff00ff','301e2d','c2c7d8','f3e8d0','b66c3f','e5a967','d78e51'])
