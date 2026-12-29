"""Strict v0.6 -> v0.7 presentation upgrade. Preserves all randomized data and saves."""
from pathlib import Path
from PIL import Image
import sys,struct,json,hashlib,shutil
ROOT=Path(__file__).parent.resolve();OLD=ROOT.parent/'work-v07';A=ROOT/'assets';O=ROOT/'output';A.mkdir(exist_ok=True);O.mkdir(exist_ok=True)
sys.path[:0]=[str(OLD),str(OLD/'recovered'),str(OLD/'recovered/rom-source/source')]
import build_release
from build import make_ips,ips_apply
from relearner_upgrade import enc
for name in ['title_layer.png','background_layer.png','footer_layer.png','footer_palette.bin']:shutil.copy2(OLD/'assets'/name,A/name)
# Native sprite, integer scale, binary alpha: every source pixel becomes a 2x2 block.
mon=Image.open(OLD/'recovered/rom-source/title/grumpig.png').convert('RGBA');mon=mon.crop(mon.getbbox()).resize((98,110),Image.Resampling.NEAREST)
hero=Image.new('RGBA',(256,160));hero.alpha_composite(mon,(140,40));hero.save(A/'mascot_layer.png')
logo=Image.open(A/'title_layer.png').convert('RGBA');logo.paste((0,0,0,0),(0,0,256,60))
original=Image.open(OLD/'assets/original_logo_rgba.png').convert('RGBA')
logo.alpha_composite(original.crop((0,0,172,59)).resize((144,49),Image.Resampling.NEAREST),(3,0));logo.save(A/'title_layer.png')
# Neither the character nor its feet overlap the lettering or prompt.
for name in ['title_layer.png','footer_layer.png']:
 layer=Image.open(A/name).convert('RGBA')
 assert not any(x and y for x,y in zip(layer.getchannel('A').getdata(),hero.getchannel('A').getdata())), name
build_release.A=A
original_indexed=build_release.indexed
def exact_sprite_palette(im,n,opaque=False):
 im=im.convert('RGBA');visible=sorted(set(p[:3] for p in im.getdata() if p[3]>=128))
 if not opaque and len(visible)<=n:
  lookup={color:i+1 for i,color in enumerate(visible)}
  return bytes(lookup[p[:3]] if p[3]>=128 else 0 for p in im.getdata()), [(0,0,0)]+visible+[(0,0,0)]*(n-len(visible))
 return original_indexed(im,n,opaque)
build_release.indexed=exact_sprite_palette
payloads,counts=build_release.splash_assets()
oldmanifest=json.loads((OLD/'build-manifest.json').read_text())['BASE']
intro="I'm the MOVE REMINDER.\nI teach forgotten moves.\fMy fee is one TM.\nYou can choose which one.\fShall I help your POKEMON\nremember a move?"
texts={
 'intro':intro,
 'offer':'Give me {2}?\nIt contains {1}.\fUse this TM as payment?',
 'which_mon':'Which POKEMON needs my help?',
 'which_move':'Which move would you like?',
 'paid':'Your POKEMON remembered the move!\nThank you for the {2}.',
 'none_text':'You do not have any TMs.\nBring one and I can help you.',
 'cancel_text':'Come back whenever you like!',
 'egg_text':'An EGG cannot learn moves.',
 'no_moves_text':'That POKEMON has no moves\nI can help it remember.',
 'missing_text':'The move was learned, but your\nchosen TM was not in the Bag.',
}
# Native accented é, FireRed charmap 0x1B. ASCII script encoder otherwise unchanged.
def text_bytes(t):return b'\x1b'.join(enc(x)[:-1] for x in t.replace('POKEMON','POKéMON').split('é'))+b'\xff'
oldtexts=json.loads((OLD/'recovered/tests/relearner-manifest.json').read_text())['injections']
def upgrade(src):
 assert len(src)==0x1000000 and src[0xac:0xb0]==b'BPRE' and src[0xbc]==1
 out=bytearray(src);cursor=0x790000;alloc=[]
 for entry,payload,change in zip(oldmanifest['allocations'][:10],payloads,oldmanifest['pointer_changes']):
  cursor=(cursor+3)&~3;assert src[cursor:cursor+len(payload)]==b'\xff'*len(payload),'Occupied title allocation'
  out[cursor:cursor+len(payload)]=payload;new=0x08000000+cursor
  for site in change['sites']:
   pos=int(site,16);assert struct.unpack_from('<I',src,pos)[0]==int(change['new'],16),'Wrong input version'
   struct.pack_into('<I',out,pos,new)
  alloc.append({'name':entry['name'],'offset':cursor,'length':len(payload)});cursor+=len(payload)
 assert cursor<0x7ff000
 cursor=0x78e000;scriptStart=0x782230;scriptEnd=scriptStart+290
 for name,t in texts.items():
  entry=next(x for x in oldtexts if x['name']=='text '+name);old=struct.pack('<I',0x08000000+entry['offset']);payload=text_bytes(t)
  cursor=(cursor+3)&~3;assert src[cursor:cursor+len(payload)]==b'\xff'*len(payload)
  out[cursor:cursor+len(payload)]=payload;new=struct.pack('<I',0x08000000+cursor);found=0
  for pos in range(scriptStart,scriptEnd-3):
   if src[pos:pos+4]==old:out[pos:pos+4]=new;found+=1
  assert found>=1,name
  alloc.append({'name':'text '+name,'offset':cursor,'length':len(payload)});cursor+=len(payload)
 assert cursor<0x790000
 assert out[0x800000:]==src[0x800000:] and out[0x25d824:0x25e000]==src[0x25d824:0x25e000]
 return bytes(out),{'version':'0.7.0','input_sha256':hashlib.sha256(src).hexdigest(),'output_sha256':hashlib.sha256(out).hexdigest(),'sprite':'native FireRed Grumpig, 2x nearest-neighbour, no invented markings','tile_counts':counts,'allocations':alloc,'modern_mode':'pending; this build retains Classic mechanics'}
manifest={}
for name in ['BASE','Run001']:
 src=(OLD/'output'/f'Kaizo_Baconmon_v0.6.0_{name}.gba').read_bytes();dst,m=upgrade(src)
 (O/f'Kaizo_Baconmon_v0.7.0_{name}.gba').write_bytes(dst);manifest[name]=m
 if name=='BASE':(O/'Kaizo_Baconmon_v0.7.0_UPGRADE_FROM_v0.6.0.ips').write_bytes(make_ips(src,dst))
stem='FireRed_1.1_FasterFireRed_v1.3.2_TEST-0006'
src=(OLD/'output/current-run'/(stem+'.gba')).read_bytes();dst,m=upgrade(src)
(O/'Kaizo_Baconmon_v0.7.0_CURRENT_RUN_0006.gba').write_bytes(dst);manifest['current_run']=m
(O/'Kaizo_Baconmon_v0.7.0_CURRENT_RUN_FROM_ORIGINAL.ips').write_bytes(make_ips((ROOT.parent/'upload'/(stem+'.gba')).read_bytes(),dst))
assert bytes(ips_apply(src,(O/'Kaizo_Baconmon_v0.7.0_UPGRADE_FROM_v0.6.0.ips').read_bytes()))==dst
(ROOT/'rom-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print(json.dumps({k:v['tile_counts'] for k,v in manifest.items()},indent=2))
