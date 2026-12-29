from pathlib import Path
import sys,json,struct
sys.path.insert(0,'work-v03');sys.path.insert(0,'work-v03/rom-source/tests');sys.path.insert(0,'work-v03/python-tools')
from play import Emu,root
from uc_helpers import Native
from PIL import Image
p=Path('work-v05');f=p/'house-new-fixture.gba';results=[]
def begin(state='tutor-offer.state',level=70):
 e=Emu(f.resolve());e.load(state);e.write8(0x02024284+0x54,level);return e
def shot(e,name):e.shot(name);Image.open(root/(name+'.ppm')).save(p/(name+'.png'))
def bag(e):
 n=Native(f,e);return {str(i):sum(n.call(134848341,i,q)!=0 for q in range(1,4)) for i in [289,300,338,339,103,104]}
def moves(e):
 n=Native(f,e);return [n.call(134478845,0x02024284,i,0) for i in range(13,17)]
def press(e,key,count=1):
 for _ in range(count):e.press(key,2);e.frames(120)
def unchanged(e,name,before,oldmoves):
 after=bag(e);assert after==before,(name,after);assert moves(e)==oldmoves,name
 results.append({'case':name,'no_items_consumed':True,'no_move_changed':True});shot(e,'test-'+name);e.done()
# Explicit B cancellation at payment chooser.
e=begin();before=bag(e);old=moves(e);press(e,2);unchanged(e,'cancel-payment',before,old)
# Party picker cancellation after committing to an offered TM.
e=begin();before=bag(e);old=moves(e);press(e,1,2);press(e,2);unchanged(e,'cancel-party',before,old)
# Next TM visits TM12; cancelling never charges either candidate.
e=begin();before=bag(e);old=moves(e);press(e,128);press(e,1);shot(e,'test-next-tm12-first-page');press(e,1);press(e,2);unchanged(e,'next-tm-cancel',before,old)
# No forgotten moves at level one.
e=begin(level=1);before=bag(e);old=moves(e);press(e,1,3);shot(e,'test-no-forgotten-moves');unchanged(e,'no-forgotten-moves',before,old)
# Eggs rejected, before opening relearn list.
e=begin();n=Native(f,e);n.u.mem_write(0x03007f00,struct.pack('<I',1));n.call(134480785,0x02024284,45,0x03007f00);n.sync(e)
before=bag(e);old=moves(e);press(e,1,3);unchanged(e,'egg',before,old)
# HMs and mushrooms are not payment: remove all TMs using the same encrypted bag layout.
e=begin('tutor-ready.state');sb1=e.read32(0x03005008);sb2=e.read32(0x0300500c);key=e.read32(sb2+0xf20)&0xffff
# Native TM case pocket is SaveBlock1 + 0x0464, 58 item/quantity words; zero IDs preserve HM record.
# Read real layout from GameSettings Lua/pret savedata: TM/HM pocket begins 0x0464.
for i in range(58):
 at=sb1+0x0464+i*4;item=e.read16(at)
 if 289<=item<=338:e.write16(at,0);e.write16(at+2,key)
before=bag(e);assert all(before[str(i)]==0 for i in [289,300,338]),before
old=moves(e);press(e,1,4);unchanged(e,'no-tms-hm-mushrooms-only',before,old)
(p/'tutor-path-results.json').write_text(json.dumps(results,indent=2));print(results)
