from pathlib import Path
import sys,json,struct
R=Path(__file__).parent;ROOT=R.parent;sys.path[:0]=[str(ROOT/'fly-update')]
from common import fixture,FieldEngine,S
ROM=ROOT/'output/Kaizo_Baconmon_v0.9.3_BASE.gba';D=R/'screens';D.mkdir(exist_ok=True)
results=[]
for name,address in [('Lab aide',0x8169ebe),('Viridian outdoors',0x8165b68),('Viridian house',0x871b4c0)]:
 e=fixture(ROM);f=FieldEngine(ROM,emu=e)
 f.b(0x0203f000,77);f.call('SetMonData',S['gPlayerParty'],32,0x0203f000)
 before=f.call('GetMonData2',S['gPlayerParty'],32,0)
 f.call('ScriptContext_SetupScript',address);f.sync(e);e.frames(180)
 e.shot(D/(name.replace(' ','_')+'.png'))
 for _ in range(8):e.press(1);e.frames(70)
 f=FieldEngine(ROM,emu=e);after=f.call('GetMonData2',S['gPlayerParty'],32,0)
 assert before==after==77,(name,before,after)
 assert f.call('ArePlayerFieldControlsLocked')==0
 results.append(dict(npc=name,before=before,after=after,controls_released=True));e.done()
# Drive the actual machine script and menu in each direction.
old=json.loads((ROOT/'Kaizo_Baconmon_v0.8.6_Validation.json').read_text())['BASE']
for index,expected in [(0,255),(1,0),(2,77)]:
 e=fixture(ROM);f=FieldEngine(ROM,emu=e);f.b(0x0203f000,77);f.call('SetMonData',S['gPlayerParty'],32,0x0203f000)
 f.call('ScriptContext_SetupScript',old['script_address']);f.sync(e);e.frames(120)
 e.shot(D/("Machine_option_"+str(index)+".png"))
 for _ in range(index):e.press(128)
 e.press(1);e.frames(80)
 for _ in range(5):e.press(1);e.frames(60)
 f=FieldEngine(ROM,emu=e);value=f.call('GetMonData2',S['gPlayerParty'],32,0)
 assert value==expected,(index,value,expected)
 results.append(dict(machine_option=index,friendship=value));e.done()
(ROOT/'output/Kaizo_Baconmon_v0.9.3_Friendship_Tests.json').write_text(json.dumps(results,indent=2))
print(json.dumps(results,indent=2))
