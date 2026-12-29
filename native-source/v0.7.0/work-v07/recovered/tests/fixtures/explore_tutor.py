from pathlib import Path
import sys,struct,json
sys.path.insert(0,'work-v03');sys.path.insert(0,'work-v03/rom-source/tests');sys.path.insert(0,'work-v03/python-tools')
from play import Emu,root
from uc_helpers import Native
from PIL import Image
p=Path('work-v05');b=bytearray((p/'output/IronMon_BACON_Edition_v0.4.0_Run001.gba').read_bytes());slot=b.find(b'\xff'*64,0x783000);assert slot>=0
b[slot:slot+10]=b'\x3a'+bytes([11,9,255])+struct.pack('<HH',8,4)+b'\x27\x02';f=p/'house-new-fixture.gba';f.write_bytes(b);e=Emu(f.resolve());e.load('ready.state')
for i,v in enumerate((root/'party.bin').read_bytes()):e.write8(0x02024284+i,v)
e.write8(0x02024029,1);n=Native(f,e)
for item in [289,300,338,339,103,104]:print('added',item,n.call(0x08000000+(134848665-0x08000000),item,2))
n.call(0x08069af9,0x08000000+slot);n.sync(e);e.frames(400);e.press(32,2)
def shot(name):
 e.shot(name);Image.open(root/(name+'.ppm')).save(p/(name+'.png'))
shot('house-new');e.save('tutor-ready.state');e.press(1,2);e.frames(90);shot('tutor-intro')
for i in range(4):e.press(1,2);e.frames(70);shot('tutor-dialog-'+str(i))
e.save('tutor-offer.state');e.done()
