"""Non-destructive native tile composer; reuses supplied game's logo and Grumpig sprite."""
from pathlib import Path
import struct,hashlib,json,sys
from PIL import Image
sys.path.insert(0,'work-v03/rom-source/source');from build import make_ips,ips_apply
ROOT=Path('work-v04');OLD=Path('work-v03/output');OUT=ROOT/'output';OUT.mkdir(exist_ok=True)
FONT={
'I':['111','010','010','010','010','010','111'],
'R':['11110','10001','10001','11110','10100','10010','10001'],
'O':['01110','10001','10001','10001','10001','10001','01110'],
'N':['10001','11001','11001','10101','10011','10011','10001'],
'M':['10001','11011','10101','10101','10001','10001','10001'],
'B':['11110','10001','10001','11110','10001','10001','11110'],
'A':['01110','10001','10001','11111','10001','10001','10001'],
'C':['01111','10000','10000','10000','10000','10000','01111'],
'E':['11111','10000','10000','11110','10000','10000','11111'],
'D':['11110','10001','10001','10001','10001','10001','11110'],
'T':['11111','00100','00100','00100','00100','00100','00100']}
def lz(data):
 out=bytearray(b'\x10'+len(data).to_bytes(3,'little'));i=0
 while i<len(data):
  at=len(out);out.append(0);flags=0
  for j in range(8):
   if i>=len(data):break
   start=max(0,i-4096);best=0;pos=-1
   # longest existing match, including overlapping references
   if i+3<=len(data):
    search=data[start:i].rfind(data[i:i+3])
    while search>=0:
     p=start+search;n=3
     while n<18 and i+n<len(data) and data[p+n]==data[i+n]:n+=1
     if n>best:best=n;pos=p
     if n==18:break
     search=data[start:start+search].rfind(data[i:i+3])
   if best>=3:
    dist=i-pos-1;out+=bytes([((best-3)<<4)|(dist>>8),dist&255]);i+=best;flags|=128>>j
   else:out.append(data[i]);i+=1
  out[at]=flags
 return bytes(out)
def tiles(canvas,bpp,palbank=0):
 unique=[bytes(64)];mapping=[]
 for ty in range(20):
  for tx in range(32):
   t=bytes(canvas[(ty*8+y)*256+tx*8+x] for y in range(8) for x in range(8))
   if t not in unique:unique.append(t)
   mapping.append(unique.index(t)|(palbank<<12))
 raw=b''.join(unique)
 if bpp==4:raw=bytes(raw[i]|raw[i+1]<<4 for i in range(0,len(raw),2))
 return raw,struct.pack('<640H',*mapping)
# Build logo canvas from the original native 8bpp tiles and tile map, retain Pokemon logo.
oldtiles=(ROOT/'lz-800000.bin').read_bytes();oldmap=(ROOT/'lz-8018d0.bin').read_bytes();logo=bytearray(256*160)
for y in range(60):
 for x in range(256):
  t=struct.unpack_from('<H',oldmap,((y//8)*32+x//8)*2)[0];px=x%8;py=y%8
  if t&1024:px=7-px
  if t&2048:py=7-py
  logo[y*256+x]=oldtiles[(t&1023)*64+py*8+px]
def text(word,x,y,scale,color):
 pixels=[];cx=x
 for c in word:
  glyph=FONT[c]
  for yy,row in enumerate(glyph):
   for xx,v in enumerate(row):
    if v=='1':
     for dy in range(scale):
      for dx in range(scale):pixels.append((cx+xx*scale+dx,y+yy*scale+dy))
  cx+=(len(glyph[0])+1)*scale
 for px,py in pixels:
  for dx,dy in [(0,-1),(0,1),(-1,0),(1,0)]:logo[(py+dy)*256+px+dx]=201
 for px,py in pixels:logo[py*256+px]=color
text('IRONMON',20,65,2,202);text('BACON',30,86,2,203);text('EDITION',38,107,1,202)
# Grumpig is an existing 16-colour game sprite: select first frame and scale native pixels.
sprite=Image.open(ROOT/'research/grumpig.png')
s=sprite.convert('RGBA');colors=[(0,0,0)];mon=bytearray(256*160)
for y in range(s.height):
 for x in range(s.width):
  r,g,b,a=s.getpixel((x,y))
  if not a or sprite.getpixel((x,y)) == 0:continue
  color=(r,g,b)
  if color not in colors:colors.append(color)
  idx=colors.index(color)
  for dy in range(2):
   for dx in range(2):
    xx=112+x*2+dx;yy=8+y*2+dy
    if xx<256 and yy<160:mon[yy*256+xx]=idx
assert len(colors)<=16, len(colors)
logo_t,logo_m=tiles(logo,8);mon_t,mon_m=tiles(mon,4,13)
base=(OLD/'IronMon_BACON_Edition_v0.2.0_BASE.gba').read_bytes();run=(OLD/'IronMon_BACON_Edition_v0.2.0_Run001.gba').read_bytes()
logo_pal=bytearray(base[0xeab6c4:0xeab6c4+416]);struct.pack_into('<HHH',logo_pal,201*2,0,0x7fff,0x03ff)
mon_pal=b''.join(struct.pack('<H',(r>>3)|((g>>3)<<5)|((b>>3)<<10)) for r,g,b in colors).ljust(32,b'\0')
payloads=[('logo_pal',bytes(logo_pal)),('logo_tiles',lz(logo_t)),('logo_map',lz(logo_m)),('mon_pal',mon_pal),('mon_tiles',lz(mon_t)),('mon_map',lz(mon_m))]
# Audited shared unused range between name loader and inherited VS title assets.
cursor=0x780100;injections=[]
for name,data in payloads:
 cursor=(cursor+3)&~3;assert base[cursor:cursor+len(data)]==run[cursor:cursor+len(data)]==b'\xff'*len(data)
 injections.append((name,cursor,data));cursor+=len(data)
assert cursor<0x800000
out=bytearray(base)
for name,a,data in injections:out[a:a+len(data)]=data
ptrs=[0x78aa8,0x78aac,0x78ab0,0x78ab4,0x78ab8,0x78abc]
refs=[]
for ptr,(_,a,data) in zip(ptrs,injections):
 old=base[ptr:ptr+4];new=struct.pack('<I',0x08000000+a)
 # initial title load and its own palette-reload routine; no game-data pointer scans
 for pos in range(0x78000,0x81000,2):
  if base[pos:pos+4]==old:out[pos:pos+4]=new;refs.append(hex(pos))
patch=make_ips(base,out);assert ips_apply(base,patch)==out
for kind,src in [('BASE',base),('Run001',run)]:
 dst=ips_apply(src,patch);assert len(dst)==len(src)
 (OUT/f'IronMon_BACON_Edition_v0.3.0_{kind}.gba').write_bytes(dst)
(OUT/'IronMon_BACON_Edition_v0.3.0_UPGRADE_FROM_v0.2.0.ips').write_bytes(patch)
(ROOT/'title-manifest.json').write_text(json.dumps({'native_assets':'Inherited Pokemon logo and pret native graphics/pokemon/grumpig/front.png','allocations':[{ 'name':n,'offset':hex(a),'length':len(d)} for n,a,d in injections],'pointer_changes':refs,'ips_bytes':len(patch),'changed_bytes':sum(a!=b for a,b in zip(base,out))},indent=2))
print('tile bytes',len(logo_t),len(mon_t));print((ROOT/'title-manifest.json').read_text())
