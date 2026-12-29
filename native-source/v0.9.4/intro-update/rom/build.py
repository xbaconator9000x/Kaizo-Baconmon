"""Copy-only v0.8.8 -> v0.9.4. Requires GNU Arm Embedded tools and Capstone.

All source ROM hashes are checked. No input ROM or save is opened for writing.
The native code, rule text, menu scripts and modified dialogue are reproducible.
"""
from pathlib import Path
import sys, json, struct, hashlib, subprocess, re,functools,os
R=Path(__file__).resolve().parent;ROOT=R.parent.parent;O=ROOT/'output'
sys.path[:0]=[str(ROOT/'dialogue-audit/python-tools'),str(ROOT/'dialogue-audit'),str(ROOT/'menu-update'),str(ROOT/'menu-update/helpers'),str(R)]
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB
from capstone.arm import ARM_REG_PC
from helpers.build import make_ips,ips_apply
from relearner_upgrade import Script
from content import ARTICLES,MENUS,SOURCES
M={}
for line in (R/'charmap.txt').read_text().splitlines():
 match=re.match(r"^('(?:\\.|[^'])*'|[A-Z_][A-Z_0-9]*)\s*=\s*([A-F0-9]+(?: [A-F0-9]+)*)(?:\s|$)",line)
 if not match:continue
 key,hexd=match.groups();value=bytes.fromhex(hexd)
 if key.startswith("'"):
  key=key[1:-1].replace("\\'", "'")
  if len(key)==1 and ord(key)>0x3000:continue
 else:key='{'+key+'}'
 if key not in M:M[key]=value
M.update({'\\n':b'\xfe','\\p':b'\xfb','\\l':b'\xfa','$':b'\xff'})
TOKENS=sorted(M,key=len,reverse=True)
@functools.lru_cache(maxsize=None)
def encode(s):
 result=bytearray()
 while s:
  key=next((key for key in TOKENS if s.startswith(key)),None)
  if key is None:raise ValueError(s[:40])
  result+=M[key];s=s[len(key):]
 return bytes(result)
S=json.loads((ROOT/'source/work-v09/native/original-symbols.json').read_text())
S['GetMonData']=S['GetMonData2']
TOOL=os.environ.get('BACON_ARM_PREFIX',str(ROOT/'guide-update/toolchain/arm/usr/bin/arm-none-eabi-'))
N=R/'native-build';N.mkdir(exist_ok=True)
sha=lambda b:hashlib.sha256(b).hexdigest()
def strict_ips(src,dst):
 """Never coalesce unchanged gaps: those bytes may contain a different seed."""
 out=bytearray(b'PATCH');i=0
 while i<len(dst):
  if src[i]==dst[i]:i+=1;continue
  start=i
  while i<len(dst) and src[i]!=dst[i] and i-start<65535:i+=1
  out+=start.to_bytes(3,'big')+(i-start).to_bytes(2,'big')+dst[start:i]
 return bytes(out)+b'EOF'
P=json.loads((O/'Kaizo_Baconmon_v0.8.8_Validation.json').read_text())
HOOKS=['OverworldBasic','HealPlayerParty','FlagSet','DoWhiteOut','CreateNPCTrainerParty']
CS=Cs(CS_ARCH_ARM,CS_MODE_THUMB);CS.detail=True
def command(args):return subprocess.check_output([TOOL+args[0]]+list(map(str,args[1:])),text=True)
def normal(s):return s.replace('—','-').replace('–','-').replace('’',"'").replace('“','"').replace('”','"').replace('"',"'")
def packtext(src,s):
 """Native normal-font widths, including a conservative width for names."""
 s=normal(s).replace('\\n','\n').replace('[NEW BOX]','\f').replace('*','(' ,1)
 if s.endswith('*'):s=s[:-1]+')'
 widths=src[S['sFontNormalLatinGlyphWidths']-0x8000000:S['sFontNormalLatinGlyphWidths']-0x8000000+256]
 @functools.lru_cache(maxsize=None)
 def width(t):
  b=encode(t);i=0;w=0
  while i<len(b):
   if b[i]==0xfd:
    var=b[i+1]
    if var==2:w+=14
    elif var==3:w+=14 if 'Trainer groups:' in s else 110
    elif var==4:w+=90
    else:w+=sum(widths[c] for c in encode('WWWWWWW'))
    i+=2
   else:w+=widths[b[i]];i+=1
  return w
 pages=[];lines=[];allwidths=[]
 for paragraph in re.split(r'\n\s*\n|\f',s):
  words=paragraph.split();line=''
  for word in words:
   if width(word)>204:
    if line:lines.append(line);line=''
    for c in word:
     if width(line+c)>204:lines.append(line);line=''
     line+=c
    continue
   candidate=(line+' '+word).strip()
   if line and width(candidate)>204:lines.append(line);line=word
   else:line=candidate
  if line:lines.append(line)
  while lines:
   page=lines[:2];lines=lines[2:];pages.append('\\n'.join(page));allwidths.extend(width(x) for x in page)
 return encode('\\p'.join(pages)+'$'),{'pages':len(pages),'max_width':max(allwidths,default=0),'rendered':'\n[NEW BOX]\n'.join(x.replace('\\n','\n') for x in pages)}
def trampoline(src):
 asm=['.syntax unified','.cpu arm7tdmi','.thumb','.section .text,"ax"'];records=[]
 for name in HOOKS:
  a=S[name]&~1;at=a-0x8000000;ins=[];size=0
  for x in CS.disasm(src[at:at+40],a):
   ins.append(x);size+=x.size
   if size>=8:break
  assert a%4==0
  asm+=['.align 2','.global Original_'+name,'.thumb_func','Original_'+name+':']
  for x in ins:
   if x.mnemonic=='ldr' and x.operands[1].type==3 and x.operands[1].mem.base==ARM_REG_PC:
    atlit=((x.address+4)&~3)+x.operands[1].mem.disp;value=struct.unpack_from('<I',src,atlit-0x8000000)[0]
    asm+=[f'ldr {x.reg_name(x.operands[0].reg)}, ={value:#x}']
   elif x.mnemonic=='bl':
    asm+=['push {r3}',f'ldr r3, ={x.operands[0].imm|1:#x}','mov ip,r3','pop {r3}','bl NG_CallIp']
   else:
    assert x.mnemonic not in ['b','beq','bne'] and not any(o.type==1 and o.reg==ARM_REG_PC for o in x.operands),(name,x.mnemonic)
    asm+=['.hword '+','.join(hex(struct.unpack_from('<H',x.bytes,i)[0]) for i in range(0,len(x.bytes),2))]
  asm+=['push {r3}',f'ldr r3, ={(a+size)|1:#x}','mov ip,r3','pop {r3}','bx ip','.ltorg']
  records.append(dict(name=name,address=a,length=size,original=src[a-0x8000000:a-0x8000000+size].hex()))
 asm+=['.thumb_func','NG_CallIp:','bx ip']
 for i in range(8):asm+=['.global __call_via_r'+str(i),'.thumb_func','__call_via_r'+str(i)+':','bx r'+str(i)]
 (N/'trampolines.s').write_text('\n'.join(asm)+'\n')
 command(['as','-mcpu=arm7tdmi',N/'trampolines.s','-o',N/'trampolines.o'])
 return records
def native(src,extern):
 # Reuse the tested native executable; relocate its immutable string literals.
 # Native logic is unchanged by this text/script-only release.
 old=json.loads((R.parent/'previous-validation.json').read_text())['BASE']
 blob=bytearray((ROOT/'polish-update/rom/native-build/guide.bin').read_bytes())
 original=bytes(blob); replacements=[]
 for key,value in extern.items():
  prior=0x8762000 if key=='NG_GuideScript' else old['text_addresses'][key]
  for at in range(0,len(original)-3,4):
   if struct.unpack_from('<I',original,at)[0]==prior:
    struct.pack_into('<I',blob,at,value);replacements.append((key,at))
 for key in extern:
  assert any(k==key for k,_ in replacements),('Missing native literal',key)
 ns=json.loads((ROOT/'polish-update/rom/native-build/symbols.json').read_text())
 (N/'guide.bin').write_bytes(blob);(N/'symbols.json').write_text(json.dumps(ns,indent=2))
 return bytes(blob),ns,old['hooks']

def upgrade(src):
 out=bytearray(src);cursor=0x762000;allocations=[];layout={};textmap={}
 def alloc(name,data):
  nonlocal cursor
  cursor=(cursor+3)&~3;a=cursor;assert a+len(data)<=0x780000
  assert src[a:a+len(data)]==b'\xff'*len(data),(name,hex(a))
  out[a:a+len(data)]=data;cursor+=len(data);allocations.append(dict(name=name,address=a+0x8000000,bytes=len(data)))
  return a+0x8000000
 sc=Script(0x8762000);sc.label('entry');sc.emit(b'\x6a');sc.message('welcome');sc.go('menu_root')
 menuids={k:67+i for i,k in enumerate(MENUS)}
 # Each article returns to the menu from which it was chosen, including shared pages.
 for k,m in MENUS.items():
  sc.label('menu_'+k);sc.emit(b'\x68\x6f\x00\x00'+bytes([menuids[k],0]))
  for i,(label,target) in enumerate(m['items']):
   destination='exit' if target is None else 'menu_'+target if target in MENUS else f'page_{k}_{i}'
   sc.when(0x800d,i,1,destination)
  sc.go('menu_'+m['parent'] if m['parent'] else 'exit')
  for i,(label,target) in enumerate(m['items']):
   if target is None or target in MENUS:continue
   sc.label(f'page_{k}_{i}')
   if target.startswith('@'):
    if target=='@score':sc.emit(b'\x23');sc.p('NG_BufferScore');sc.message('dynamic_score')
    else:
     d=int(target[-1]);sc.set(0x8004,d);sc.emit(b'\x23');sc.p('NG_BufferDungeon');sc.message('dynamic_dungeon'+str(d))
   else:sc.message('article_'+target)
   sc.go('menu_'+k)
 sc.label('exit');sc.close()
 script=alloc('Nuz-guide script',bytes(sc.data));assert script==sc.base
 def text(name,s):
  b,meta=packtext(src,s);a=alloc(name,b);textmap[name]=a;layout[name]=meta;return a
 text('welcome',ARTICLES['welcome']['text'])
 for key,a in ARTICLES.items():text('article_'+key,a['title']+'\n\n'+a['text'])
 text('dynamic_score','Current score: {STR_VAR_1}/33.\n\nLog: {STR_VAR_2}.\n\nClean so far means no monitored breach has been recorded. It is not proof that every rule was followed.\n\nRead Dungeon checklists for each bonus visit. Old history is unverified. Save normally to keep this record.')
 for i,name in enumerate(['Mt. Moon','S.S. Anne','Rock Tunnel','Silph Co.','Victory Road']):
  text('dynamic_dungeon'+str(i),name+'\n\nTrainer groups: {STR_VAR_1}/{STR_VAR_2}.\n\nVisit: {STR_VAR_3}.\n\nA clean clear needs every required trainer in one visit with no Center-equivalent healing. Unverified or forfeited visits earn no bonus.')
 status={'NG_TextClean':'Clean so far','NG_TextBroken':'Rule break logged','NG_TextEnded':'Run ended','NG_TextUnknown':'Old history unknown','NG_DNotEntered':'Not entered','NG_DProgress':'In progress','NG_DClean':'Clean clear','NG_DForfeit':'Forfeited','NG_DUnknown':'Unverified'}
 for k,v in status.items():text(k,v)
 oldMenu=struct.unpack_from('<I',src,641900)[0]-0x8000000
 table=bytearray(src[oldMenu:oldMenu+67*8])
 for k,m in MENUS.items():
  choices=[]
  for i,(label,target) in enumerate(m['items']):choices.append(text('choice_'+k+'_'+str(i),label))
  a=alloc('choices '+k,b''.join(struct.pack('<II',p,0) for p in choices));table+=struct.pack('<IB3x',a,len(choices))
 menus=alloc('Extended multichoice table',table)
 for at in [641900,643048]:struct.pack_into('<I',out,at,menus)
 desc=alloc('guide_description',encode('Rules and run\\nprogress.\\nA select, B back.$'))
 # Relocate rewritten dialogue, replacing pointer operands rather than adjacent strings.
 edits=json.loads((R/'dialogue-edits.json').read_text());audit=json.loads((O/'Kaizo_Baconmon_Dialogue_Audit.json').read_text());changes=[]
 for e in audit['entries']:
  if e['id'] not in edits:continue
  replacement=text('dialogue_'+e['id'],edits[e['id']]);sites=[]
  for old in e['rom_addresses']:
   old=int(old,16);at=old-0x8000000;b=bytes.fromhex(e['raw_hex']);assert src[at:at+len(b)]==b,(e['id'],'old text')
   needle=struct.pack('<I',old);p=0
   while True:
    p=src.find(needle,p)
    if p<0:break
    struct.pack_into('<I',out,p,replacement);sites.append(p);p+=4
  assert sites,(e['id'],'No live references')
  changes.append(dict(id=e['id'],pointer_sites=sites,address=replacement,**layout['dialogue_'+e['id']]))
 referral=text('friendship_referral',"Try the machine in Oak's lab if you want to make your Pokémon like or hate you more!")
 referral_script=bytes.fromhex('6a5a0f00')+struct.pack('<I',referral)+bytes.fromhex('09046c02')
 friendship_changes=[]
 for at in [0x2c3800,0x71b4c0]:
  friendship_changes.append(dict(address=at+0x8000000,before=src[at:at+len(referral_script)].hex(),after=referral_script.hex()))
  out[at:at+len(referral_script)]=referral_script
 extern={k:textmap[k] for k in status};extern['NG_GuideScript']=script
 blob,ns,hooks=native(src,extern)
 assert src[0x760000:0x760000+len(blob)]==b'\xff'*len(blob)
 out[0x760000:0x760000+len(blob)]=blob
 for h in hooks:
  at=h['address']-0x8000000
  out[at:at+8]=bytes.fromhex('004b1847')+struct.pack('<I',ns['NG_'+h['name']]|1)
 for at,name in sc.fix:
  if name.startswith('NG_'):textmap[name]=ns[name]|1
 resolved=sc.resolve(textmap);out[script-0x8000000:script-0x8000000+len(resolved)]=resolved
 # Reuse a native unused item record, so all pockets and saves keep their layout.
 item=S['gItems']-0x8000000+347*44;fame=S['gItems']-0x8000000+363*44
 assert src[item:item+9]==encode('????????$')
 record=bytearray(src[fame:fame+44]);name=encode('Nuz-guide$');record[:14]=name+bytes(14-len(name))
 struct.pack_into('<HH',record,14,347,0);struct.pack_into('<I',record,20,desc)
 record[24:28]=bytes([1,1,2,4]);struct.pack_into('<I',record,28,ns['NG_ItemUse']|1)
 out[item:item+44]=record
 icon=S['sItemIconTable']-0x8000000;out[icon+347*8:icon+348*8]=src[icon+361*8:icon+362*8]
 # Store level 8 as well as the runtime guard, preserving every other trainer byte.
 levels=[]
 for trainer in [326,327,328]:
  t=S['gTrainers']-0x8000000+40*trainer;party=struct.unpack_from('<I',src,t+36)[0]-0x8000000
  assert src[t+32]==1
  at=party+2;old=src[at];assert old in [4,6]
  out[at]=8;levels.append(dict(trainer=trainer,offset=at,before=old,after=8))
 name_at=S['gNameChoice_Gary']-0x8000000
 assert src[name_at:name_at+5]==bytes.fromhex('d1d5d8d9ff')
 out[name_at:name_at+5]=bytes.fromhex('d1bbbebfff')
 assert out[0x800000:]==src[0x800000:]
 for name,n in [('gSpeciesInfo',412*28),('gBattleMoves',355*12),('gLevelUpLearnsets',412*4),('sTMHMLearnsets',412*8),('gTrainers',743*40)]:
  at=S[name]-0x8000000;assert out[at:at+n]==src[at:at+n],name
 return bytes(out),dict(native_bytes=len(blob),data_end=cursor,allocations=allocations,hooks=hooks,script_labels=sc.labels,menu_ids=menuids,text_addresses=textmap,layout=layout,dialogue=changes,friendship_scripts=friendship_changes,rival_levels=levels,save_vars=['0x40F0','0x40F9'],save_format_changed=False,seed_tables_preserved=True)
def main():
 report={};patch=None
 for variant in ['BASE','Run001','CURRENT_RUN_0006']:
  inp=O/f'Kaizo_Baconmon_v0.8.8_{variant}.gba';src=inp.read_bytes();assert sha(src)==P[variant]['output_sha256']
  dst,m=upgrade(src);out=O/f'Kaizo_Baconmon_v0.9.4_{variant}.gba';out.write_bytes(dst)
  if patch is None:patch=strict_ips(src,dst);(O/'Kaizo_Baconmon_v0.9.4_UPGRADE_FROM_v0.8.8.ips').write_bytes(patch)
  assert bytes(ips_apply(src,patch))==dst
  assert sha(inp.read_bytes())==sha(src)
  report[variant]=dict(input_sha256=sha(src),output_sha256=sha(dst),input_untouched=True,**m)
 (O/'Kaizo_Baconmon_v0.9.4_Validation.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
 print(json.dumps({k:dict(sha256=v['output_sha256'],native=v['native_bytes'],end=hex(v['data_end'])) for k,v in report.items()},indent=2))
if __name__=='__main__':main()
