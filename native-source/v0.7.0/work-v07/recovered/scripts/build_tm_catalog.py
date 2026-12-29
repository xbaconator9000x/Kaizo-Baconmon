from pathlib import Path
import re,struct,json
ROOT=Path('work-v04');pret=ROOT/'research/pret';b=Path('work-v03/output/IronMon_BACON_Edition_v0.2.0_BASE.gba').read_bytes();groups=json.loads((pret/'data/maps/map_groups.json').read_text())
u16=lambda a:struct.unpack_from('<H',b,a)[0]
u32=lambda a:struct.unpack_from('<I',b,a)[0]
ptr=lambda a:u32(a)-0x08000000
# Primitive command lengths from the game's assembler macros, with explicit variable forms.
mac=(pret/'asm/macros/event.inc').read_text();length={};names={}
for match in re.finditer(r'\.macro\s+(\w+)[^\n]*\n(.*?)\.endm',mac,re.S):
 body=match.group(2);m=re.search(r'^\s*\.byte\s+0x([\da-f]+)',body,re.M|re.I)
 if not m:continue
 op=int(m.group(1),16);name=match.group(1)
 if any(x in body for x in ['.if','formatwarp']):continue
 n=0
 for line in body.splitlines():
  line=line.split('@')[0]
  m=re.match(r'\s*\.(byte|2byte|4byte)\s+(.+)',line)
  if m:n+= {'byte':1,'2byte':2,'4byte':4}[m.group(1)]*len(m.group(2).split(','))
  elif re.match(r'\s*map\s',line):n+=2
 if n: length[op]=n;names[op]=name
for op in [0x39,0x3a,0x3b,0x3d,0x3e,0x3f,0x40,0x41,0x79,0xa5,0xa6]:length[op]=8
length[0x3c]=3
length[0x4f]=7;length[0x50]=9;length[0x51]=3;length[0x52]=5;length[0x53]=3;length[0x54]=5
catalog=[];warnings=[]
def add(a,loc,kind,x=None,y=None,guard=None,force=False):
 item=u16(a)
 if force or 289<=item<=338:
  catalog.append(dict(address=0x08000000+a,location=loc,kind=kind,x=x,y=y,guardAddress=0x08000000+guard[0] if guard else None,guard=guard[1] if guard else [],vanillaTm=item-288 if 289<=item<=338 else 0))
def walk(start,loc,x,y):
 todo=[start];seen=set();count=0
 while todo and count<4000:
  a=todo.pop()
  while 0<a<len(b)-32 and a not in seen and count<4000:
   seen.add(a);count+=1;op=b[a]
   if op in (2,3,0x0d):break
   if op in (4,5):
    target=ptr(a+1);todo.append(target)
    if op==5:break
   if op in (6,7):todo.append(ptr(a+2))
   if op in (0x16,0x1a) and 289<=u16(a+3)<=338:
    # Direct item candidates in reachable scripts, includes Game Corner's VAR_TEMP_1.
    add(a+3,loc,'Gift / prize',x,y,(a,list(b[a:a+3])))
   if op==0x44:add(a+1,loc,'Gift',x,y,(a,[op]))
   if op==0x86:
    shop=ptr(a+1)
    if 0<shop<len(b)-80:
     for i in range(40):
      if not u16(shop+i*2):break
      add(shop+i*2,loc,'Shop',x,y,(a,list(b[a:a+5])))
   if op==0x5c:
    typ=b[a+1];lens={0:14,1:18,2:18,3:10,4:18,5:14,6:22,7:18,8:22,9:14}
    n=lens.get(typ)
    if typ in (1,2):todo.append(ptr(a+14))
    if typ in (6,8):todo.append(ptr(a+18))
   else:n=length.get(op)
   if not n:
    warnings.append(dict(location=loc,address=hex(a),opcode=hex(op)));break
   a+=n
for bank,key in enumerate(groups['group_order']):
 for mapnum,name in enumerate(groups[key]):
  meta=json.loads((pret/'data/maps'/name/'map.json').read_text());label=re.sub(r'([a-z])([A-Z])',r'\1 \2',name).replace('_',' · ')
  head=ptr(ptr(0x352718+bank*4)+mapnum*4);events=ptr(head+4)
  if not 0<events<len(b)-20:continue
  count=b[events];objs=ptr(events+4)
  for i in range(count):
   a=objs+24*i;script=ptr(a+16);x=u16(a+4);y=u16(a+6)
   if not 0<script<len(b)-12:continue
   if b[a+1]==92 and b[script:script+3]==b'\x1a\x00\x80' and b[script+5:script+8]==b'\x1a\x01\x80' and b[script+10]==9:
    add(script+3,label,'Field',x,y,(script,[0x1a,0,0x80]))
   # Only trace maps that contain TM gifts / shops in authoritative source.
   source=(pret/'data/maps'/name/'scripts.inc').read_text()
   if 'ITEM_TM' in source:walk(script,label,x,y)
  bg=ptr(events+16)
  for i in range(b[events+3]):
   a=bg+i*12
   if 5<=b[a+5]<=7:add(a+8,label,'Hidden',u16(a),u16(a+2),(a+5,[b[a+5]]))
# Pickup has its own item table, outside map scripts (FireRed only).
pickup=[(139,15),(142,25),(144,35),(149,45),(150,55),(151,65),(152,75),(298,80),(234,85),(92,90),(104,95),(217,96),(218,97),(219,98),(220,99),(221,100)]
# Extract actual source constants rather than assuming the IDs above.
source=(pret/'src/battle_script_commands.c').read_text()
part=source.split('static const struct PickupItem sPickupItems[] =')[1].split('};')[0]
items=json.loads((pret/'src/data/items.json').read_text())
itemIds={item['itemId']:index for index,item in enumerate(items['items'])} if isinstance(items,dict) and 'items' in items else {}
# Pickup table's item/threshold pairs are unique in the audited ROM.
constants=(pret/'include/constants/items.h').read_text()
ids={m[1]:int(m[2]) for m in re.finditer(r'#define\s+(ITEM_\w+)\s+(\d+)\b',constants)}
pairs=[(ids[m[1]],int(m[2])) for m in re.finditer(r'{\s*(ITEM_\w+),\s*(\d+)\s*}',part)]
raw=b''.join(struct.pack('<HBB',item,chance,0) for item,chance in pairs)
a=b.find(raw);assert a>=0 and b.find(raw,a+1)<0,'Pickup table not uniquely located'
for i,(item,chance) in enumerate(pairs):add(a+i*4,'Pickup ability','Pickup',guard=(a+i*4+2,[chance,0]),force=True)
# Avoid repeated gift descriptions and common-script traversal matches.
unique={}
for e in catalog:
 # Two messages referring to the same gift have two offsets; keep both for validation, group UI later.
 unique[(e['address'],e['location'],e['kind'])]=e
entries=sorted(unique.values(),key=lambda e:(e['vanillaTm'],e['location'],e['address']))
assets=ROOT/'android-project/app/src/main/assets/bacon';assets.mkdir(exist_ok=True)
(assets/'tm_locations_firered11.json').write_text(json.dumps(entries,indent=2))
(ROOT/'tm-catalog-audit.json').write_text(json.dumps({'sites':entries,'unknown_commands':warnings,'tm_numbers':sorted(set(e['vanillaTm'] for e in entries if e['vanillaTm'] > 0))},indent=2))
print('sites',len(entries),'TMs',len(set(e['vanillaTm'] for e in entries if e['vanillaTm'] > 0)),'missing',sorted(set(range(1,51))-set(e['vanillaTm'] for e in entries if e['vanillaTm'] > 0)))
print('unknown',warnings[:30]);print('gifts/shops',[(e['vanillaTm'],e['location'],e['kind']) for e in entries if e['kind'] not in ['Field','Hidden']])
