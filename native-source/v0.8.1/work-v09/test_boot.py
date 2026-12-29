from pathlib import Path
import sys,json
R=Path(__file__).parent.resolve();sys.path.insert(0,str(R));from emu import Emu
rom=R/'output/Kaizo_Baconmon_v0.8.0_Run001.gba'
e=Emu(rom);e.frames(200);e.press(8);e.press(1);e.frames(600);e.shot(R/'output/Kaizo_Baconmon_v0.8.0_Splash.png');print('Title captured',flush=True);e.press(8);e.frames(140);e.press(1);e.frames(220);e.shot(R/'mode-intro.png');e.save(R/'mode-intro.state');print('Mode intro',flush=True)
e.press(1);e.frames(80);e.shot(R/'mode-menu.png');e.save(R/'mode-menu.state');e.press(128);e.press(1);e.frames(90);e.shot(R/'mode-modern.png');print('modern var',hex(e.read16(e.read32(0x03005008)+0x11FE)),flush=True);e.press(1);e.frames(90);e.save(R/'modern-lab.state');e.shot(R/'modern-lab.png');e.done()
e=Emu(rom);e.load(R/'mode-menu.state');e.press(1);e.frames(90);e.shot(R/'mode-classic.png');print('classic var',hex(e.read16(e.read32(0x03005008)+0x11FE)),flush=True);e.press(1);e.frames(90);e.save(R/'classic-lab.state');e.done()
