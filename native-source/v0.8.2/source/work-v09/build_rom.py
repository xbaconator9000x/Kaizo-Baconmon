"""Strict non-destructive v0.7 -> v0.8 Classic/Modern upgrade."""
from pathlib import Path
from PIL import Image
import sys,struct,json,hashlib,shutil
R=Path(__file__).parent.resolve();O=R/'output';N=R/'native';P=next((R/'upstream/pret').iterdir());A=R/'assets/rom';A.mkdir(parents=True,exist_ok=True)
sys.path[:0]=[str(R.parent/'work-v07'),str(R.parent/'work-v07/recovered'),str(R.parent/'work-v07/recovered/rom-source/source')]
import build_release
from build import make_ips,ips_apply
from relearner_upgrade import enc,Script
for name in ['mascot_layer.png','background_layer.png','footer_layer.png','footer_palette.bin']:shutil.copy2(R.parent/'work-v08/assets'/name,A/name)
shutil.copy2(R/'assets/title_layer.png',A/'title_layer.png')
build_release.A=A;oldindexed=build_release.indexed
def exact(im,n,opaque=False):
 im=im.convert('RGBA');visible=sorted(set(p[:3] for p in im.getdata() if p[3]>=128))
 if not opaque and len(visible)<=n:
  lookup={c:i+1 for i,c in enumerate(visible)}
  return bytes(lookup[p[:3]] if p[3]>=128 else 0 for p in im.getdata()),[(0,0,0)]+visible+[(0,0,0)]*(n-len(visible))
 return oldindexed(im,n,opaque)
build_release.indexed=exact
symbols=json.loads((N/'original-symbols.json').read_text());modern=json.loads((N/'modern-symbols.json').read_text());hooks=json.loads((N/'hook-manifest.json').read_text());code=(N/'modern.bin').read_bytes();payloads,counts=build_release.splash_assets()
def sha(b):return hashlib.sha256(b).hexdigest()
def upgrade(src):
 assert len(src)==0x1000000 and src[0xac:0xb0]==b'BPRE' and src[0xbc]==1
 out=bytearray(src);alloc=[]
 def place(at,name,data):
  assert src[at:at+len(data)]==b'\xff'*len(data),f'Occupied {name} {at:x}'
  out[at:at+len(data)]=data;alloc.append({'name':name,'offset':at,'length':len(data)})
 place(0x756000,'Modern engine + Classic dispatch',code)
 for h in hooks:
  a=h['address']-0x08000000;n=h['length'];assert src[a:a+n].hex()==h['original'],h['name']
  ptr_at=(a+8+3)&~3;patch=bytes.fromhex('9c46014b1847')+bytes.fromhex('c046')*((ptr_at-a-6)//2)+struct.pack('<I',modern['Dispatch_'+h['name']]|1)
  assert len(patch)<=n
  out[a:a+n]=patch+bytes.fromhex('c046')*((n-len(patch))//2)
 # Stable metadata consumed by the Android tracker; legacy save value zero is Classic.
 place(0x755500,'BKM2 mode/category metadata',b'BKM2'+struct.pack('<HHIHH',1,0x40FF,modern['Bacon_Categories'],355,1))
 # Keep the original palette/tile layout. Only the subtitle style changes.
 cursor=0x7A0000
 refs=[0x78aa8,0x78aac,0x78ab0,0x78ab4,0x78ab8,0x78abc,0x78ac4,0x78ac8,0x78acc,0x78ad0]
 for i,(payload,ref) in enumerate(zip(payloads,refs)):
  cursor=(cursor+3)&~3;place(cursor,'title asset '+str(i),payload);old=src[ref:ref+4];new=struct.pack('<I',0x08000000+cursor)
  matches=[p for p in range(0x78000,0x81000,2) if src[p:p+4]==old];assert ref in matches
  for p in matches:out[p:p+4]=new
  cursor+=len(payload)
 assert cursor<0x7B8000
 # Expand the menu table rather than repurposing an existing in-game menu.
 cursor=0x7B8000
 def alloc_here(name,data):
  nonlocal cursor
  cursor=(cursor+3)&~3;p=0x08000000+cursor;place(cursor,name,data);cursor+=len(data);return p
 text={
 'welcome':"Welcome to KAIZO BACONMON!\nChoose this run's battle rules.",
 'about':"CLASSIC uses GEN III rules.\nDamage category follows type.\fMODERN uses each move's category\nand updated existing abilities.\fNo new moves or abilities.\nYour choice lasts for this run.",
 'classic':"CLASSIC selected.\nGood luck with your run!",
 'modern':"MODERN selected.\nGood luck with your run!",
 'classic_option':'CLASSIC','modern_option':'MODERN','about_option':'ABOUT',
 }
 pointers={name:alloc_here('mode text '+name,enc(t)) for name,t in text.items()}
 options=alloc_here('mode choices',b''.join(struct.pack('<II',pointers[n],0) for n in ['classic_option','modern_option','about_option']))
 old_table=symbols['sMultichoiceLists']-0x08000000;table=src[old_table:old_table+65*8];new_table=alloc_here('expanded native menu table',table+struct.pack('<II',options,3))
 tableptr=struct.pack('<I',0x08000000+old_table);newptr=struct.pack('<I',new_table);sites=[]
 for at in range(0,0x180000,2):
  if src[at:at+4]==tableptr:out[at:at+4]=newptr;sites.append(at)
 assert sites
 scriptaddr=0x08000000+((cursor+3)&~3);sc=Script(scriptaddr);sc.label('start');sc.emit(b'\x6a\x43');sc.when(0x800d,0,2,'legacy');sc.label('choose');sc.message('welcome');sc.emit(b'\x6f\x00\x00\x41\x01');sc.when(0x800d,0,1,'classic');sc.when(0x800d,1,1,'modern');sc.message('about');sc.go('choose')
 sc.label('classic');sc.set(0x40FF,0xBC00);sc.message('classic');sc.close()
 sc.label('modern');sc.set(0x40FF,0xBC01);sc.message('modern');sc.close()
 sc.label('legacy');sc.set(0x40FF,0xBC00);sc.close()
 # Branch labels and text names must be distinct for pointer fixups.
 # message fixups use the text mapping; branch labels take their own addresses.
 for i,(pos,name) in enumerate(sc.fix):
  if pos>=2 and sc.data[pos-2:pos]==b'\x0f\x00':sc.fix[i]=(pos,'text_'+name)
 script=alloc_here('mode selection script',sc.resolve({'text_'+k:v for k,v in pointers.items()}));assert script==scriptaddr
 oldframes=symbols['PalletTown_ProfessorOaksLab_OnFrame']-0x08000000;i=oldframes
 while struct.unpack_from('<H',src,i)[0]:i+=8
 frames=alloc_here('lab frame conditions',struct.pack('<HHI',0x40FF,0,script)+src[oldframes:i+2])
 maps=symbols['PalletTown_ProfessorOaksLab_MapScripts']-0x08000000;pos=maps;done=False
 while src[pos]:
  if src[pos]==2:assert struct.unpack_from('<I',src,pos+1)[0]==0x08000000+oldframes;struct.pack_into('<I',out,pos+1,frames);done=True
  pos+=5
 assert done and cursor<0x7C0000
 assert out[0x800000:]==src[0x800000:],'Randomizer allocation changed'
 assert out[0x25d824:0x25e000]==src[0x25d824:0x25e000],'Learnset pointer table changed'
 return bytes(out),{'rom_version':'0.8.0','input_sha256':sha(src),'output_sha256':sha(out),'mode_variable':'0x40FF','classic_value':'0xBC00 (legacy zero is also Classic)','modern_value':'0xBC01','allocations':alloc,'hooks':len(hooks),'title_tile_counts':counts,'mode_menu_id':65,'menu_pointer_sites':sites,'mode_script_address':script,'frame_table_address':frames}
manifest={}
for name in ['BASE','Run001','CURRENT_RUN_0006']:
 src=(R/'downloads'/f'Kaizo_Baconmon_v0.7.0_{name}.gba').read_bytes();dst,m=upgrade(src);path=O/f'Kaizo_Baconmon_v0.8.0_{name}.gba';path.write_bytes(dst);manifest[name]=m
 if name=='BASE':(O/'Kaizo_Baconmon_v0.8.0_UPGRADE_FROM_v0.7.0.ips').write_bytes(make_ips(src,dst))
 assert bytes(ips_apply(src,(O/'Kaizo_Baconmon_v0.8.0_UPGRADE_FROM_v0.7.0.ips').read_bytes()))==dst
(R/'rom-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n');print({k:v['output_sha256'] for k,v in manifest.items()})
