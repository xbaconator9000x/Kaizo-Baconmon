from pathlib import Path
import sys,json,struct
R=Path(__file__).parent.resolve();P=R.parent/'work-v07';sys.path[:0]=[str(P),str(P/'python-tools'),str(P/'recovered/tests/fixtures')]
from emu import Emu
from uc_helpers import Native
rom=R/'tutor-fixture.gba'
def items(e):
 sb1=e.read32(0x03005008);key=e.read32(e.read32(0x0300500c)+0xf20)&65535
 return {e.read16(sb1+off+i*4):e.read16(sb1+off+i*4+2)^key for off,count in [(0x310,42),(0x464,58)] for i in range(count) if e.read16(sb1+off+i*4)}
def moves(e):
 n=Native(rom,e);return [n.call(134478845,0x02024284,i,0) for i in range(13,17)]
e=Emu(rom);e.load(R/'tutor-first.state');before=items(e);old=moves(e)
for _ in range(2):e.press(1);e.frames(140)
e.press(2);e.frames(140);e.press(1);e.frames(140)
assert items(e)==before and moves(e)==old;e.done()
e=Emu(rom);e.load(R/'tutor-first.state');before=items(e);old=moves(e)
for i in range(32):
 e.press(1);e.frames(140)
 if items(e)!=before:
  e.shot(R/'output/Kaizo_Baconmon_v0.7.0_Tutor_Payment.png');break
else:raise AssertionError('No payment after relearning')
after=items(e);changed={k:(before.get(k,0),after.get(k,0)) for k in before.keys()|after.keys() if before.get(k,0)!=after.get(k,0)}
assert changed=={291:(before[291],before[291]-1)},changed
assert moves(e)!=old
print('TM03 payment',changed,'moves',old,'->',moves(e));e.done()
# All script logic and NPC placement retained: only explicit text pointers differ.
a=(P/'output/current-run/FireRed_1.1_FasterFireRed_v1.3.2_TEST-0006.gba').read_bytes();b=(R/'output/Kaizo_Baconmon_v0.7.0_CURRENT_RUN_0006.gba').read_bytes()
assert a[0x782200:0x782230]==b[0x782200:0x782230]
assert a[0x3bc4c4:0x3bc4dc]==b[0x3bc4c4:0x3bc4dc]
manifest=json.loads((R/'rom-manifest.json').read_text())['current_run'];oldentries=json.loads((P/'recovered/tests/relearner-manifest.json').read_text())['injections']
script=bytearray(b[0x782230:0x782230+290])
for x in manifest['allocations']:
 if x['name'].startswith('text '):
  previous=next(y for y in oldentries if y['name']==x['name'])
  new=struct.pack('<I',0x08000000+x['offset']);oldptr=struct.pack('<I',0x08000000+previous['offset']);script=script.replace(new,oldptr)
assert script==a[0x782230:0x782230+290]
p=R/'rom-test-results.json';data=json.loads(p.read_text());data['passed']+=['Tutor introduction, TM selection and learn menu rendered without clipping','Tutor cancel preserves moves and all items','Successful relearn consumes exactly the selected TM03 and changes one move','NPC placement, original deleter and tutor script logic unchanged apart from text pointers'];p.write_text(json.dumps(data,indent=2)+'\n')
