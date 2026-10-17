#!/usr/bin/env python3
"""Generate a non-walkable airplane cabin tileset from the user-supplied pixel image.
The indexed source pixels are embedded so GitHub Actions requires no extra downloads.
"""
import base64
import struct
import zlib
from pathlib import Path

SOURCE = "c-o~_S#}&D4D6;s0(AfTrnCX=8Gj_feq&rJN(%y})_)o;$A^Kw7>@sb7^r>Bl=D=`s8W5-1u!T|7^hMzjeBPuRLe_84L)ii#R`5}<%|+Shfb@V9Hq{+IUj!`DW!0$o3H=o=x#7Ra>*(*+I-r6-LvvF96BO+>2G>#$u9@PgD88N*|Zu$#wUClSndZkDLSkU^xR&ra@RwjPQS(Z8tAieD{jen+LPnOUwz`cb?~no2j3FgLNx;YKR!I3{PvgpQ@_-I<=6TI{izEMLyWo&_2fTg^AEa?FklA@)+c&lFV}+Ggxzq5&V4uF3ag_Vzl-0B8ElCfoPQzEvLsu%l7BsExYYon&h85f*0EN4^6zEP-f)BQQO0bP3+U3nx8Vsx@b|bEUuPc%d_4E>d|z>2J~#a~=)UeGC%+9Y$=U-k)`1W|@H%i{%l*0F(sMR`N`X&6zw&X#{2l*`1$?IQeCIQN<70eF_(CDRSd3qP<=6X@FR1e;|E_&tMS1NP_`)*S9Bj~chTxf7zDnV#ASuABtxi5H5X(`mNr18jy3yzoT!zX=x%Jhd#=~!4QVqZcHsW<3YpI9grX!=qrRo8t<MT|b0|>0MACHBFlXv@RY5LH?1N)0d{(4Y{M`1^?+wrF8jg2=DZY2iWBScyR5ug!gJWU;X9Lci!5VRjuRUuG?hoj8OA6=g_HYs7VC`}Ir>ZLA3+qH)#_1+ZZD4z3G6Fje|!fOf#X5nS=nGkO@^f~xVGxbuV@!1L7`htP>t#4l{MmB{wzv~(9BUi|wuM5_9pdNg6yPrJe`}X*PHFjeCK#@ysCuQ?wI6KaBm^?#7+X}^>wvA>`Z7YrJF``{$ASLV@pYF(8pQ3%#V4si@C`o7DhKvN^J87wP<y#Q^*5R(PiBb9%Q@-~{SA)sW=8wL<y#-zQ-nBV;@aKV9vOW3J`Y*p9W@tEF>Ne0mINfw43=4%*Y_82FE8H{FsqAV0h$*G}={hiy9EUFWs?;Si_WEav)6dV!I2ZITuhf><=s(fv{Q0hhW@Iw-LRn_;yX@UXE;u`ei}2c57Q%@_JZ|Z2btBF@ML^PyQ-nrX5y|lLuDhytOD52?a#;sb{osq$ZZ&7>8%ifStw>XEf_2{Yq()kFpe#<-U%e*JVg!G9cSQ@C{<N6HuZn01<Ezo`O!6AhSo#`JKMsKM=NpCCjQHK6n~_6&6E))#^&;5N1@Cq+@B=*-%vZLlsXY5h{@j)|n+umIhy9S3dGIA*pqu}S{}9sYivK`g`tuBb%A&u}Gl9(ByUF_2iWY$xYJcY+DQi}o"
PALETTE = [253,250,213,250,242,199,240,219,178,215,213,192,211,190,157,178,156,126,159,132,101,147,121,92,130,114,92,126,100,75,111,99,84,100,80,60]
PIXELS = zlib.decompress(base64.b85decode(SOURCE))
assert len(PIXELS) == 48 * 80

def png_chunk(tag, data):
    return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)

def write_indexed_png(path, width, height, pixels):
    pal = bytes(PALETTE + [0] * (48 - len(PALETTE)))
    scan = b"".join(b"\x00" + pixels[y*width:(y+1)*width] for y in range(height))
    out = b"\x89PNG\r\n\x1a\n" + png_chunk(b"IHDR", struct.pack(">IIBBBBB", width,height,8,3,0,0,0))
    out += png_chunk(b"PLTE",pal) + png_chunk(b"IDAT",zlib.compress(scan,9)) + png_chunk(b"IEND",b"")
    path.write_bytes(out)

# A 240x160 fixed image, centered at native aspect ratio. No character movement.
screen = bytearray([2] * (240*160))
for y in range(160):
    for x in range(96):
        screen[y*240+72+x] = PIXELS[(y//2)*48+x//2]

# The GBA uses 8x8 tiles grouped into 16x16 metatiles.
tile_ids = {}
tiles = []
metatiles = []
for my in range(10):
    for mx in range(15):
        ids = []
        for dy in (0,8):
            for dx in (0,8):
                block = bytes(screen[(my*16+dy+y)*240+mx*16+dx:][:8] for y in ()) if False else bytes(
                    screen[(my*16+dy+y)*240+mx*16+dx+x] for y in range(8) for x in range(8))
                if block not in tile_ids:
                    tile_ids[block] = len(tiles)
                    tiles.append(block)
                ids.append(tile_ids[block])
        # Each metatile has four tiles for its upper layer, then four blank lower-layer tiles.
        metatiles.append(ids)
assert len(tiles) <= 512, "Airplane uses too many tiles for a secondary tileset"

base = Path("data/tilesets/secondary/inside_of_truck")
base.mkdir(parents=True, exist_ok=True)
# GBA gfx converter reads an indexed PNG tilesheet, with tiles in 8x8 grid order.
tiles.extend([bytes([2]*64)]*(512-len(tiles)))
sheet = bytearray(128*256)
for n,tile in enumerate(tiles):
    x0=(n%16)*8
    y0=(n//16)*8
    for y in range(8):
        sheet[(y0+y)*128+x0:(y0+y)*128+x0+8] = tile[y*8:y*8+8]
write_indexed_png(base/"tiles.png",128,256,bytes(sheet))
pal_lines = ["JASC-PAL","0100","16"]
for i in range(16):
    pal_lines.append(" ".join(str(v) for v in (PALETTE[i*3:i*3+3] if i<12 else [0,0,0])))
(base/"palettes/06.pal").write_text("\n".join(pal_lines)+"\n")

with (base/"metatiles.bin").open("wb") as f:
    for ids in metatiles:
        for n in ids+ids:
            f.write(struct.pack("<H", 0x6000 | (0x200+n)))
(base/"metatile_attributes.bin").write_bytes(bytes(2*len(metatiles)))

layout=Path("data/layouts/InsideOfTruck")
with (layout/"map.bin").open("wb") as f:
    for i in range(150):
        f.write(struct.pack("<H",0x600+i))
(layout/"border.bin").write_bytes(struct.pack("<4H",0x600,0x600,0x600,0x600))
print(f"Airplane cabin: {len(tile_ids)} unique tiles, 150 metatiles, 15x10 room")
