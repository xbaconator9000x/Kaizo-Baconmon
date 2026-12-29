from pathlib import Path
import sys,json,struct
sys.path.insert(0,'work-v03');sys.path.insert(0,'work-v03/rom-source/tests');sys.path.insert(0,'work-v03/python-tools')
from play import Emu,root
from uc_helpers import Native
from PIL import Image
p=Path('work-v05');f=p/'house-new-fixture.gba';results=[]
def begin(state):e=Emu(f.resolve());e.load(state);e.write8(0x02024284+0x54,70);return e
def press(e,key,n=1):
 for _ in range(n):e.press(key,2);e.frames(140)
def bag(e):
 n=Native(f,e);return {str(i):sum(n.call(134848341,i,q)!=0 for q in range(1,4)) for i in [289,300,338,339,103,104]}
def moves(e):
 n=Native(f,e);return [n.call(134478845,0x02024284,i,0) for i in range(13,17)]
def shot(e,name):e.shot(name);Image.open(root/(name+'.ppm')).save(p/(name+'.png'))
e=begin('tutor-step-3.state');before=bag(e);old=moves(e)
press(e,2);shot(e,'test-give-up');press(e,1);press(e,1);press(e,2);shot(e,'test-cancel-relearn')
assert before==bag(e) and old==moves(e);results.append({'case':'cancel-native-relearn-menu','no_items_consumed':True,'no_move_changed':True});e.done()
e=begin('tutor-offer.state');before=bag(e);old=moves(e)
press(e,128);press(e,1);press(e,1) # next TM then next page shows three choices again
for i in range(18):
 press(e,1)
 if bag(e)['300']==1:break
assert bag(e)==dict(before,**{'300':1}),bag(e);assert moves(e)!=old
shot(e,'test-paid-tm12');results.append({'case':'chosen-tm12-success','before_items':before,'after_items':bag(e),'before_moves':old,'after_moves':moves(e)});e.done()
# Original Move Deleter still responds from his unchanged object script.
b=bytearray(f.read_bytes());slot=0x783000;b[slot:slot+10]=b'\x3a'+bytes([11,9,255])+struct.pack('<HH',3,4)+b'\x27\x02'
fixture=p/'deleter-control-fixture.gba';fixture.write_bytes(b);e=Emu(fixture.resolve());e.load('ready.state')
for i,v in enumerate((root/'party.bin').read_bytes()):e.write8(0x02024284+i,v)
e.write8(0x02024029,1);n=Native(fixture,e);n.call(0x08069af9,0x08783000);n.sync(e);e.frames(400);press(e,16);press(e,1);shot(e,'test-original-deleter');e.done()
(p/'tutor-more-results.json').write_text(json.dumps(results,indent=2));print(results)
