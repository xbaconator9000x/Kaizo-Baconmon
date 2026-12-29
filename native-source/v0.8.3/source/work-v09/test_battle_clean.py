from pathlib import Path
import sys,json,struct
R=Path(__file__).parent.resolve();sys.path.insert(0,str(R));from emu import Emu
from test_native import Engine,S
rom=R/'output/Kaizo_Baconmon_v0.8.0_Run001.gba'
e=Emu(rom);e.load(R/'modern-lab.state');n=Engine(rom,emu=e)
for mon,species in [(S['gPlayerParty'],1),(S['gEnemyParty'],4)]:
 n.call('CreateMon',mon,species,50,31,1,0x12345678,0,0)
 for field,move in [(13,33),(14,0),(15,0),(16,0)]:
  n.h(0x0203F000,move);n.call('SetMonData',mon,field,0x0203F000)
n.b('gPlayerPartyCount',1);n.b('gEnemyPartyCount',1);n.call('StartWildBattle');n.sync(e);e.frames(300);e.shot(R/'battle-enter.png');e.save(R/'battle-enter.state')
for i in range(3):
 e.press(1);e.frames(60);e.shot(R/f'initial-{i}.png');e.save(R/f'initial-{i}.state')
e.done()
