#!/usr/bin/env python3
"""Rebuild the Void hub's authored GBA tiles, palette banks, and walk map.

Run from the repository root with Pillow. Optionally pass a PNG path to
preview the complete map. Check printed positions/tile IDs against
include/constants/realm_void.h if changing the layout or portal placement.
"""
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
from collections import deque
import json, struct, math, sys
W,H=45,27
base=Path('data/tilesets/secondary/realm_void_hub'); base.mkdir(parents=True,exist_ok=True)
mapping=Path('data/layouts/RealmVoidHub'); mapping.mkdir(parents=True,exist_ok=True)
rooms={
 'RUSTY':((2,2,10,7),(6,6),7,'RUSTY REALM'),
 'UNDERWORLD':((2,16,10,21),(6,20),8,'UNDERWORLD'),
 'FOOD':((13,8,21,13),(17,12),9,'FOOD REALM'),
 'CHIBI':((23,8,31,13),(27,12),10,'CHIBI VERSE'),
 'CORRUPTED':((33,16,41,21),(37,20),11,'CORRUPTED REALM'),
 'SAND':((34,2,42,7),(38,6),12,'SAND REALM'),
}
exit=(21,25); spawn=(21,24); rift=(24,22)
common=['#000000','#080a18','#222941','#2c344f','#343e5c','#495472','#667598','#a9b7d1']
special={
 6:['#333352','#665c88','#c9b7ed','#808cc4','#453e6c','#9ba8e4','#d8deff','#f5f6ff'],
 7:['#76320f','#a8521b','#db853b','#b0adc0','#d4d0d7','#6c6a81','#8f4a1f','#f0a45b'],
 8:['#102b17','#1e4427','#4d7953','#b3b1c4','#d3d1db','#5e5b73','#31663c','#79a480'],
 9:['#56321d','#84522c','#bf8b56','#efaa70','#ffd0a0','#84af54','#f3c64d','#66371e'],
 10:['#5b809d','#accfe7','#e2f5ff','#459944','#7fc16b','#2c552c','#3170a8','#77a9d1'],
 11:['#2f124f','#51237a','#9a61c2','#542088','#7439a7','#d03c41','#922534','#ebcce9'],
 12:['#654728','#af7740','#f6cf9d','#eeb276','#b87b47','#377744','#519955','#204a35'],
}
def rgb(s): return tuple(bytes.fromhex(s[1:]))
pals={k:[rgb(x) for x in common+v] for k,v in special.items()}
for k,p in pals.items():
 (base/f'{k:02}.pal').write_text('JASC-PAL\n0100\n16\n'+'\n'.join(' '.join(map(str,x)) for x in p)+'\n')
im=Image.new('P',(W*16,H*16),1); px=ImageDraw.Draw(im)
palmap=[[6]*W for _ in range(H)]
walk=set()
# Sparse starpoints in the Void. Walkable areas are painted above them.
for x,y in [(14,19),(65,19),(206,48),(223,79),(298,32),(389,51),(472,19),(520,79),(690,20),(706,152),(705,225),(653,139),(572,209),(526,233),(452,272),(373,250),(311,281),(233,265),(210,316),(23,185),(18,240),(70,202),(670,378),(482,407),(123,410),(43,389),(610,14),(354,108),(490,117),(543,164),(97,11),(255,30),(348,7),(699,343)]:
 px.point((x,y),fill=2);px.point((x+1,y),fill=2)
links=[
 [(6,7),(6,16)],
 [(8,17),(9,15),(10,14),(11,13),(12,12),(13,11),(14,11)],
 [(21,11),(23,11)],
 [(6,21),(6,23),(7,24),(36,24),(37,23),(37,21)],
 [(38,7),(38,12),(37,14),(37,16)],
]
def pixel_pos(pos): return (pos[0]*16+8,pos[1]*16+8)
def walk_path(points):
 # Walkability derives from the exact same drawn corridor centerline.
 mask=Image.new('1',im.size)
 q=ImageDraw.Draw(mask); pp=list(map(pixel_pos,points))
 q.line(pp,fill=1,width=39,joint='curve')
 for x,y in pp:q.ellipse((x-18,y-18,x+18,y+18),fill=1)
 for y in range(H):
  for x in range(W):
   if mask.getpixel(pixel_pos((x,y))):walk.add((x,y))
def paint_path(points):
 pp=list(map(pixel_pos,points))
 for width,ink in ((46,2),(40,5),(34,6),(29,3)):
  px.line(pp,fill=ink,width=width,joint='curve')
  for x,y in pp:px.ellipse((x-width//2,y-width//2,x+width//2,y+width//2),fill=ink)
 # Discrete inlaid dash marks based on tile centers.
 for y in range(H):
  for x in range(W):
   c=pixel_pos((x,y))
   if im.getpixel(c)==3 and (x+y)%3==0:
    px.point(c,fill=5)
for link in links:
 walk_path(link);paint_path(link)
# The small entrance/exit quay also houses the original Time Rift.
for y in range(22,26):
 for x in range(18,27):walk.add((x,y))
px.rounded_rectangle((18*16,22*16,27*16-1,26*16-1),radius=10,fill=3,outline=6,width=2)
px.rounded_rectangle((18*16+5,22*16+5,27*16-6,26*16-6),radius=7,outline=5,width=1)
font=ImageFont.load_default()
def centered(text,xc,y,ink=7):
 b=px.textbbox((0,0),text,font=font);px.text((xc-(b[2]-b[0])//2-b[0],y-b[1]),text,font=font,fill=ink)
def art(key,cx,cy):
 def poly(points,in_,width=2):
  ps=[(x+cx,y+cy) for x,y in points]
  px.polygon(ps,fill=in_);px.line(ps+[ps[0]],fill=2,width=width,joint='curve')
 def box(rect,in_,rad=2,w=2):
  x,y,X,Y=rect;px.rounded_rectangle((cx+x,cy+y,cx+X,cy+Y),radius=rad,fill=in_,outline=2,width=w)
 def circle(rect,in_,w=2):
  x,y,X,Y=rect;px.ellipse((cx+x,cy+y,cx+X,cy+Y),fill=in_,outline=2,width=w)
 if key=='RUSTY':
  points=[]
  for k in range(8):
   a=2*math.pi*k/8
   for dr,off in [(16,-.31),(22,-.18),(22,.18),(16,.31)]:
    points.append((round(dr*math.cos(a+off)),round(dr*math.sin(a+off))))
  poly(points,11)
  poly([points[i] for i in (23,24,25,26,27,28,29,30,31,0,1,2,3,4,5,6)]+[(4,12),(6,-12),(11,-14)],9,1)
  circle((-8,-8,8,8),3);px.arc((cx-5,cy-5,cx+5,cy+5),180,290,fill=6,width=1)
 elif key=='UNDERWORLD':
  circle((-23,-19,23,14),11)
  box((-13,5,13,21),11,3)
  px.line([(cx-7,cy+16),(cx-7,cy+21)],fill=2,width=2);px.line([(cx+1,cy+17),(cx+1,cy+21)],fill=2,width=2);px.line([(cx+8,cy+16),(cx+8,cy+21)],fill=2,width=2)
  poly([(-17,-7),(-5,-1),(-7,6),(-16,3)],9)
  poly([(17,-7),(5,-1),(7,6),(16,3)],9)
  poly([(0,4),(-3,10),(4,10)],2,1)
 elif key=='FOOD':
  box((-23,6,23,19),11,6)
  box((-24,0,24,12),15,4)
  poly([(-12,5),(1,13),(13,7)],14,1)
  poly([(-25,3),(-19,-4),(20,-4),(25,3),(19,7),(14,4),(9,8),(2,4),(-5,8),(-9,5),(-17,7)],13,2)
  px.pieslice((cx-22,cy-22,cx+22,cy+12),180,360,fill=11,outline=2,width=2)
  px.line((cx-21,cy-4,cx+21,cy-4),fill=2,width=2)
  for x,y in [(-9,-13),(0,-15),(8,-11),(15,-8)]:px.line((cx+x,cy+y,cx+x+2,cy+y-1),fill=12,width=1)
 elif key=='CHIBI':
  box((-10,4,11,22),14,4)
  box((-23,-20,22,10),11,6)
  px.arc((cx-20,cy-17,cx+18,cy+7),200,330,fill=12,width=1)
  box((-14,-13,-5,-3),2,1)
  box((6,-13,14,-3),2,1)
  px.arc((cx-5,cy-5,cx+6,cy+6),5,175,fill=2,width=2)
 elif key=='CORRUPTED':
  circle((-22,-22,22,22),11)
  px.arc((cx-19,cy-19,cx+19,cy+19),195,295,fill=12,width=2)
  poly([(-15,-11),(-4,-3),(-8,1),(-15,-1)],13)
  poly([(15,-11),(4,-3),(8,1),(15,-1)],13)
  poly([(-12,5),(-6,9),(0,10),(6,9),(12,5),(9,13),(3,17),(-4,17),(-10,13)],15)
 else:
  box((-24,6,24,19),11,6)
  circle((-23,-12,-6,6),13)
  px.line((cx-20,cy-10,cx-7,cy+4),fill=11,width=1)
  px.line((cx-21,cy+3,cx-9,cy-9),fill=11,width=1)
  box((5,-20,13,13),14,4)
  box((11,-11,22,1),14,4)
  box((-2,-16,8,-4),14,4)
  for x,y in [(8,-15),(8,-1),(15,-6),(8,6)]:px.point((cx+x,cy+y),fill=15)
portal_names={}
for k,((x1,y1,x2,y2),(qx,qy),bank,label) in rooms.items():
 X,Y=x1*16,y1*16;X2,Y2=(x2+1)*16-1,(y2+1)*16-1
 px.rounded_rectangle((X,Y,X2,Y2),radius=12,fill=2)
 px.rounded_rectangle((X+3,Y+3,X2-3,Y2-3),radius=9,outline=6,fill=3,width=2)
 px.rounded_rectangle((X+7,Y+6,X2-7,Y+52),radius=8,outline=5,fill=4,width=1)
 c=qx*16+8
 art(k,c,Y+29)
 centered(label,c,Y+54)
 # Palette stays consistent within each station. Pastels only accent the portals.
 for y in range(y1,y2+1):
  for x in range(x1,x2+1):
   palmap[y][x]=bank;walk.add((x,y))
 portal_names[k]=((qx,qy),bank)
centered('REALM KEEPER',21*16+8,22*16+12)
centered('RIFT',24*16+8,23*16+5)
portal_names['RETURN']=(exit,6)
portal_names['RIFT']=(rift,6)
# Canonical inset pedestal under each ring, including the unopened sand station.
def portal_frame(pulse=False,closed=False):
 tile=Image.new('P',(16,16),3);d=ImageDraw.Draw(tile)
 d.rectangle((0,0,15,15),fill=3)
 d.ellipse((0,0,15,15),fill=2,outline=5,width=1)
 d.ellipse((1,1,14,14),outline=8 if not closed else 5,width=1)
 d.ellipse((3,3,12,12),outline=(10 if pulse else 9) if not closed else 4,width=1)
 d.ellipse((5,5,10,10),outline=9 if pulse else 8,width=1) if not closed else d.line((6,8,9,8),fill=5)
 if not closed:
  for x,y in ([(4,2),(13,5),(10,13),(2,10)] if pulse else [(10,2),(13,10),(5,13),(2,5)]):d.point((x,y),fill=10)
 return tile
for k,((x,y),bank) in portal_names.items():
 im.paste(portal_frame(closed=k in ('RUSTY','CORRUPTED','SAND','RIFT')),(x*16,y*16))
 walk.discard((x,y))
# The first four adjacent (row-major) tiles are a reserved animation slot.
def quads(pic):return [pic.crop((x,y,x+8,y+8)).tobytes() for x,y in [(0,0),(8,0),(0,8),(8,8)]]
tiles=quads(portal_frame())
td={v:i for i,v in enumerate(tiles)}
mts=[];md={}
def metatile(vals,bank,animated=False):
 idxs=[]
 for j,v in enumerate(vals):
  if animated:i=j
  else:
   if v not in td:td[v]=len(tiles);tiles.append(v)
   i=td[v]
  idxs.append(512+i+(bank<<12))
 # Neutral upper layer uses secondary transparent tile, assigned below.
 k=tuple(idxs)
 if k not in md:md[k]=len(mts);mts.append(k)
 return 512+md[k]
# Reserve no-op black tile independently of the animated portal range.
blank=bytes(64);td[blank]=len(tiles);tiles.append(blank)
ptr=512+td[blank]
b0=metatile([bytes([1])*64]*4,6)
blocks=[]
for y in range(H):
 for x in range(W):
  pic=im.crop((x*16,y*16,x*16+16,y*16+16))
  # Always-on portal tiles still use animation slot.
  active=any((x,y)==pos and key in ('FOOD','CHIBI','UNDERWORLD','RETURN') for key,(pos,_) in portal_names.items())
  m=metatile(quads(pic),palmap[y][x],animated=active)
  blocks.append(m|(3<<12)|(0 if (x,y) in walk else 3<<10))
active={key:metatile(quads(portal_frame()),bank,animated=True) for key,(pos,bank) in portal_names.items() if key in ('RUSTY','CORRUPTED','RIFT')}
assert len(tiles)<=512,(len(tiles),len(mts))
assert len(mts)<=512,(len(tiles),len(mts))
atlas=Image.new('P',(128,256));atlas.putpalette([v for s in pals[6] for v in s]+[0]*(768-48))
for i,v in enumerate(tiles):
 atlas.paste(Image.frombytes('P',(8,8),v),(i%16*8,i//16*8))
atlas.save(base/'tiles.png')
for name,pulse in (('portal_idle',False),('portal_pulse',True)):
 f=portal_frame(pulse);f.putpalette([v for s in pals[6] for v in s]+[0]*(768-48));f.save(base/f'{name}.png')
words=lambda xs: struct.pack('<'+'H'*len(xs),*xs)
(base/'metatiles.bin').write_bytes(words([v for m in mts for v in [*m,*([ptr]*4)]]))
(base/'metatile_attributes.bin').write_bytes(words([0]*len(mts)))
(mapping/'map.bin').write_bytes(words(blocks))
(mapping/'border.bin').write_bytes(words([b0|(3<<10)|(3<<12)]*4))
# Check paths, room exits, portal approaches, and all bounded metatile/tile IDs.
q=deque([spawn]); seen={spawn}
while q:
 x,y=q.popleft()
 for p in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
  if p in walk and p not in seen:seen.add(p);q.append(p)
assert seen==walk, sorted(walk-seen)[:20]
for (x,y),_ in portal_names.values():assert any(p in walk for p in ((x,y+1),(x,y-1),(x+1,y),(x-1,y))),(x,y)
# Preview includes all three conditional portals, for visual review before compilation.
for k,((x,y),_) in portal_names.items():
 if k in active:im.paste(portal_frame(),(x*16,y*16))
view=Image.new('RGB',im.size)
for y in range(H):
 for x in range(W):
  q=im.crop((x*16,y*16,x*16+16,y*16+16)); q.putpalette([v for s in pals[palmap[y][x]] for v in s]);view.paste(q.convert('RGB'),(x*16,y*16))
if len(sys.argv) > 1:
 view.save(sys.argv[1])
print(json.dumps(dict(size=(W,H),rooms={k:v[1] for k,v in rooms.items()},exit=exit,spawn=spawn,rift=rift,metatiles=active,nTiles=len(tiles),nMetatiles=len(mts))))
