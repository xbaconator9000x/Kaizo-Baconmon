from pathlib import Path
import sys,json,struct
R=Path(__file__).resolve().parent;ROOT=R.parent;O=ROOT/'output'
sys.path[:0]=[str(ROOT/'fly-update'),str(R/'rom')]
from common import Emu,fixture,FieldEngine,S,info,tasks
from content import ARTICLES,MENUS
ROM=O/'Kaizo_Baconmon_v0.9.4_BASE.gba';V=json.loads((O/'Kaizo_Baconmon_v0.9.4_Validation.json').read_text())['BASE'];NS=json.loads((R/'rom/native-build/symbols.json').read_text())
D=R/'screens';D.mkdir(exist_ok=True);F=R/'fixtures';F.mkdir(exist_ok=True)
results={};shots={}
def task(e,name):return next((i for i in range(16) if e.read8(S['gTasks']+i*40+4) and e.read32(S['gTasks']+i*40)==S[name]),None)
def menu(e):
 i=task(e,'Task_MultichoiceMenu_HandleInput')
 return e.read16(S['gTasks']+i*40+22) if i is not None else None
def shot(e,name):
 p=D/(name+'.png');e.shot(p);shots[name]=str(p)
def call(e,name,*args):
 f=FieldEngine(ROM,emu=e);v=f.call(NS.get(name,S.get(name)),*args);f.sync(e);return v
def finish(e,limit=150):
 for i in range(limit):
  if menu(e) is not None:return i
  e.press(1);e.frames(80)
 raise AssertionError(('No menu',tasks(e)))
def choose(e,i):
 for _ in range(i):e.press(128)
 e.press(1);e.frames(80)
def var(e,i):sb=e.read32(S['gSaveBlock1Ptr']);return e.read16(sb+0x11e0+i*2)
e=fixture(ROM);sb=e.read32(S['gSaveBlock1Ptr']);e.write16(sb+0x296,347)
# Retain actual native item usage and return-to-field callbacks.
e.press(4);e.frames(180);finish(e);assert menu(e)==V['menu_ids']['root'];shot(e,'Nuz-guide_Menu');e.save(F/'root.state')
# Paths are derived from the actual submenu graph, not hard-coded shortcut scripts.
paths={'root':[]};queue=['root']
while queue:
 k=queue.pop(0)
 for i,(_,target) in enumerate(MENUS[k]['items']):
  if target in MENUS and target not in paths:paths[target]=paths[k]+[i];queue.append(target)
assert len(paths)==len(MENUS)
article_checks=[];menu_checks=[]
for k,path in paths.items():
 e.load(F/'root.state')
 for i in path:choose(e,i)
 assert menu(e)==V['menu_ids'][k],(k,menu(e))
 e.save(F/(k+'.state'));menu_checks.append(k)
 if k=='bacon':shot(e,'Baconmon_Menu')
 e.press(2);e.frames(60)
 parent=MENUS[k]['parent'];assert menu(e)==(V['menu_ids'][parent] if parent else None)
 for i,(label,target) in enumerate(MENUS[k]['items']):
  if target is None or target in MENUS:continue
  e.load(F/(k+'.state'));choose(e,i);assert menu(e) is None
  name='Score' if target=='@score' else 'Dungeon_Log' if target=='@dungeon3' else 'Classic_Guide' if target=='classic' else 'Modern_Guide' if target=='modern_split' else 'About' if target=='rom_features' else None
  if name:shot(e,name)
  if target in ['bacon_intro','bacon_changes']:
   e.press(1);e.frames(80);shot(e,'Baconmon_Intro' if target=='bacon_intro' else 'Core_Changes')
  presses=finish(e)
  assert menu(e)==V['menu_ids'][k],(k,target,menu(e))
  article_checks.append(dict(menu=k,article=target,advance_inputs=presses))
 print('checked menu',k,flush=True)
results['navigation']=dict(menus=len(menu_checks),articles=len(article_checks),all_parent_B_routes=True,article_returns=True)
# Explicit Back and Close actions, in addition to B.
for k in ['bacon','modes','dungeons','about']:
 e.load(F/(k+'.state'));choose(e,len(MENUS[k]['items'])-1);assert menu(e)==V['menu_ids'][MENUS[k]['parent']]
e.load(F/'root.state');choose(e,6);assert menu(e) is None and call(e,'ArePlayerFieldControlsLocked')==0
results['explicit_back_close_and_controls_released']=True
# Open from the Bag with actual native input. The fixture's first Start option is Bag.
e.press(8);e.frames(60);e.press(1);e.frames(120);e.press(16);e.frames(80);shot(e,'Bag')
# Native bag key-item order is read only to locate the newly granted item.
f=FieldEngine(ROM,emu=e);p=f.r32(S['gBagPockets']+8);ids=[f.r16(p+4*i) for i in range(30)];index=ids.index(347)
for _ in range(index):e.press(128)
e.press(1);e.frames(80);shot(e,'Bag_Use');e.press(1);e.frames(200);finish(e)
assert menu(e)==V['menu_ids']['root'],(index,ids,tasks(e));shot(e,'Bag_Guide');e.press(2);e.frames(100)
assert call(e,'ArePlayerFieldControlsLocked')==0
results['bag_and_registered_item_open_close']=True
# Persist a nontrivial native score and forfeited visit through real in-game Save.
f=FieldEngine(ROM,emu=e);sb=f.r32(S['gSaveBlock1Ptr']);f.call('VarSet',0x40f0,0);f.b('gPlayerPartyCount',0)
for d in range(10):f.call('VarSet',0x40f0+d,0)
f.call(NS['NG_Init']);f.b('gPlayerPartyCount',1);f.call('FlagSet',0x500+414)
f.call('VarSet',0x40f0+5,1);f.call('VarSet',0x40f0+4,1);f.sync(e);e.frames(100)
before=[var(e,i) for i in range(10)];assert call(e,'NG_Score')==2
# First Star-menu entry Bag, then player, Save (two steps).
e.press(8);e.frames(60);e.press(128);e.press(128);e.press(1);e.frames(90);e.press(1);e.frames(350)
e.shot(D/'Save.png');e.battery_save(F/'test-only.sav');e.done()
e=Emu(ROM);e.battery_load(F/'test-only.sav');e.frames(200);e.press(8);e.press(1);e.frames(600);e.press(8);e.frames(160);e.press(1);e.frames(360);e.press(2);e.frames(200)
after=[var(e,i) for i in range(10)];assert after==before,(before,after,info(e),tasks(e))
assert call(e,'NG_Score')==2 and call(e,'CheckBagHasItem',347,1)==1
results['normal_save_boot_continue_retains_score_visit_log_and_item']=True
# Confirm native Town Map Fly still takes off after the new overworld hook.
e.done()
for mode in [0xbc00,0xbc01]:
 e=fixture(ROM,mode=mode);e.press(4);e.frames(160)
 assert task(e,'Task_FlyMap') is not None
 for _ in range(3):e.press(64)
 e.frames(50);e.press(1);e.frames(650);assert info(e)['map']==[3,1],info(e)
 assert call(e,'ArePlayerFieldControlsLocked')==0;e.done()
results['town_map_fly_regression_both_modes']=True
results['text_layout']=dict(articles=len(ARTICLES),all_injected_texts=len(V['layout']),max_line_pixels=max(x['max_width'] for x in V['layout'].values()),maximum_allowed=204)
results['articles']=article_checks
results['screenshots']=shots
results['limitations']='Desktop mGBA and controlled fixtures. No Android hardware test or complete challenge playthrough.'
(O/'Kaizo_Baconmon_v0.9.4_UI_Tests.json').write_text(json.dumps(results,indent=2)+'\n')
print(json.dumps({k:v for k,v in results.items() if k not in ['articles','screenshots']},indent=2))
