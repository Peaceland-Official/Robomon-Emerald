#!/usr/bin/env python3
"""Rebuild the Void hub's authored GBA tiles, palette banks, and walk map.

Run from the repository root with Pillow. Optionally pass a PNG path to
preview the complete map. Check printed positions/tile IDs against
include/constants/realm_void.h if changing the layout or portal placement.
"""
from PIL import Image, ImageDraw
from pathlib import Path
from collections import deque
import json, struct, sys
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
 6:['#8ac0d7','#636da9','#f3e7bd','#f0ebf2','#b8dc8c','#899f70','#f3e7bd','#f0ebf2'],
 7:['#ae591e','#79370f','#dc8b48','#f0ae74','#8f4a1f','#f0a45b','#efba82','#f0ebf2'],
 8:['#214928','#142e19','#365f3b','#6c9b71','#31663c','#79a480','#82ac84','#d3e1d5'],
 9:['#84522c','#56321d','#b27849','#e6ba8f','#90643d','#b88558','#dfaf80','#f5e2ce'],
 10:['#d3edff','#a7c9e5','#c7e5fa','#f2faff','#9cc0dc','#afd7f2','#dcedff','#ffffff'],
 11:['#51237a','#2f124f','#7847a0','#b995d6','#7439a7','#9a61c2','#c19ce1','#ebd6ff'],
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
portal_names={}
for k,((x1,y1,x2,y2),(qx,qy),bank,label) in rooms.items():
 X,Y=x1*16,y1*16;X2,Y2=(x2+1)*16-1,(y2+1)*16-1
 px.rounded_rectangle((X,Y,X2,Y2),radius=12,fill=2)
 px.rounded_rectangle((X+3,Y+3,X2-3,Y2-3),radius=9,outline=6,fill=3,width=2)
 for y in range(y1,y2+1):
  for x in range(x1,x2+1):
   palmap[y][x]=bank;walk.add((x,y))
 portal_names[k]=((qx,qy),bank)
portal_names['RETURN']=(exit,6)
portal_names['RIFT']=(rift,6)

# Use the original Void ring pixels, not new artwork based on the sketch.
# Keep the original alternating Chibi/Rift frames and recolour by destination.
original=Path('data/tilesets/secondary/chibi_verse')
def original_frame(name,indices):
 src=Image.open(original/name)
 return Image.frombytes('P',(16,16),bytes(indices[p] for p in src.tobytes()))
def portal_frame(pulse=False,closed=False,key=None):
 if closed:return Image.new('P',(16,16),3)
 if key in ('RUSTY','RETURN'):
  atlas=Image.open(original/'tiles.png')
  metatile=608 if key=='RUSTY' else 524
  buf=(original/'metatiles.bin').read_bytes()
  rings=struct.unpack_from('<4H',buf,(metatile-512)*16)
  src=Image.new('P',(16,16))
  for j,w in enumerate(rings):
   tile=(w&1023)-512
   x,y=tile%16*8,tile//16*8
   src.paste(atlas.crop((x,y,x+8,y+8)),(j%2*8,j//2*8))
  indices={1:3,7:9,8:8,11:11} if key=='RUSTY' else {1:3,6:12,13:13,15:15}
  return Image.frombytes('P',(16,16),bytes(indices[p] for p in src.tobytes()))
 return original_frame('portal_pulse.png' if pulse else 'portal_idle.png',{1:3,11:10,12:8,13:9,15:11})
for k,((x,y),bank) in portal_names.items():
 im.paste(portal_frame(closed=k in ('RUSTY','CORRUPTED','SAND','RIFT'),key=k),(x*16,y*16))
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
  active=any((x,y)==pos and key in ('CHIBI',) for key,(pos,_) in portal_names.items())
  m=metatile(quads(pic),palmap[y][x],animated=active)
  blocks.append(m|(3<<12)|(0 if (x,y) in walk else 3<<10))
active={key:metatile(quads(portal_frame(key=key)),bank,animated=key=='RIFT') for key,(pos,bank) in portal_names.items() if key in ('RUSTY','CORRUPTED','RIFT')}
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
 if k in active:im.paste(portal_frame(key=k),(x*16,y*16))
view=Image.new('RGB',im.size)
for y in range(H):
 for x in range(W):
  q=im.crop((x*16,y*16,x*16+16,y*16+16)); q.putpalette([v for s in pals[palmap[y][x]] for v in s]);view.paste(q.convert('RGB'),(x*16,y*16))
if len(sys.argv) > 1:
 view.save(sys.argv[1])
print(json.dumps(dict(size=(W,H),rooms={k:v[1] for k,v in rooms.items()},exit=exit,spawn=spawn,rift=rift,metatiles=active,nTiles=len(tiles),nMetatiles=len(mts))))
