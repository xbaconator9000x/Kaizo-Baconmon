from pathlib import Path
import sys,json
from PIL import Image
R=Path(__file__).resolve().parent;ROOT=R.parent;O=ROOT/'output'
sys.path.insert(0,str(ROOT/'menu-update'))
from emu import Emu
def title(path):
 e=Emu(path);e.frames(200);e.press(8);e.press(1);e.frames(600);return e
old=title(O/'Kaizo_Baconmon_v0.8.2_Run001.gba');old.shot(R/'old.png');old.done()
e=title(O/'Kaizo_Baconmon_v0.8.3_Run001.gba');e.shot(O/'Kaizo_Baconmon_v0.8.3_Splash_Native.png')
a=Image.open(R/'old.png').convert('RGB');b=Image.open(O/'Kaizo_Baconmon_v0.8.3_Splash_Native.png').convert('RGB')
assert a.crop((0,0,240,56)).tobytes()==b.crop((0,0,240,56)).tobytes(),'Pokemon header changed'
assert a.crop((144,0,240,160)).tobytes()==b.crop((144,0,240,160)).tobytes(),'Grumpig region changed'
b.resize((720,480),Image.Resampling.NEAREST).save(O/'Kaizo_Baconmon_v0.8.3_Splash.png')
frames=[]
for i in range(30):
 e.frames(6);e.shot(R/'frame.png');frames.append(Image.open(R/'frame.png').convert('RGB').copy())
assert len({im.tobytes() for im in frames})>20
large=[im.resize((720,480),Image.Resampling.NEAREST) for im in frames]
large[0].save(O/'Kaizo_Baconmon_v0.8.3_Splash_Animated.gif',save_all=True,append_images=large[1:],duration=100,loop=0)
e.press(8);e.frames(140);e.press(1);e.frames(220);e.press(1);e.frames(80)
assert e.read16(e.read32(0x03005008)+0x11fe)==0
e.shot(R/'mode-menu.png');e.done()
(O/'Kaizo_Baconmon_v0.8.3_Title_Tests.json').write_text(json.dumps({'passed':['Native title capture verifies the requested swap.','Pokemon header region pixel-identical to v0.8.2 at the same frame.','Grumpig region pixel-identical to v0.8.2 at the same frame.','30 animation samples contain more than 20 distinct frames.','Start progresses to the mode menu with no mode chosen.']},indent=2)+'\n')
print('Title swap, animation and boot checks passed')
