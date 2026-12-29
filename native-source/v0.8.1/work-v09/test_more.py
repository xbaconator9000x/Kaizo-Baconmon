from pathlib import Path
import sys,json
R=Path(__file__).parent.resolve();sys.path.insert(0,str(R));from test_native import Engine,S
r=R/'output/Kaizo_Baconmon_v0.8.0_BASE.gba';e=Engine(r,True);checks=[]
for move,shield in [(44,1),(247,2)]:
 e.reset();a=e.damage(move);b=e.damage(move,shield);c=e.damage(move,3^shield);assert b<a and c==a,(move,a,b,c)
checks.append('Modern Reflect and Light Screen use the per-move physical/special split.')
for move,weather,positive in [(7,32,True),(127,1,True),(7,1,False),(127,32,False)]:
 e.reset();a=e.damage(move);e.h('gBattleWeather',weather);b=e.damage(move);assert (b>a)==positive,(move,weather,a,b)
checks.append('Rain and sun correctly affect physical Fire Punch and Waterfall damage.')
for move in [7,8]:
 e.reset();a=e.damage(move);e.b(S['gBattleMons']+88+32,47);b=e.damage(move);assert b<a,(move,a,b)
checks.append('Thick Fat reduces physical Fire and Ice damage as well as special damage.')
# Both Plus and Minus boost with either living Plus/Minus partner in doubles.
for own in [57,58]:
 for ally in [57,58]:
  e.reset();e.b('gBattlersCount',4);e.w('gBattleTypeFlags',1);e.b(S['gBattleMons']+32,own);e.b(S['gBattleMons']+176+32,ally);a=e.damage(85);e.h(S['gBattleMons']+176+40,0);b=e.damage(85);assert a>b,(own,ally,a,b)
checks.append('Plus/Minus boost with either living ability partner, excluding fainted partners.')
# A second hit after the first Sturdy survival can KO.
e.reset();e.mon(1,ability=5,hp=1,maxhp=100);e.w('gBattleMoveDamage',50);e.call('Cmd_adjustsetdamage');assert e.r32(S['gBattleMoveDamage'])==50
checks.append('Sturdy does not protect the later hit of a multi-hit attack after HP has fallen.')
(R/'more-results.json').write_text(json.dumps({'passed':checks},indent=2)+'\n');print(checks)
