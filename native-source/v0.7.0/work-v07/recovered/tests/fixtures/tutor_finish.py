from pathlib import Path
import sys,json
sys.path.insert(0,'work-v03');sys.path.insert(0,'work-v03/rom-source/tests');sys.path.insert(0,'work-v03/python-tools')
from play import Emu,root
from uc_helpers import Native
from PIL import Image
p=Path('work-v05');f=p/'house-new-fixture.gba';e=Emu(f.resolve());e.load('tutor-step-7.state')
def inventory():
 n=Native(f,e);return {str(item):sum(n.call(134848341,item,q)!=0 for q in range(1,4)) for item in [289,300,338,339,103,104]}
def moves():
 n=Native(f,e);return [n.call(134478845,0x02024284,i,0) for i in range(13,17)]
def shot(name):e.shot(name);Image.open(root/(name+'.ppm')).save(p/(name+'.png'))
before=inventory();old=moves();print('before',before,'moves',old,flush=True)
for i in range(12):
 e.press(1,2);e.frames(140);shot('tutor-learn-'+str(i));bag=inventory();print('frame',i,'bag',bag,'moves',moves(),flush=True)
 if bag['289']==1:
  e.frames(100);shot('tutor-paid');break
assert bag==dict(before,**{'289':1}),bag
assert moves()!=old
(p/'tutor-success.json').write_text(json.dumps({'before_items':before,'after_items':bag,'before_moves':old,'after_moves':moves(),'successful_tm01_payment':True},indent=2));e.done()
