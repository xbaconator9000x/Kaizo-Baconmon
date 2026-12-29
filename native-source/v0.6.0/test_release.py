from pathlib import Path
import sys,struct,zlib,json,hashlib
from PIL import Image,ImageChops
P=Path(__file__).parent;sys.path[:0]=[str(P),str(P/'python-tools'),str(P/'recovered/tests/fixtures')]
from emu import Emu
from uc_helpers import Native
from build_release import patch_state
sys.path.insert(0,str(P/'recovered/rom-source/source'));from build import ips_apply
O=P/'output';R=O/'current-run';stem='FireRed_1.1_FasterFireRed_v1.3.2_TEST-0006';checks=[]
def png_chunks(b):
 i=8;result=[]
 while i<len(b):
  n=struct.unpack_from('>I',b,i)[0];tag=b[i+4:i+8];data=b[i+8:i+8+n];crc=struct.unpack_from('>I',b,i+8+n)[0]
  assert zlib.crc32(tag+data)==crc
  result.append((tag,data));i+=n+12
 return result
def raw_state(b):return zlib.decompress(next(d for t,d in png_chunks(b) if t==b'gbAs'))
def embedded_save(b):return zlib.decompress(next(d[8:] for t,d in png_chunks(b) if t==b'gbAx' and struct.unpack_from('<I',d)[0]==2))
original=Path('upload/'+stem+'.gba').read_bytes();dst=(R/(stem+'.gba')).read_bytes();faster=(P/'faster-reference.gba').read_bytes()
random_bytes=[i for i,(a,b,c) in enumerate(zip(original,faster,dst)) if a!=b and a!=c]
assert random_bytes==[0x23b862,0x23b86a,0x23b872],random_bytes
assert original[0x800000:]==dst[0x800000:]
checks.append({'case':'all_randomized_differences_preserved_except_three_opening_rival_levels_8_to_6','passed':True})
assert bytes(ips_apply(original,(O/'Kaizo_Baconmon_CURRENT_RUN_0006.ips').read_bytes()))==dst
for name in ['BASE','Run001']:
 src=(P/f'hidden-release/IronMon_BACON_Edition_v0.5.0_{name}.gba').read_bytes() if name=='BASE' else bytes(ips_apply((P/'recovered/rom/IronMon_BACON_Edition_v0.4.0_Run001.gba').read_bytes(),(P/'hidden-release/IronMon_BACON_Edition_v0.5.0_UPGRADE_FROM_v0.4.0.ips').read_bytes()))
 assert bytes(ips_apply(src,(O/'Kaizo_Baconmon_v0.6.0_UPGRADE_FROM_BACON_ROM_v0.5.0.ips').read_bytes()))==(O/f'Kaizo_Baconmon_v0.6.0_{name}.gba').read_bytes()
checks.append({'case':'all_three_IPS_roundtrips','passed':True})
oldpng=Path('upload/'+stem+'.ss0').read_bytes();newpng=(R/(stem+'.ss0')).read_bytes();old=raw_state(oldpng);new=raw_state(newpng)
assert old[:8]==new[:8] and old[12:]==new[12:]
assert struct.unpack_from('<I',new,8)[0]==zlib.crc32(dst)
assert embedded_save(newpng)==(R/(stem+'.sav')).read_bytes()
checks.append({'case':'PNG_state_CRCs_valid_live_memory_identical_new_ROM_identity_and_fresh_embedded_battery','passed':True})
def fingerprint(e,rom):
 n=Native(rom,e);sb1=e.read32(0x03005008);sb2=e.read32(0x0300500c);key=e.read32(sb2+0xf20);pockets={}
 for name,offset,count in [('items',0x310,42),('keys',0x3b8,30),('balls',0x430,13),('TMs',0x464,58),('berries',0x54c,43)]:
  pockets[name]=[(e.read16(sb1+offset+i*4),e.read16(sb1+offset+i*4+2)^(key&65535)) for i in range(count) if e.read16(sb1+offset+i*4)]
 party=bytes(e.read8(0x02024284+i) for i in range(e.read8(0x02024029)*100))
 return {'party_sha256':hashlib.sha256(party).hexdigest(),'party_count':e.read8(0x02024029),'trainer_identity':bytes(e.read8(sb2+i) for i in range(14)).hex(),'pockets':pockets,'story_flags':[f for f in range(1,0x900) if n.call(0x0806e6e4,f)],'persistent_vars':[n.call(0x0806e57c,v) for v in range(0x4000,0x4100)],'money':e.read32(sb1+0x290)^key,'location':bytes(e.read8(sb1+i) for i in range(6)).hex()}
srcrom=Path('upload/'+stem+'.gba');e=Emu(srcrom);e.battery_load(P/'current-original.sav');e.load(P/'current.state');before=fingerprint(e,srcrom);e.done()
rom=R/(stem+'.gba');(P/'newstate-verified.state').write_bytes(new)
e=Emu(rom);e.battery_load(R/(stem+'.sav'));e.load(P/'newstate-verified.state');after=fingerprint(e,rom);assert before==after
e.frames(60);e.shot(O/'Kaizo_Baconmon_Current_Run_Resumed.png');e.done()
checks.append({'case':'state_load_preserves_exact_party_trainer_inventory_money_all_story_flags_vars_and_location','passed':True})
e=Emu(rom);e.battery_load(R/(stem+'.sav'));e.frames(200);e.press(8);e.press(1);e.frames(600);e.press(8);e.frames(140);e.shot(P/'continue-menu.png');e.press(1);e.frames(300)
continued=fingerprint(e,rom)
assert continued==before,[(k,before[k],continued[k]) for k in before if before[k]!=continued[k]]
e.shot(P/'battery-continued.png');e.done();checks.append({'case':'fresh_battery_boot_and_Continue_preserve_same_complete_gameplay_fingerprint','passed':True})
# Native title animation: capture 3 seconds at 10fps after fresh boot.
e=Emu(O/'Kaizo_Baconmon_v0.6.0_Run001.gba');e.frames(200);e.press(8);e.press(1);e.frames(600);frames=[]
for i in range(30):
 e.frames(6);path=P/f'frame-{i:02d}.png';e.shot(path);frames.append(Image.open(path).convert('RGB'))
assert len({x.tobytes() for x in frames})>20
frames[0].save(O/'Kaizo_Baconmon_Splash.png');frames[0].save(O/'Kaizo_Baconmon_Splash_Animated.gif',save_all=True,append_images=frames[1:],duration=100,loop=0,optimize=False)
e.press(8);e.frames(140);e.press(1);e.frames(200);assert [e.read8(e.read32(0x03005008)+i) for i in [4,5]]==[4,3];e.done()
checks.append({'case':'fresh_title_has_animated_frames_and_Start_reaches_ready_Oak_lab','passed':True})
# Cry stub supplies species 352 and preserves the native call/return contract.
n=Native(O/'Kaizo_Baconmon_v0.6.0_Run001.gba');from unicorn import UC_HOOK_CODE;from unicorn.arm_const import UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_PC,UC_ARM_REG_LR
seen=[]
def cry(u,a,size,user):
 if a==0x08071e04:seen.append((u.reg_read(UC_ARM_REG_R0),u.reg_read(UC_ARM_REG_R1)));u.reg_write(UC_ARM_REG_PC,u.reg_read(UC_ARM_REG_LR)&~1)
n.u.hook_add(UC_HOOK_CODE,cry);n.call(0x082c0000,6,0);assert seen==[(352,0)]
checks.append({'case':'title_plays_Grumpig_cry_species_352','passed':True})
apk=(P/'downloads/IronMon_BACON_Edition_v0.5.0.apk').read_bytes();assert hashlib.sha256(apk).hexdigest()=='35a2e8aa9527a68e99208b5e2938bac15192fa00446adcd6711ef159c5553d08'
checks.append({'case':'earlier_APK_byte_identical_verified_release','passed':True})
(P/'test-results.json').write_text(json.dumps(checks,indent=2)+'\n');(P/'gameplay-fingerprint.json').write_text(json.dumps(before,indent=2)+'\n');print(json.dumps(checks,indent=2))
