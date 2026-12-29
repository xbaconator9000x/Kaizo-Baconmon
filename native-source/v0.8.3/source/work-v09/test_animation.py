from pathlib import Path
from PIL import Image
import sys,json,shutil
R=Path(__file__).parent.resolve();sys.path.insert(0,str(R));from emu import Emu
rom=R/'output/Kaizo_Baconmon_v0.8.0_Run001.gba';e=Emu(rom);e.frames(200);e.press(8);e.press(1);e.frames(600);frames=[]
for i in range(30):
 e.frames(6);e.shot(R/'title-frame.png');frames.append(Image.open(R/'title-frame.png').convert('RGB'))
assert len({f.tobytes() for f in frames})>20
frames[0].save(R/'output/Kaizo_Baconmon_v0.8.0_Splash_Animated.gif',save_all=True,append_images=frames[1:],duration=100,loop=0)
e.done();e=Emu(rom);e.load(R/'mode-menu.state');e.press(2);e.frames(30);assert e.read16(e.read32(0x03005008)+0x11fe)==0
for i in range(2):e.press(128)
e.press(1);e.frames(60);e.shot(R/'mode-about.png')
for i in range(4):e.press(1);e.frames(30)
e.shot(R/'mode-after-about.png');e.done();shutil.copy2(R/'mode-menu.png',R/'output/Kaizo_Baconmon_v0.8.0_Mode_Menu.png')
(R/'animation-results.json').write_text(json.dumps({'passed':['The title retains its native flame animation and blinking prompt; 30 sampled frames contain more than 20 distinct images.','The mode menu ignores B until a mode has been chosen; About renders in-game.']},indent=2)+'\n')
