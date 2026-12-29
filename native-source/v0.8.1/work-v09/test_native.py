from pathlib import Path
import sys,struct,json
R=Path(__file__).parent.resolve();sys.path[:0]=[str(R/'python-tools'),str(R.parent/'work-v07/recovered/tests/fixtures')]
from uc_helpers import Native
from unicorn.arm_const import *
S=json.loads((R/'native/original-symbols.json').read_text());M=json.loads((R/'native/modern-symbols.json').read_text());checks=[]
class Engine(Native):
 def __init__(self,rom,modern=False,emu=None):
  super().__init__(rom,emu);self.mode=modern
  if emu is None:self.reset()
 def b(self,a,v):self.u.mem_write(S.get(a,a) if isinstance(a,str) else a,bytes([v&255]))
 def h(self,a,v):self.u.mem_write(S.get(a,a) if isinstance(a,str) else a,struct.pack('<H',v&65535))
 def w(self,a,v):self.u.mem_write(S.get(a,a) if isinstance(a,str) else a,struct.pack('<I',v&0xffffffff))
 def reset(self):
  self.u.mem_write(0x02000000,bytes(0x40000));self.u.mem_write(0x03000000,bytes(0x8000))
  self.w('gSaveBlock1Ptr',0x02000000);self.w('gSaveBlock2Ptr',0x02004000);self.h(0x020011FE,0xBC01 if self.mode else 0)
  self.w('gBattleStruct',0x02030000);self.w('gBattleResources',0x02030200)
  for i in range(8):self.w(0x02030200+i*4,0x02031000+i*0x200)
  self.b('gBattlersCount',2);self.b('gBattlerAttacker',0);self.b('gBattlerTarget',1);self.b('gActiveBattler',0);self.b('gCritMultiplier',1);self.w('gRngValue',0x12345678)
  for i in range(4):self.b(S['gBattlerPositions']+i,i);self.b(S['gBattlerByTurnOrder']+i,i);self.mon(i)
  self.w('gBattlescriptCurrInstr',0x02035000);self.u.mem_write(0x02035000,bytes([0x0c,0])+bytes(30))
 def mon(self,i,attack=240,spatk=40,ability=0,hp=100,maxhp=100):
  a=S['gBattleMons']+i*88;self.h(a,1)
  for off,v in [(2,attack),(4,120),(6,100),(8,spatk),(10,120),(40,hp),(44,maxhp)]:self.h(a+off,v)
  self.u.mem_write(a+24,bytes([6]*8));self.b(a+32,ability);self.b(a+33,0);self.b(a+34,0);self.b(a+42,50)
 def call(self,name,*args):
  a=S.get(name,M.get(name)) if isinstance(name,str) else name
  for reg in [UC_ARM_REG_R4,UC_ARM_REG_R5,UC_ARM_REG_R6,UC_ARM_REG_R7,UC_ARM_REG_R8,UC_ARM_REG_R9,UC_ARM_REG_R10,UC_ARM_REG_R11]:self.u.reg_write(reg,0x11110000+reg)
  for reg,v in zip([UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3],args):self.u.reg_write(reg,v)
  sp=0x03007D00
  for i,v in enumerate(args[4:]):self.w(sp+i*4,v)
  self.u.reg_write(UC_ARM_REG_SP,sp);self.u.reg_write(UC_ARM_REG_LR,0x080000F1)
  try:self.u.emu_start(a|1,0x080000F0,count=2000000)
  except Exception as e:raise RuntimeError(f'{name}: PC {self.u.reg_read(UC_ARM_REG_PC):x}, {e}')
  assert self.u.reg_read(UC_ARM_REG_PC)==0x080000F0,(name,hex(self.u.reg_read(UC_ARM_REG_PC)))
  for reg in [UC_ARM_REG_R4,UC_ARM_REG_R5,UC_ARM_REG_R6,UC_ARM_REG_R7,UC_ARM_REG_R8,UC_ARM_REG_R9,UC_ARM_REG_R10,UC_ARM_REG_R11]:assert self.u.reg_read(reg)==0x11110000+reg,(name,'callee register',reg,hex(self.u.reg_read(reg)))
  assert self.u.reg_read(UC_ARM_REG_SP)==sp,(name,'stack')
  return self.u.reg_read(UC_ARM_REG_R0)
 def damage(self,move,screen=0):self.h('gCurrentMove',move);return self.call('CalculateBaseDamage',S['gBattleMons'],S['gBattleMons']+88,move,screen,0,0,0,1)
def run_tests():
 old=Engine(R/'downloads/Kaizo_Baconmon_v0.7.0_BASE.gba');classic=Engine(R/'output/Kaizo_Baconmon_v0.8.0_BASE.gba');modern=Engine(R/'output/Kaizo_Baconmon_v0.8.0_BASE.gba',True)
 for move in range(1,355):
  old.reset();classic.reset();a=old.damage(move);b=classic.damage(move);assert a==b,(move,a,b)
 checks.append('All 354 moves: Classic base damage equals the previous ROM; registers and stack preserved')
 print(checks[-1],flush=True)
 values={}
 for move in [44,247,63,7,127]:
  classic.reset();modern.reset();values[move]=(classic.damage(move),modern.damage(move))
 assert values[44][1]>values[44][0]*3,values
 assert values[247][0]>values[247][1]*3,values
 assert values[63][0]>values[63][1]*3,values
 checks.append({'physical_special_damage':values});print(values,flush=True)
 # Actual battle command hooks, including full HP, chipped HP, Substitute, multi-hit and 1-HP species.
 for mode in [False,True]:
  e=modern if mode else classic
  for hp,maxhp,sub in [(100,100,False),(99,100,False),(100,100,True),(1,1,False)]:
   e.reset();e.mon(1,ability=5,hp=hp,maxhp=maxhp);e.h('gCurrentMove',44);e.w('gBattleMoveDamage',200);e.w(S['gBattleMons']+88+80,0x1000000 if sub else 0)
   e.call('Cmd_adjustsetdamage');result=e.r32(S['gBattleMoveDamage']);expected=hp-1 if mode and hp==maxhp and not sub else 200;assert result==expected,(mode,hp,sub,result,expected)
 checks.append('Sturdy only in Modern: full HP survives at 1; chipped HP and Substitute do not; 1-HP Sturdy survives')
 # Read damage categories written for Counter/Mirror Coat.
 for move,physical in [(44,True),(247,False),(45,None)]:
  modern.reset();modern.h('gCurrentMove',move);modern.w('gBattleMoveDamage',20);modern.u.mem_write(0x02035000,b'\x0c\x00');modern.call('Cmd_datahpupdate')
  a=modern.r32(S['gProtectStructs']+16+4);b=modern.r32(S['gProtectStructs']+16+8)
  assert (a,b)==((20,0) if physical is True else (0,20) if physical is False else (0,0)),(move,a,b)
 checks.append('Counter/Mirror Coat damage bookkeeping follows move categories; status moves are excluded')
 # Lightning Rod blocks damaging and status Electric moves; stages cap at +6.
 for move,stage in [(85,6),(86,6),(85,12)]:
  modern.reset();modern.mon(1,ability=31);modern.b(S['gBattleMons']+88+24+4,stage);modern.h('gCurrentMove',move);result=modern.call('AbilityBattleEffects',3,1,0,0,move)
  assert result!=0 and modern.u.mem_read(S['gBattleMons']+88+24+4,1)[0]==min(12,stage+1),(move,stage,result)
 checks.append('Lightning Rod absorbs Thunderbolt and Thunder Wave, raises Sp. Atk and respects the stage cap')
 # Weather activation contains temporary flags and native five-turn timer.
 for ability,weather in [(2,1),(45,8),(70,32)]:
  modern.reset();modern.mon(0,ability=ability);r=modern.call('AbilityBattleEffects',0,0,0,0,0);assert r!=0
  assert modern.r16(S['gBattleWeather'])==weather,(ability,modern.r16(S['gBattleWeather']))
  assert modern.u.mem_read(S['gWishFutureKnock']+40,1)[0]==5
 checks.append('Drizzle, Sand Stream and Drought start five-turn temporary weather')
 (R/'native-test-results.json').write_text(json.dumps({'passed':checks},indent=2)+'\n');print(json.dumps(checks,indent=2))

if __name__ == "__main__":run_tests()
