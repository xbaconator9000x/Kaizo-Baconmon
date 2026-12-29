from pathlib import Path
import sys
sys.path.insert(0,'work-v03');sys.path.insert(0,'work-v03/rom-source/tests');sys.path.insert(0,'work-v03/python-tools')
from play import Emu,root
from uc_helpers import Native
from PIL import Image
p=Path('work-v05');f=p/'house-new-fixture.gba';e=Emu(f.resolve());e.load('tutor-offer.state');e.write8(0x02024284+0x54,70)
def shot(name):
 e.shot(name);Image.open(root/(name+'.ppm')).save(p/(name+'.png'))
def check():
 n=Native(f,e);return {item:n.call(134848341,item,2) for item in [289,300,338,339,103,104]}
print('before',check())
# Current state is native three-choice TM offer. Accept TM01, choose party member.
for i in range(8):
 e.press(1,2);e.frames(130);shot('tutor-step-'+str(i));e.save('tutor-step-'+str(i)+'.state')
 print('step',i,check())
e.done()
