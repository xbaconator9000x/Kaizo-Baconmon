from pathlib import Path
from PIL import Image
import sys,struct,json,hashlib
ROOT=Path(__file__).parent.resolve();OLD=ROOT.parent/'work-v07';sys.path[:0]=[str(OLD),str(OLD/'python-tools'),str(OLD/'recovered/tests/fixtures')]
from emu import Emu
from uc_helpers import Native
O=ROOT/'output';r=O/'Kaizo_Baconmon_v0.7.0_CURRENT_RUN_0006.gba';checks=[]
def fingerprint(e,rom):
 n=Native(rom,e);sb1=e.read32(0x03005008);sb2=e.read32(0x0300500c);key=e.read32(sb2+0xf20);pockets={}
 for name,offset,count in [('items',0x310,42),('keys',0x3b8,30),('balls',0x430,13),('TMs',0x464,58),('berries',0x54c,43)]:
  pockets[name]=[(e.read16(sb1+offset+i*4),e.read16(sb1+offset+i*4+2)^(key&65535)) for i in range(count) if e.read16(sb1+offset+i*4)]
 party=bytes(e.read8(0x02024284+i) for i in range(e.read8(0x02024029)*100))
 return {'party_sha256':hashlib.sha256(party).hexdigest(),'party_count':e.read8(0x02024029),'trainer_identity':bytes(e.read8(sb2+i) for i in range(14)).hex(),'pockets':pockets,'story_flags':[f for f in range(1,0x900) if n.call(0x0806e6e4,f)],'persistent_vars':[n.call(0x0806e57c,v) for v in range(0x4000,0x4100)],'money':e.read32(sb1+0x290)^key,'location':bytes(e.read8(sb1+i) for i in range(6)).hex()}
e=Emu(r);e.battery_load(OLD/'current-fresh.sav');e.load(OLD/'newstate-verified.state');before=fingerprint(e,r)
assert json.loads(json.dumps(before))==json.loads((OLD/'gameplay-fingerprint.json').read_text())
e.frames(60);e.save(ROOT/'current-v07.state');e.shot(ROOT/'resumed.png');e.done();checks.append('Current save-state preserves complete gameplay fingerprint')
e=Emu(r);e.battery_load(OLD/'current-fresh.sav');e.frames(200);e.press(8);e.press(1);e.frames(600);e.press(8);e.frames(140);e.press(1);e.frames(300)
assert fingerprint(e,r)==before;e.done();checks.append('Battery-save Continue preserves complete gameplay fingerprint')
e=Emu(O/'Kaizo_Baconmon_v0.7.0_Run001.gba');e.frames(200);e.press(8);e.press(1);e.frames(600);frames=[]
for i in range(30):
 e.frames(6);e.shot(ROOT/'title-frame.png');frames.append(Image.open(ROOT/'title-frame.png').convert('RGB'))
assert len({x.tobytes() for x in frames})>20
frames[0].resize((960,640),Image.Resampling.NEAREST).save(O/'Kaizo_Baconmon_v0.7.0_Splash.png')
frames[0].save(O/'Kaizo_Baconmon_v0.7.0_Splash_Animated.gif',save_all=True,append_images=frames[1:],duration=100,loop=0)
e.press(8);e.frames(140);e.press(1);e.frames(200);assert [e.read8(e.read32(0x03005008)+i) for i in [4,5]]==[4,3];e.done();checks.append('Animated title and Start reaches starter selection in Oak lab')
# Test fixture: native warp to the Fuchsia relearner, only in an ephemeral emulator copy.
fixture=ROOT/'tutor-fixture.gba';data=bytearray(r.read_bytes());data[0x7ff000:0x7ff009]=b'\x3a'+bytes([11,9,255])+struct.pack('<HH',7,5)+b'\x27';data[0x7ff009]=2;fixture.write_bytes(data)
e=Emu(fixture);e.load(ROOT/'current-v07.state');n=Native(fixture,e);n.call(0x08069af9,0x087ff000);n.sync(e);e.frames(400)
print('house map layout',e.read16(0x02036dfc+0x12))
e.press(64);e.press(1);e.frames(100);e.shot(O/'Kaizo_Baconmon_v0.7.0_Tutor.png');e.save(ROOT/'tutor-first.state');print('intro first screenshot ready')
for i in range(4):
 e.press(1);e.frames(100);e.shot(ROOT/f'tutor-page-{i}.png')
e.done()
(ROOT/'rom-test-results.json').write_text(json.dumps({'passed':checks},indent=2)+'\n');print(json.dumps(checks,indent=2))
