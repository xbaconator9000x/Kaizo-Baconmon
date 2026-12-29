from pathlib import Path
import sys,json,random,re
sys.path.insert(0,'work-v04/python-tools');from lupa import LuaRuntime
lua=LuaRuntime(unpack_returned_tuples=True);g=lua.globals();root=Path('work-v03/research/tracker/ironmon_tracker')
# Load original move and ability definitions, then only the original rating function.
types=['normal','fighting','flying','poison','ground','rock','bug','ghost','steel','unknown','fire','water','grass','electric','psychic','ice','dragon','dark','fairy']
lua.execute('PokemonData={Types={},Evolutions={NONE=0}}; Constants={BLANKLINE="---"}; CustomCode={RomHacks={isPlayingNatDex=function() return false end}}; Utils={}; MiscData={}; GameSettings={}; Resources={}; Drawing={}; Main={}; Options={}')
for t in types:g.PokemonData.Types[t.upper()]=t
g.PokemonData.Types.EMPTY=''
for file in ['data/MoveData.lua','data/AbilityData.lua']:
 try:lua.execute((root/file).read_text())
 except Exception as e:raise RuntimeError((file,str(e)))
# No ROM/hack data in this golden fixture; use the original vanilla move definitions.
lua.execute('MoveData.getNatDexCompatible=function(id) return MoveData.Moves[id] or MoveData.BlankMove end; MoveData.isValid=function(id) return id>=1 and id<=354 end')
utils=(root/'Utils.lua').read_text()
def original_function(text,name,nextmark):
 a=text.index('function '+name);z=text.index(nextmark,a);return text[a:z]
lua.execute(original_function(utils,'Utils.getNatureMultiplier(', '-- Returns',) if False else utils[utils.index('function Utils.getNatureMultiplier('):utils.index('\nend',utils.index('function Utils.getNatureMultiplier('))+4])
lua.execute(utils[utils.index('function Utils.isSTAB('):utils.index('\nend',utils.index('function Utils.isSTAB('))+4])
s=(root/'data/GachaMonData.lua').read_text();lua.execute('GachaMonData={MIN_RATING=0,MAX_RATING=255}')
lua.execute(s[s.index('function GachaMonData.calculateRatingScore('):s.index('\n---Calculates the GachaMon\'s "Battle Power"')])
def table(value):
 if isinstance(value,dict):return lua.table_from({k:table(v) for k,v in value.items()})
 if isinstance(value,list):return lua.table_from([table(x) for x in value])
 return value
rs=json.loads((root/'data/GachaMonRatingSystem.json').read_text())
# GachaMonFileManager.initialize expands ID lists to lookup sets and nature categories.
for rules in rs['Rulesets'].values():
 for key in ['BannedAbilities','BannedMoves','AdjustedMoves']:rules[key]={n:True for n in rules[key]}
rs['Abilities']={int(k):v for k,v in rs['Abilities'].items()};rs['Moves']={int(k):v for k,v in rs['Moves'].items()}
rs['Natures']['Beneficial']={};rs['Natures']['Detrimental']={}
for key,value in list(rs['Natures'].items()):
 if isinstance(value,dict) and 'NatureIds' in value:
  dst=rs['Natures']['Beneficial' if key.startswith('Beneficial') else 'Detrimental']
  for n in value['NatureIds']:dst[n]=value['Points']
g.GachaMonData.RatingsSystem=table(rs)
lua.execute('''PokemonData.getNatDexCompatible=function(id) return Fixture end
PokemonData.getEffectiveness=function(id)
 local result={ [2]={},[4]={} }
 for _,attack in pairs(PokemonData.Types) do
  local chart=MoveData.TypeToEffectiveness[attack] or {}
  local a=chart[Fixture.types[1]] or 1
  local b=Fixture.types[1]==Fixture.types[2] and 1 or chart[Fixture.types[2]] or 1
  if result[a*b] then table.insert(result[a*b],attack) end
 end
 return result
end''')
rng=random.Random(20261014);fixtures=[]
keys={'Standard':'STANDARD','Ultimate':'ULTIMATE','Kaizo':'KAIZO','Survival':'SURVIVAL','SuperKaizo':'SUPER_KAIZO','Subpar':'SUBPAR','Survival Revival':'SURVIVAL_REVIVAL','Ascension1':'ASCENSION_1','Ascension2':'ASCENSION_2','Ascension3':'ASCENSION_3'}
for i in range(600):
 rules=list(keys)[i%len(keys)];ability=[2,10,11,17,18,26,37,40,41,45,47,54,55,69,70,74,14][i%17]
 m=[rng.randint(1,354) for _ in range(4)]
 if i<48:m=[[311,53,57,105],[38,66,36,344],[129,185,325,332],[67,216,175,179]][i%4]
 t1=rng.choice([t for t in range(18) if t!=9]);t2=rng.choice([t for t in range(18) if t!=9]);bst=rng.randint(300,600)
 base=[rng.randint(10,140) for _ in range(6)];actual=[rng.randint(25,200) for _ in range(6)];nature=rng.randint(0,24)
 g.Fixture=table({'types':[types[t1],types[t2]],'bst':bst,'evolution':0})
 card=table({'PokemonId':1,'AbilityId':ability,'Temp':{'MoveIds':m}})
 card.getNature=lua.eval(f'function(self) return {nature} end');card.getStats=lua.eval(f'function(self) return {{atk={actual[1]},spa={actual[3]}}} end')
 g.GachaMonData.rulesetKey=rules
 score=g.GachaMonData.calculateRatingScore(card,table(dict(zip(['hp','atk','def','spa','spd','spe'],base))))
 moves=[]
 for id in m:
  move=g.MoveData.Moves[id];power=int(move.power) if str(move.power).isdigit() else (0 if str(move.power)=='---' else 1)
  moves.append(dict(id=id,power=power,type=types.index(move.type),accuracy=int(move.accuracy) if str(move.accuracy).isdigit() else 0))
 fixtures.append(dict(rules=keys[rules],ability=ability,moves=moves,type1=t1,type2=t2,bst=bst,base=base,stats=actual,nature=nature,score=score))
Path('work-v04/rating-golden.json').write_text(json.dumps(fixtures,indent=2))
# Platform-independent generated fixture test (no filesystem seam needed in Native).
out=Path('work-v04/android-project/tracker-core/src/commonTest/kotlin/hh/game/mgba_android/tracker/data/GachaGoldenTest.kt')
lines=['package hh.game.mgba_android.tracker.data','import kotlin.test.*','import hh.game.mgba_android.tracker.models.*','class GachaGoldenTest {','@Test fun ratingsMatchOriginalLuaVersion2() {']
for i,f in enumerate(fixtures):
 moves=', '.join(f'MoveData({m["id"]},"",1,1,{m["power"]},{m["accuracy"]},{m["type"]})' for m in f['moves'])
 lines.append(f'run {{ val p = fixtureMon({f["ability"]},{f["type1"]},{f["type2"]},{f["bst"]},{f["nature"]},listOf({",".join(map(str,f["base"]))}),listOf({",".join(map(str,f["stats"]))}),listOf({moves})); assertEquals({f["score"]},GachaMonRating.calculateRatingScore(p,GachaMonRuleset.{f["rules"]}),"Lua vector {i}") }}')
lines+=['}','}'];out.write_text('\n'.join(lines)+'\n');print('Lua golden vectors',len(fixtures))
