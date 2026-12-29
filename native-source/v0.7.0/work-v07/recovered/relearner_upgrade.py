#!/usr/bin/env python3
"""Strict v0.3.0 -> v0.4.0 NPC/script upgrade; never changes randomizer tables."""
from pathlib import Path
import struct,hashlib,json,argparse,sys
ROOT=Path(__file__).parent
# Independently implemented IPS encoder; all patches are against a checked v0.3.0 copy.
def make_ips(src,dst):
 out=bytearray(b'PATCH');i=0
 while i<len(dst):
  if src[i]==dst[i]:i+=1;continue
  at=i;i+=1
  while i<len(dst) and i-at<65535 and not (src[i]==dst[i] and src[i:i+8]==dst[i:i+8]):i+=1
  out+=at.to_bytes(3,'big')+(i-at).to_bytes(2,'big')+dst[at:i]
 return bytes(out)+b'EOF'
def enc(text):
 chars={' ':0,'.':0xad,',':0xb8,'!':0xab,'?':0xac,'\n':0xfe,'\f':0xfb,"'":0xb4,':':0xf0,'(':0x5c,')':0x5d,'-':0xae}
 result=bytearray();i=0
 while i<len(text):
  if text[i:i+3]=='{1}':result+=b'\xfd\x02';i+=3;continue
  if text[i:i+3]=='{2}':result+=b'\xfd\x03';i+=3;continue
  c=text[i];result.append(chars[c] if c in chars else 0xbb+ord(c)-65 if 'A'<=c<='Z' else 0xd5+ord(c)-97 if 'a'<=c<='z' else 0xa1+ord(c)-48);i+=1
 return bytes(result)+b'\xff'
class Script:
 def __init__(self,base):self.base=base;self.data=bytearray();self.labels={};self.fix=[]
 def label(self,name):assert name not in self.labels;self.labels[name]=self.base+len(self.data)
 def emit(self,b):self.data+=b
 def p(self,name):self.fix.append((len(self.data),name));self.emit(bytes(4))
 def go(self,name):self.emit(b'\x05');self.p(name)
 def when(self,var,value,cond,name):self.emit(b'\x21'+struct.pack('<HH',var,value)+b'\x06'+bytes([cond]));self.p(name)
 def set(self,var,value):self.emit(b'\x16'+struct.pack('<HH',var,value))
 def copy(self,var,src):self.emit(b'\x19'+struct.pack('<HH',var,src))
 def special(self,id):self.emit(b'\x25'+struct.pack('<H',id))
 def message(self,name,type=4):self.emit(b'\x0f\x00');self.p(name);self.emit(b'\x09'+bytes([type]))
 def close(self):self.emit(b'\x6c\x02')
 def resolve(self,extra):
  for at,name in self.fix:struct.pack_into('<I',self.data,at,(self.labels|extra)[name])
  return bytes(self.data)
def upgrade(src):
 assert len(src)==16777216 and src[0xac:0xb0]==b'BPRE' and src[0xbc]==1,'US FireRed 1.1 required'
 assert src[0x755386:0x75538b]==bytes.fromhex('0540547508'),'Healed-nurse foundation required'
 assert struct.unpack_from('<I',src,0x78aa8)[0]==0x08780100,'BACON v0.3.0 title required'
 assert src[0x3bc4e4:0x3bc4ec]==bytes.fromhex('01010000c4c43b08'),'Unexpected Fuchsia house events'
 assert src[0x3be690:0x3be698]==bytes.fromhex('0101000070e63b08'),'Unexpected old tutor events'
 assert src[0x3e06b8:0x3e06c0]==bytes.fromhex('88033e0802000000'),'Unexpected mushroom multichoice entry'
 assert src[0x3bc4c4:0x3bc4dc]==bytes.fromhex('011e000004000400030a1100000000000dd9160800000000'),'Original deleter changed'
 out=bytearray(src);cursor=0x782200;records=[]
 def alloc(name,data):
  nonlocal cursor
  cursor=(cursor+3)&~3;address=cursor;assert src[address:address+len(data)]==b'\xff'*len(data),'Injection area is occupied'
  out[address:address+len(data)]=data;cursor+=len(data);records.append({'name':name,'offset':address,'length':len(data)})
  return 0x08000000+address
 # Reserve two native object records; original deleter record preserved byte-exact.
 objects=alloc('Fuchsia NPC objects',bytes(48));scriptAddr=0x08000000+((cursor+3)&~3)
 sc=Script(scriptAddr);sc.label('start');sc.emit(b'\x6a\x5a');sc.set(0x8007,288)
 sc.message('intro',5);sc.when(0x800d,0,1,'cancel')
 sc.label('new_search');sc.set(0x8008,0)
 sc.label('next');sc.emit(b'\x17'+struct.pack('<HH',0x8007,1));sc.when(0x8007,339,4,'wrap');sc.go('check')
 sc.label('wrap');sc.set(0x8007,289)
 sc.label('check');sc.emit(b'\x17'+struct.pack('<HH',0x8008,1));sc.when(0x8008,50,2,'none')
 sc.emit(b'\x47'+struct.pack('<HH',0x8007,1));sc.when(0x800d,0,1,'next')
 sc.copy(0x8004,0x8007);sc.special(406) # BufferTMHMMoveName -> STR_VAR_1
 sc.emit(b'\x80\x01'+struct.pack('<H',0x8007)) # STR_VAR_2 = TM number
 sc.emit(b'\x67');sc.p('offer');sc.emit(b'\x66\x6f\x00\x00\x33\x00') # waitmessage; menu51; B allowed
 sc.when(0x800d,0,1,'choose_mon');sc.when(0x800d,1,1,'new_search');sc.go('cancel')
 sc.label('choose_mon');sc.message('which_mon');sc.special(219);sc.emit(b'\x27')
 sc.when(0x8004,6,4,'cancel');sc.special(328);sc.when(0x800d,1,1,'egg');sc.when(0x8005,0,1,'no_moves')
 sc.message('which_move');sc.special(224);sc.emit(b'\x27');sc.when(0x8004,0,1,'choose_mon')
 # Exactly one TM, strictly after native move-relearner reports success.
 sc.emit(b'\x45'+struct.pack('<HH',0x8007,1));sc.when(0x800d,0,1,'missing_payment')
 sc.emit(b'\x80\x01'+struct.pack('<H',0x8007));sc.message('paid');sc.close()
 for name,msg in [('none','none_text'),('cancel','cancel_text'),('egg','egg_text'),('no_moves','no_moves_text'),('missing_payment','missing_text')]:
  sc.label(name);sc.message(msg);sc.close()
 # Allocate script first with unresolved addresses then text, menu, fixups.
 script=alloc('TM relearner script',bytes(sc.data));assert script==scriptAddr
 texts={
 'intro':'I help POKEMON remember moves.\nOne TM is my fee for each move.\fYou choose the TM to trade.\nI take it only after teaching.\fWould you like my help?',
 'offer':'Trade {2}? It teaches\n{1}.\fChoose this TM as payment?',
 'which_mon':'Which POKEMON should remember\na move?',
 'which_move':'Which move should it remember?',
 'paid':'Your POKEMON learned the move!\nThanks for the {2}.',
 'none_text':'You have no TMs to trade.\nBring one TM, then visit me!',
 'cancel_text':'No problem! Come back anytime.\nNo TM was taken.',
 'egg_text':'I cannot teach a move to an EGG.\nNo TM was taken.',
 'no_moves_text':'That POKEMON has no forgotten\nmoves I can teach. No TM taken.',
 'missing_text':'The move was learned, but your\nchosen TM was not in the Bag.',
 'use':'Use this TM','next_option':'Next TM','cancel_option':'Cancel'}
 textPointers={name:alloc('text '+name,enc(text)) for name,text in texts.items()}
 out[script-0x8000000:script-0x8000000+len(sc.data)]=sc.resolve(textPointers)
 options=alloc('TM payment menu',b''.join(struct.pack('<II',textPointers[key],0) for key in ['use','next_option','cancel_option']))
 first=src[0x3bc4c4:0x3bc4dc];second=bytearray(src[0x3be670:0x3be688]);second[0]=2;struct.pack_into('<HH',second,4,7,4);second[9]=9;struct.pack_into('<I',second,16,script)
 out[objects-0x8000000:objects-0x8000000+48]=first+second
 out[0x3bc4e4]=2;struct.pack_into('<I',out,0x3bc4e8,objects)
 out[0x3be690]=0 # Move the NPC, rather than leaving a second mushroom tutor on Two Island.
 struct.pack_into('<I',out,0x3e06b8,options);out[0x3e06bc]=3
 assert cursor<0x783000
 manifest={'rom_version':'0.4.0','injections':records,'script_labels':sc.labels,'specials':{'ChooseMonForMoveRelearner':219,'TeachMoveRelearnerMove':224,'IsSelectedMonEgg':328,'BufferTMHMMoveName':406},'fuchsia_house':{'group':11,'map':9,'npc_x':7,'npc_y':4,'local_id':2,'facing':'left','chair':'existing right-hand chair'},'old_two_island_npc_removed':True,'dedicated_outside_sign_exists':False,'payment':'one player-selected TM01-TM50 after successful relearn','menu_options':['Use this TM','Next TM','Cancel'],'data_end':cursor,'changed_bytes':sum(a!=b for a,b in zip(src,out))}
 return bytes(out),manifest
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('input',type=Path);p.add_argument('output',type=Path);p.add_argument('--ips',type=Path);p.add_argument('--manifest',type=Path);a=p.parse_args()
 assert a.input.resolve()!=a.output.resolve() and not a.output.exists(),'Choose a separate, new output path'
 src=a.input.read_bytes();dst,m=upgrade(src)
 with a.output.open('xb') as f:f.write(dst)
 if a.ips:
  assert not a.ips.exists();a.ips.write_bytes(make_ips(src,dst))
 if a.manifest:a.manifest.write_text(json.dumps(m,indent=2))
 print(json.dumps(m,indent=2))
