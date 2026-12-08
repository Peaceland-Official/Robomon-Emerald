#!/usr/bin/env python3
"""Rebuild the Void hub's authored GBA tiles, palette banks, and walk map.

Run from the repository root with Pillow. Optionally pass a PNG path to
preview the complete map. Check printed positions/tile IDs against
include/constants/realm_void.h if changing the layout or portal placement.
"""
from PIL import Image
from pathlib import Path
from collections import deque
import json, struct, sys
W,H=45,27
base=Path('data/tilesets/secondary/realm_void_hub'); base.mkdir(parents=True,exist_ok=True)
mapping=Path('data/layouts/RealmVoidHub'); mapping.mkdir(parents=True,exist_ok=True)
rooms={
 'RUSTY':((6,6),7),
 'UNDERWORLD':((6,20),8),
 'FOOD':((17,12),9),
 'CHIBI':((27,12),10),
 'CORRUPTED':((37,20),11),
 'SAND':((38,6),12),
}
exit=(21,25); spawn=(21,24); rift=(24,22)
# Index 0 is transparent; index 3 is opaque black.
common=['#000000']*8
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
# The sketch specifies portal positions only. Every non-portal tile can be
# crossed, without invisible corridor walls or visible platforms.
im=Image.new('P',(W*16,H*16),3)
palmap=[[6]*W for _ in range(H)]
walk={(x,y) for y in range(H) for x in range(W)}
portal_names={**rooms,'RETURN':(exit,6),'RIFT':(rift,6)}
for (x,y),bank in portal_names.values():
 palmap[y][x]=bank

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
 # The desert is only reached from Etty; the old reserve is plain walkable Void.
 if k != "SAND":walk.discard((x,y))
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
b0=metatile([bytes([3])*64]*4,6)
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
print(json.dumps(dict(size=(W,H),rooms={k:v[0] for k,v in rooms.items()},exit=exit,spawn=spawn,rift=rift,metatiles=active,nTiles=len(tiles),nMetatiles=len(mts))))
