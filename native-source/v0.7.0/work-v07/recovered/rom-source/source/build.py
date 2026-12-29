#!/usr/bin/env python3
"""Strict, non-destructive builder. Inputs must be the audited FireRed 1.1 and IPS.
Requires arm-none-eabi-as/ld/objcopy. Pokemon game data are external inputs.
"""
import argparse,hashlib,json,pathlib,struct,subprocess,shutil
BASE_SHA='dd5945db9b930750cb39d00c84da8571feebf417'
FASTER_SHA='110dad83070970d3acc652661a2f8501a153a5a1'
VS_SHA='4dfdf446baf5cde387fd77dceed085ec7826360f'
def sha(b):return hashlib.sha1(b).hexdigest()
def ips_apply(src,patch):
 out=bytearray(src); assert patch[:5]==b'PATCH';i=5
 while patch[i:i+3]!=b'EOF':
  a=int.from_bytes(patch[i:i+3],'big');n=int.from_bytes(patch[i+3:i+5],'big');i+=5
  if n:d=patch[i:i+n];assert len(d)==n;i+=n
  else:n=int.from_bytes(patch[i:i+2],'big');d=patch[i+2:i+3]*n;i+=3
  if a+len(d)>len(out):out.extend(b'\xff'*(a+len(d)-len(out)))
  out[a:a+len(d)]=d
 if len(patch)==i+6:out=out[:int.from_bytes(patch[i+3:i+6],'big')]
 return out

def make_ips(src,dst):
 assert len(src)==len(dst);out=bytearray(b'PATCH');i=0
 while i<len(dst):
  if src[i]==dst[i]:i+=1;continue
  a=i;i+=1
  while i<len(dst) and i-a<65535:
   if src[i]==dst[i] and src[i:i+8]==dst[i:i+8]:break
   i+=1
  out.extend(a.to_bytes(3,'big')+(i-a).to_bytes(2,'big')+dst[a:i])
 return out+b'EOF'
def bl(at,target):
 delta=target-(0x08000000+at+4);assert delta%2==0 and -(1<<22)<=delta<(1<<22)
 return struct.pack('<HH',0xf000|((delta>>12)&0x7ff),0xf800|((delta>>1)&0x7ff))
def ptr(x):return struct.pack('<I',x)
def enc(s):
 chars={' ':0,'.':0xad,',':0xb8,'!':0xab,'?':0xac,'\n':0xfe,'\f':0xfb,"'":0xb4}
 return bytes(chars[c] if c in chars else 0xbb+ord(c)-65 if 'A'<=c<='Z' else 0xd5+ord(c)-97 if 'a'<=c<='z' else 0xa1+ord(c)-48 for c in s)+b'\xff'

def build(base,faster,vs,syms,toolprefix,out):
 assert sha(base)==BASE_SHA,'Clean US FireRed 1.1 required'
 assert sha(faster)==FASTER_SHA,'Audited Faster FireRed 1.3.2 required'
 f=ips_apply(base,faster);v=ips_apply(base,vs);assert sha(v)==VS_SHA,'VS patch changed: re-audit required'
 # Apply complete IPS records. Bytewise three-way merges can corrupt restored
 # original bytes embedded in VS code. The VS records own their full ranges.
 b=ips_apply(f,vs)
 # Faster cleared padding which VS reused. Its IPS omits eleven zero bytes
 # that equal vanilla, so direct patch stacking leaves those bytes as FF.
 b[0x2c0e74:0x2c0fe0]=v[0x2c0e74:0x2c0fe0]
 assert sha(b)==VS_SHA, 'Foundation reconciliation changed; re-audit required'
 # Remove VS 1.15x catch multiplier (not part of requested Kaizo rules).
 b[0x2d6d0:0x2d6d4]=f[0x2d6d0:0x2d6d4]
 # External symbols come from a byte-exact FireRed 1.1 decompilation build.
 required=['FlagGet','CheckBagHasItem','GetMonData2','SetMonData','Overworld_MapTypeAllowsTeleportAndFly','CB2_OpenFlyMap','InitRegionMapWithExitCB','SetMainCallback2','CB2_ShowPartyMenuForItemUse','CB2_ReturnToField','FadeInFromBlack','FldEff_UseFlash']
 source=pathlib.Path(__file__).with_name('android_qol.s')
 ld='SECTIONS { . = 0x082c2000; .text : { *(.text) } }\n'+''.join(f'{k if k!="GetMonData2" else "GetMonData"} = 0x{(syms[k]|1):08x};\n' for k in required)
 (out/'hooks.ld').write_text(ld)
 subprocess.run([toolprefix+'as','-mcpu=arm7tdmi','-o',str(out/'hooks.o'),str(source)],check=True)
 subprocess.run([toolprefix+'ld','-T',str(out/'hooks.ld'),'-o',str(out/'hooks.elf'),str(out/'hooks.o')],check=True)
 subprocess.run([toolprefix+'objcopy','-O','binary',str(out/'hooks.elf'),str(out/'hooks.bin')],check=True)
 nm=subprocess.check_output([toolprefix+'nm','-n',str(out/'hooks.elf')],text=True)
 hooks={line.split()[2]:int(line.split()[0],16) for line in nm.splitlines() if len(line.split())==3}
 code=(out/'hooks.bin').read_bytes();assert len(code)<0x1000
 assert b[0x2c2000:0x2c2000+len(code)]==b'\xff'*len(code),'Injection area is not free'
 b[0x2c2000:0x2c2000+len(code)]=code
 def patchbl(a,name,expect):
  assert bytes(b[a:a+4])==bytes.fromhex(expect),f'Hook conflict at {a:x}'
  b[a:a+4]=bl(a,hooks[name])
 patchbl(0x6c0cc,'checkpartymove_hook','00261ce0')
 assert b[0x5c850:0x5c858]==base[0x5c850:0x5c858], 'Surf function already modified'
 b[0x5c850:0x5c858]=bytes.fromhex('004b1847')+ptr(hooks['surf_check']|1)
 patchbl(0xa1cc6,'town_map_init','1ef04df9')
 patchbl(0xa1cf2,'town_map_init','1ef037f9')
 patchbl(0xc525e,'fly_set_callback','3bf77bf9')
 patchbl(0xc526e,'fly_set_callback','3bf773f9')
 patchbl(0x1326b6,'flash_choice','29680548')
 # Lab at map group 4/map 3, x=8,y=5. No changes to starters or battle trigger.
 b[0x54a14]=5;b[0x54a1a]=3;b[0x54a1c]=8
 scriptaddr=0x082c3000
 a=int.from_bytes(b[0x54b80:0x54b84],'little')-0x08000000
 start=a
 while b[a]!=2:
  assert b[a] in (0x29,0x2a,0x16,0x44), f'Unexpected reset opcode {b[a]:x}'
  a+=5 if b[a] in (0x16,0x44) else 3
 script=bytearray(b[start:a]) # preserve Faster reset flags, then add lab state
 for flag in [0x2b]:script+=b'\x2a'+struct.pack('<H',flag) # clearflag
 for var,value in [(0x4055,2),(0x4050,3),(0x4056,1)]:script+=b'\x16'+struct.pack('<HH',var,value)
 script+=b'\x44'+struct.pack('<HH',4,5)+b'\x44'+struct.pack('<HH',1,1)+b'\x02'
 # The original VS later Oak grant now returns to avoid duplicating these balls.
 assert b[0x2c0fd4:0x2c0fde]==bytes.fromhex('44040005004401000100')
 b[0x2c0fd4]=3
 b[0x54b80:0x54b84]=ptr(scriptaddr)
 b[0x2c3000:0x2c3000+len(script)]=script
 # Skip the intro using the existing Faster speech-skip routine with configured names.
 b[0x12ef04:0x12ef08]=ptr(0x08780001)
 b[0x54968:0x54980]=bytes.fromhex('044b1a680021d1740221117502215175704700000c500003')
 # Build existing name loader configuration as exposed by DrMaple's patch editor.
 loader=bytes.fromhex('feb4094a1268094809491318541a0948206009486060094818600948586009482072febc08480047085000034c3a0000a40f0000')
 b[0x780000:0x780000+len(loader)]=loader
 b[0x780034:0x78003c]=enc('WADE').ljust(8,b'\xff');b[0x78003c:0x780044]=enc('BLUE').ljust(8,b'\xff')
 b[0x780044]=0;b[0x780045:0x78004d]=bytes.fromhex('0000005966050800')
 # Both NPCs boost the lead mon, repeatably. Original NPC objects remain in place.
 addr=0x082c3800;textok=addr+0x80;textempty=addr+0xc0
 s=bytearray(b'\x6a\x5a\x23'+ptr(hooks['friendship_boost']|1))
 s+=b'\x21'+struct.pack('<HH',0x800d,0)+b'\x06\x01'+ptr(addr+28)
 s+=b'\x0f\x00'+ptr(textok)+b'\x09\x04\x6c\x02'
 assert len(s)==28
 s+=b'\x0f\x00'+ptr(textempty)+b'\x09\x04\x6c\x02'
 b[addr-0x8000000:addr-0x8000000+len(s)]=s
 for a,t in [(textok,'Your lead POKEMON now has\nmaximum friendship!'),(textempty,'Choose a POKEMON first, then\ncome back to me.')]:
  t=enc(t);b[a-0x8000000:a-0x8000000+len(t)]=t
 for name in ['PalletTown_ProfessorOaksLab_EventScript_Aide3','ViridianCity_EventScript_DreamEaterTutor']:
  a=syms[name]-0x8000000;b[a:a+5]=b'\x05'+ptr(addr)
 # Face the starter table on entering the ready-to-select lab.
 a=syms['PalletTown_ProfessorOaksLab_OnWarp']-0x08000000
 assert b[a:a+4]==bytes.fromhex('55400100')
 b[a+2]=2
 # Base rival remains 4. Kaizo randomizer +50% => 6. Post-randomization helper verifies/fixes.
 for a in [0x23b862,0x23b86a,0x23b872]:assert b[a]==4
 assert len(b)==len(base)
 return b,{'base_sha1':sha(base),'faster_sha1':sha(f),'vs_reference_sha1':sha(v),'output_sha1':sha(b),'hooks':hooks,'injection_size':len(code),'names':{'player':'WADE','rival':'BLUE'},'build':'0.1.0'}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--base',required=True);p.add_argument('--faster',required=True);p.add_argument('--vs',required=True);p.add_argument('--symbols',required=True);p.add_argument('--tools',default='arm-none-eabi-');p.add_argument('--out',default='build');a=p.parse_args()
 out=pathlib.Path(a.out);out.mkdir(parents=True,exist_ok=True)
 b,m=build(pathlib.Path(a.base).read_bytes(),pathlib.Path(a.faster).read_bytes(),pathlib.Path(a.vs).read_bytes(),json.loads(pathlib.Path(a.symbols).read_text()),a.tools,out)
 name='Kaizo_Ironmon_Android_Edition_v0.1.0';(out/(name+'.gba')).write_bytes(b)
 (out/(name+'.ips')).write_bytes(make_ips(pathlib.Path(a.base).read_bytes(),b));(out/'manifest.json').write_text(json.dumps(m,indent=2));print(json.dumps(m,indent=2))
