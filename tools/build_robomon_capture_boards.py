#!/usr/bin/env python3
"""Draw the user-designed two-panel and four-panel capture boards."""
from pathlib import Path
from PIL import Image,ImageDraw

pal = [tuple(bytes.fromhex(x)) for x in ('ff00ff','45444e','939393','b2b3b2','f70000','00efff','a9262a','138baf','fff2e5')] + [(0,0,0)]*7
rgb = [v for pair in pal for v in pair]+[0]*720

def frame(size,disc,phase=0):
    im=Image.new('P',(size,size),0)
    d=ImageDraw.Draw(im)
    margin=1 if size==16 else 2
    w=size-2*margin
    h=(size-2*margin) if disc else w*3//5
    y=(size-h)//2
    d.rectangle((margin,y,margin+w-1,y+h-1),fill=2,outline=1)
    d.line((margin+1,y+1,margin+w-2,y+1),fill=3)
    inset=2 if size==16 else 3
    space=2 if size==16 else 3
    pw=(w-2*inset-space)//2
    ph=(h-2*inset-space)//2 if disc else h-2*inset
    for j in range(2 if disc else 1):
        top=y+inset+j*(ph+space)
        for k in range(2):
            left=margin+inset+k*(pw+space)
            ink=4+k if phase!=2 else 6+k
            d.rectangle((left,top,left+pw-1,top+ph-1),fill=ink)
            if phase==1:d.point((left,top),fill=8)
    return im

for ball,bag,disc in [('master','master_ball',False),('ultra','ultra_ball',True)]:
    im=Image.new('P',(16,48),0)
    for i in range(3):im.paste(frame(16,disc,i),(0,16*i))
    im.putpalette(rgb);im.save(Path('graphics/balls')/f'{ball}.png',transparency=0,bits=4)
    im=frame(24,disc);im.putpalette(rgb)
    im.save(Path('graphics/items/icons')/f'{bag}.png',transparency=0,bits=4)
    (Path('graphics/items/icon_palettes')/f'{bag}.pal').write_text('JASC-PAL\n0100\n16\n'+''.join(' '.join(map(str,c))+'\n' for c in pal))
