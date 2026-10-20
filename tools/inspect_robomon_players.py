#!/usr/bin/env python3
"""Non-destructive diagnostic of Riku/Mei indexed overworld sprites."""
from pathlib import Path
from collections import Counter
from PIL import Image, ImageDraw
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"sprite-diagnostics"
OUT.mkdir(exist_ok=True)
for name in ("brendan","may"):
    pal_path=ROOT/f"graphics/object_events/palettes/{name}.pal"
    lines=pal_path.read_text().splitlines()
    assert lines[:3]==["JASC-PAL","0100","16"],pal_path
    colors=[tuple(map(int,line.split())) for line in lines[3:19]]
    print(f"\\n{name.upper()} PALETTE")
    for idx,color in enumerate(colors):
        print(f"  {idx:02d}: {color}")
    for anim in ("walking","running"):
        path=ROOT/f"graphics/object_events/pics/people/{name}/{anim}.png"
        img=Image.open(path)
        assert img.mode=="P",(path,img.mode)
        counts=Counter(img.getdata())
        print(f"{path}: {img.size}, indices={dict(sorted(counts.items()))}")
        print("Top-left frame index map (hex; '.' means transparent index 0):")
        fw=16 if img.width%16==0 else 32
        fh=32
        for y in range(min(fh,img.height)):
            print("".join("." if img.getpixel((x,y))==0 else format(img.getpixel((x,y)),"X") for x in range(min(fw,img.width))))
        # GBA overworld palettes are defined in separate .pal files, not embedded PNG palette.
        rgba=Image.new("RGBA",img.size,(0,0,0,0))
        rgba.putdata([(0,0,0,0) if p==0 else (*colors[p],255) for p in img.getdata()])
        rgba.resize((img.width*4,img.height*4),Image.Resampling.NEAREST).save(OUT/f"{name}-{anim}-current.png")
print("Diagnostic only: no game files modified.")
