from pathlib import Path
from PIL import Image
import sys,struct,json,hashlib,zlib
P=Path(__file__).parent;sys.path.insert(0,str(P/'recovered/rom-source/source'))
from build import ips_apply,make_ips,bl
A=P/'assets';O=P/'output';O.mkdir(exist_ok=True)
def sha(b):return hashlib.sha256(b).hexdigest()
def palette(colors,size):
 return b''.join(struct.pack('<H',(r>>3)|((g>>3)<<5)|((b>>3)<<10)) for r,g,b in colors).ljust(size*2,b'\0')
def indexed(im,n,opaque=False):
 im=im.convert('RGBA');q=im.convert('RGB').quantize(n,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE)
 colors=[(0,0,0)]+[tuple(q.getpalette()[i*3:i*3+3]) for i in range(n)]
 data=bytes(q.getpixel((x,y))+1 if opaque or im.getpixel((x,y))[3]>=128 else 0 for y in range(160) for x in range(256))
 return data,colors
def tiles(data,bpp,bank=0):
 unique=[bytes(64)];lookup={bytes(64):(0,0)};mapping=[]
 for ty in range(20):
  for tx in range(32):
   t=bytes(data[(ty*8+y)*256+tx*8+x] for y in range(8) for x in range(8))
   if t not in lookup:
    idx=len(unique);unique.append(t)
    for hx,vy,bits in [(0,0,0),(1,0,1024),(0,1,2048),(1,1,3072)]:
     variant=bytes(t[(7-y if vy else y)*8+(7-x if hx else x)] for y in range(8) for x in range(8))
     if variant not in lookup:lookup[variant]=(idx,bits)
   idx,bits=lookup[t];mapping.append(idx|bits|(bank<<12))
 raw=b''.join(unique)
 if bpp==4:raw=bytes(raw[i]|(raw[i+1]<<4) for i in range(0,len(raw),2))
 assert len(raw)<=0x4000, f'Character block overflow: {bpp}bpp {len(unique)} tiles'
 return raw,struct.pack('<1024H',*(mapping+[0]*384)),len(unique)
def lz_literal(b):
 return b'\x10'+len(b).to_bytes(3,'little')+b''.join(b'\0'+b[i:i+8] for i in range(0,len(b),8))
def splash_assets():
 logo,lc=indexed(Image.open(A/'title_layer.png'),160)
 mon,mc=indexed(Image.open(A/'mascot_layer.png'),15)
 bg,bc=indexed(Image.open(A/'background_layer.png'),15,True)
 lc+= [(0,0,0)]*(192-len(lc));lc+=bc
 lp=palette(lc,208);mp=palette(mc,16)
 lt,lm,ln=tiles(logo,8);mt,mm,mn=tiles(mon,4,13);bt,bm,bn=tiles(bg,4,12)
 fp=(A/'footer_palette.bin').read_bytes()
 cols=[((v&31)*255//31,((v>>5)&31)*255//31,((v>>10)&31)*255//31) for (v,) in struct.iter_unpack('<H',fp)]
 im=Image.open(A/'footer_layer.png').convert('RGBA');ft=bytearray(256*160)
 for y in range(160):
  for x in range(256):
   rgb=im.getpixel((x,y))
   if rgb[3] and max(rgb[:3])>10:ft[y*256+x]=min(range(2,6),key=lambda i:sum((rgb[j]-cols[i][j])**2 for j in range(3)))
 tt,tm,tn=tiles(bytes(ft),4,15)
 return [lp,lz_literal(lt),lz_literal(lm),mp,lz_literal(mt),lz_literal(mm),lz_literal(tt),lz_literal(tm),lz_literal(bt),lz_literal(bm)], {'logo_tiles':ln,'mascot_tiles':mn,'background_tiles':bn,'footer_tiles':tn}
def title_upgrade(src):
 assert src[0x755386:0x75538b]==bytes.fromhex('0540547508')
 assert struct.unpack_from('<I',src,0x78aa8)[0]==0x08780100
 out=bytearray(src);cursor=0x784000;allocations=[]
 names=['logo_palette','logo_tiles','logo_map','mascot_palette','mascot_tiles','mascot_map','footer_tiles','footer_map','background_tiles','background_map']
 payloads,counts=splash_assets();pointers=[]
 for name,data in zip(names,payloads):
  cursor=(cursor+3)&~3;assert src[cursor:cursor+len(data)]==b'\xff'*len(data),f'Occupied allocation {cursor:#x}'
  out[cursor:cursor+len(data)]=data;allocations.append({'name':name,'offset':hex(cursor),'size':len(data)});pointers.append(0x08000000+cursor);cursor+=len(data)
 refs=[]
 for at,newptr in zip([0x78aa8,0x78aac,0x78ab0,0x78ab4,0x78ab8,0x78abc,0x78ac4,0x78ac8,0x78acc,0x78ad0],pointers):
  old=src[at:at+4];matches=[]
  for pos in range(0x78000,0x81000,2):
   if src[pos:pos+4]==old:out[pos:pos+4]=struct.pack('<I',newptr);matches.append(hex(pos))
  assert hex(at) in matches;refs.append({'old':hex(struct.unpack('<I',old)[0]),'new':hex(newptr),'sites':matches})
 # Match the mascot with Grumpig's cry, through a 12-byte Thumb tail-call stub.
 cursor=0x2c0000;cry=bytes.fromhex('b0204000004b1847')+struct.pack('<I',0x08071e05)
 assert src[cursor:cursor+len(cry)]==b'\xff'*len(cry)
 assert src[0x79206:0x7920a]==bl(0x79206,0x08071e04)
 out[cursor:cursor+len(cry)]=cry;out[0x79206:0x7920a]=bl(0x79206,0x08000000+cursor)
 allocations.append({'name':'Grumpig cry stub (internal species 352)','offset':hex(cursor),'size':len(cry)})
 return bytes(out),{'rom_version':'0.6.0','title':'Pokémon / Kaizo Baconmon / FireRed Version','tile_counts':counts,'allocations':allocations,'pointer_changes':refs,'animations':'original moving flames, title transitions, blinking prompt; mascot pose static','sprite_method':'manually composed from approved generated pose; original game logo/badge pixels','input_sha256':sha(src),'output_sha256':sha(out)}
def migrate_current(src):
 assert len(src)==16777216 and src[0xac:0xb0]==b'BPRE' and src[0xbc]==1
 reference=(P/'faster-reference.gba').read_bytes();foundation=(P/'hidden-release/IronMon_BACON_Edition_v0.5.0_BASE.gba').read_bytes()
 out=bytearray(src);skip=0;changed=0;conflicts=[]
 for i,(f,b) in enumerate(zip(reference,foundation)):
  if f==b:continue
  if i>=0x800000:skip+=1;continue # Obsolete VS graphics collide with UPR's seed learnsets.
  if i in [0x23b862,0x23b86a,0x23b872]:continue # Preserve random party; set explicit rival level below.
  if src[i] not in [f,b]:conflicts.append(i)
  out[i]=b;changed+=src[i]!=b
 assert not conflicts, f'Unreviewed foundation conflicts: {conflicts}'
 # Normal trainer parties remain unchanged; only the requested opening rival gets level 6.
 for i in [0x23b862,0x23b86a,0x23b872]:out[i]=6
 # Entire seed free-space region must survive byte-identically.
 assert out[0x800000:]==src[0x800000:]
 assert out[0x25d824:0x25e000]==src[0x25d824:0x25e000], 'Level-up pointer table changed'
 return bytes(out),{'source':'user Faster FireRed 1.3.2 randomized seed 0006','copied_changed_bytes':changed,'obsolete_title_bytes_not_copied':skip,'starter_rival_levels_before':[src[i] for i in [0x23b862,0x23b86a,0x23b872]],'starter_rival_levels_after':[6,6,6],'input_sha256':sha(src),'intermediate_sha256':sha(out)}
def patch_state(state,rom,battery=None):
 assert state[:8]==b'\x89PNG\r\n\x1a\n';out=bytearray(state[:8]);i=8;changed=0
 while i<len(state):
  n=struct.unpack_from('>I',state,i)[0];tag=state[i+4:i+8];data=state[i+8:i+8+n]
  if tag==b'gbAs':
   raw=bytearray(zlib.decompress(data));old=bytes(raw);struct.pack_into('<I',raw,8,zlib.crc32(rom))
   assert raw[:8]==old[:8] and raw[12:]==old[12:], 'State data was modified'
   data=zlib.compress(raw,9);changed+=1
  if tag==b'gbAx' and len(data)>=8 and struct.unpack_from('<I',data)[0]==2 and battery is not None:
   assert len(battery)==131072
   data=struct.pack('<II',2,len(battery))+zlib.compress(battery,9)
  out+=struct.pack('>I',len(data))+tag+data+struct.pack('>I',zlib.crc32(tag+data));i+=n+12
 assert changed==1
 return bytes(out)
def main():
 manifests={}
 for name in ['BASE','Run001']:
  src=(P/f'hidden-release/IronMon_BACON_Edition_v0.5.0_{name}.gba').read_bytes() if name=='BASE' else None
  if name=='Run001':
   old=(P/'recovered/rom/IronMon_BACON_Edition_v0.4.0_Run001.gba').read_bytes();src=bytes(ips_apply(old,(P/'hidden-release/IronMon_BACON_Edition_v0.5.0_UPGRADE_FROM_v0.4.0.ips').read_bytes()))
  dst,m=title_upgrade(src);path=O/f'Kaizo_Baconmon_v0.6.0_{name}.gba';path.write_bytes(dst);manifests[name]=m
  if name=='BASE':(O/'Kaizo_Baconmon_v0.6.0_UPGRADE_FROM_BACON_ROM_v0.5.0.ips').write_bytes(make_ips(src,dst))
 upload=Path('upload/FireRed_1.1_FasterFireRed_v1.3.2_TEST-0006.gba');original=upload.read_bytes();intermediate,migration=migrate_current(original);dst,m=title_upgrade(intermediate)
 run=O/'current-run';run.mkdir(exist_ok=True);(run/upload.name).write_bytes(dst)
 state=Path('upload/FireRed_1.1_FasterFireRed_v1.3.2_TEST-0006.ss0').read_bytes();(run/(upload.stem+'.ss0')).write_bytes(patch_state(state,dst))
 (run/(upload.stem+'.sav')).write_bytes((P/'current-original.sav').read_bytes())
 (O/'Kaizo_Baconmon_CURRENT_RUN_0006.ips').write_bytes(make_ips(original,dst))
 manifests['current_run']={'migration':migration,'title':m,'state':'Only ROM CRC identity updated; all memory and embedded battery data preserved','battery':'byte-identical extracted embedded .sav'}
 (P/'build-manifest.json').write_text(json.dumps(manifests,indent=2)+'\n');print(json.dumps({k:v.get('tile_counts',v.get('migration')) for k,v in manifests.items()},indent=2))
if __name__=='__main__':main()
