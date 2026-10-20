#!/usr/bin/env python3
"""Draw original Riku/Mei 16x32 indexed overworld frames; no palette guessing."""
from pathlib import Path
from PIL import Image, ImageDraw
ROOT=Path(__file__).resolve().parents[1]
PALETTES={
 "brendan":[(0,0,0),(112,69,46),(151,105,74),(245,194,157),(222,159,132),(43,95,200),(29,64,158),(249,220,53),(25,24,29),(250,247,240),(77,43,32),(114,162,236),(198,157,32),(23,38,93),(231,223,206),(43,27,28)],
 "may":[(0,0,0),(113,70,48),(154,106,74),(78,44,33),(144,62,204),(105,36,160),(224,55,76),(243,187,154),(30,29,35),(250,247,244),(125,130,142),(238,226,213),(251,205,173),(187,102,230),(165,38,55),(40,27,30)]
}
def frame(name,direction,step,run=False):
    im=Image.new("P",(16,32),0)
    d=ImageDraw.Draw(im)
    mei=name=="may"
    # Pixel indices correspond to the explicit 16-slot palette above (0 transparent).
    hair,light,shadow=(1,2,10) if not mei else (1,2,3)
    skin,skinshadow=(3,4) if not mei else (7,12)
    top,shade=(5,6) if not mei else (4,5)
    detail=7 if not mei else 6
    ink=15
    shift=(-1,0,1)[step]
    if run: shift*=2
    left_leg=shift
    right_leg=-shift
    # Shoes and trousers, animated independently.
    for cx,delta in ((5,left_leg),(9,right_leg)):
        d.rectangle((cx-1,20,cx+1,26),fill=shade)
        d.rectangle((cx-1+delta,26,cx+1+delta,28),fill=13 if not mei else 8)
    # Arms / gloves.
    d.rectangle((2,15,4,20),fill=top)
    d.rectangle((11,15,13,20),fill=top)
    if mei:
        d.rectangle((2,19,4,21),fill=8)
        d.rectangle((11,19,13,21),fill=8)
    else:
        d.point((3,17),fill=detail)
        d.point((12,17),fill=detail)
    # Torso and trousers.
    d.rectangle((4,14,11,22),fill=top)
    d.rectangle((5,19,10,22),fill=shade)
    d.rectangle((5,14,10,19),fill=top)
    if direction!="up":
        if mei:
            d.point((7,16),fill=detail)
            d.point((9,16),fill=detail)
            d.point((8,17),fill=detail)
        else:
            for x,y in ((6,16),(9,17),(7,19)):
                d.point((x,y),fill=detail)
    # Long brown hair behind Mei's face, not purple.
    if mei:
        d.rectangle((3,8,12,19),fill=shadow)
        d.rectangle((3,10,4,19),fill=hair)
        d.rectangle((11,10,12,19),fill=hair)
    # Head silhouette.
    d.rectangle((4,5,11,14),fill=hair)
    d.rectangle((5,7,10,13),fill=skin)
    d.rectangle((5,10,5,13),fill=skinshadow)
    d.rectangle((4,5,11,8),fill=hair)
    d.rectangle((5,5,8,6),fill=light)
    d.point((10,7),fill=shadow)
    if mei:
        d.rectangle((4,8,4,14),fill=hair)
        d.rectangle((11,8,11,14),fill=hair)
        d.point((5,8),fill=11)
    if direction=="up":
        d.rectangle((5,8,10,13),fill=hair)
        d.rectangle((6,8,9,10),fill=light)
    elif direction=="side":
        d.point((9,10),fill=8 if not mei else 10)
        d.point((9,11),fill=9)
        d.point((10,12),fill=skinshadow)
    else:
        for x in (6,9):
            d.point((x,10),fill=8 if not mei else 10)
            d.point((x,11),fill=9)
        d.point((8,13),fill=skinshadow)
    return im
def main():
    for name,colors in PALETTES.items():
        palfile=ROOT/f"graphics/object_events/palettes/{name}.pal"
        palfile.write_text("JASC-PAL\\n0100\\n16\\n"+"\\n".join(" ".join(map(str,c)) for c in colors)+"\\n")
        for action in ("walking","running"):
            sheet=Image.new("P",(144,32),0)
            sheet.putpalette([v for rgb in colors for v in rgb]+[0]*(256*3-48))
            for i in range(9):
                direction=("down","up","side")[i//3]
                sheet.paste(frame(name,direction,i%3,action=="running"),(i*16,0))
            target=ROOT/f"graphics/object_events/pics/people/{name}/{action}.png"
            sheet.save(target,optimize=True)
            print("REPLACED",target)
if __name__=="__main__": main()
