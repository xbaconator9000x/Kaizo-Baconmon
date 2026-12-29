from pathlib import Path
import sys,json,shutil
R=Path(__file__).parent.resolve();sys.path.insert(0,str(R));from emu import Emu
from test_native import S,M
rom=R/'output/Kaizo_Baconmon_v0.8.0_Run001.gba';e=Emu(rom);e.load(R/'initial-2.state');a=S['gBattleMons'];b=a+88
assert e.read16(a+40)==e.read16(a+44)==155
for i in range(4):e.write16(b+12+i*2,33);e.write8(b+36+i,20)
e.write8(a+32,5);e.write16(a+6,20);e.write16(b+2,1000);e.write16(b+6,400);e.write32(S['gRngValue'],0x12345678)
e.press(1)
found=False
for i in range(65):
 e.frames(8)
 if e.read16(a+40)==1 and M['Bacon_BattleScript_Sturdy'] <= e.read32(S['gBattlescriptCurrInstr']) < M['Bacon_BattleScript_Sturdy']+20 and not found:
  e.frames(24);e.shot(R/'output/Kaizo_Baconmon_v0.8.0_Modern_Sturdy.png');found=True
 if found and i>50:break
assert found,'Sturdy did not trigger';e.frames(30);e.save(R/'clean-sturdy.state');e.done()
(R/'battle-results.json').write_text(json.dumps({'passed':['Modern full battle: a full-HP Sturdy Bulbasaur survived a lethal Tackle at exactly 1/155 HP, including the native ability message.'],'fixture':'Temporary emulator RAM overrides: Sturdy, enemy Attack1000 and Speed400. Release ROM unchanged.'},indent=2)+'\n')
