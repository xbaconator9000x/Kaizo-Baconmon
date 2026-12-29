"""Generate narrowly scoped FireRed 1.1 hook functions from audited pret source.
No expanded Pokemon/move records, no new abilities and no learnset edits.
"""
from pathlib import Path
import re,json
R=Path(__file__).parent.resolve();S=next((R/'upstream/pret').iterdir())/'src';O=R/'native'
FILES=['pokemon.c','battle_util.c','battle_script_commands.c','battle_main.c']
sources={n:(S/n).read_text() for n in FILES}
def function(name):
 for filename,s in sources.items():
  m=re.search(r'(?m)^((?:static\s+)?(?:inline\s+)?[\w *]+\b'+re.escape(name)+r'\s*\([^;{}]*\))\s*\n\{',s)
  if m:
   start=m.start();begin=s.index('{',m.start());depth=1;i=begin+1
   while depth:
    if s[i]=='{':depth+=1
    elif s[i]=='}':depth-=1
    i+=1
   return s[start:i]
 raise KeyError(name)
# Only these functions are replaced in Modern. Classic dispatch uses the original binary.
selected=['CalculateBaseDamage','AbilityBattleEffects','Cmd_accuracycheck','Cmd_datahpupdate','ChangeStatBuffs','Cmd_settaunt','IsRunningFromBattleImpossible','GetMoveTarget']
includes=[]
for s in sources.values():
 for line in s.splitlines():
  if line.startswith('#include') and 'data/' not in line and 'constants/maps.h' not in line and line not in includes:includes.append(line)
pre='\n'.join(includes)+'''\n#include "constants/flags.h"
#include "constants/battle_string_ids.h"
#include "bacon.h"
'''
# Native helper declarations; static helpers retain their audited original ROM addresses.
protos=[]
for s in sources.values():
 for m in re.finditer(r'(?m)^((?:static\s+)?(?:inline\s+)?(?:bool8|bool32|u8|u16|u32|s8|s16|s32|void|int)\s+\w+\([^;{}]*\))\s*\n\{',s):
  sig=m.group(1).replace('static ','').replace('inline ','')
  if sig+';' not in protos:protos.append(sig+';')
pre+='\n'.join(protos)+'\n'
pre+='''
struct StatFractions {u8 dividend;u8 divisor;};
extern const struct StatFractions sAccuracyStageRatios[];
extern const u8 sHoldEffectToType[][2];
#define STAT_CHANGE_DIDNT_WORK 1
#define STAT_CHANGE_WORKED 0
#define BACON_HOLD_TYPE_COUNT 17
#define SOUND_MOVES_END 0xFFFF
static const u16 sSoundMovesTable[] = {MOVE_GROWL,MOVE_ROAR,MOVE_SING,MOVE_SUPERSONIC,MOVE_SCREECH,MOVE_SNORE,MOVE_UPROAR,MOVE_METAL_SOUND,MOVE_GRASS_WHISTLE,MOVE_HYPER_VOICE,SOUND_MOVES_END};
#define APPLY_STAT_MOD(var,mon,stat,statIndex) {(var)=(stat)*gStatStageRatios[(mon)->statStages[(statIndex)]][0];(var)/=gStatStageRatios[(mon)->statStages[(statIndex)]][1];}
#define ShouldGetStatBadgeBoost(flag,battler) (!(gBattleTypeFlags & (BATTLE_TYPE_LINK|BATTLE_TYPE_EREADER_TRAINER)) && FlagGet(flag) && GetBattlerSide(battler)==B_SIDE_PLAYER)
static bool8 Bacon_Traceable(u8 a){return a!=ABILITY_NONE && a!=ABILITY_TRACE && a!=ABILITY_FORECAST;}
static bool8 Bacon_Spore(void){u16 r;if(IS_BATTLER_OF_TYPE(gBattlerAttacker,TYPE_GRASS))return FALSE;r=Random()%100;if(r>=30)return FALSE;gBattleCommunication[MOVE_EFFECT_BYTE]=MOVE_EFFECT_AFFECTS_USER|(r<11?MOVE_EFFECT_SLEEP:r<20?MOVE_EFFECT_POISON:MOVE_EFFECT_PARALYSIS);return TRUE;}
'''
result=[]
for name in selected:
 f=function(name);f=re.sub(r'^static\s+','',f);f=re.sub(r'\b'+name+r'(?=\()', 'Bacon_'+name,f,count=1)
 if name=='CalculateBaseDamage':
  f=f.replace('ARRAY_COUNT(sHoldEffectToType)','BACON_HOLD_TYPE_COUNT').replace('IS_TYPE_PHYSICAL(type)','(Bacon_MoveCategory(move)==1)').replace('IS_TYPE_SPECIAL(type)','(Bacon_MoveCategory(move)==2)')
  f=f.replace('spAttack /= 2;','{ if(Bacon_MoveCategory(move)==1)attack/=2;else spAttack/=2; }',1)
  f=f.replace('attacker->ability == ABILITY_PLUS && ABILITY_ON_FIELD2(ABILITY_MINUS)','attacker->ability == ABILITY_PLUS && Bacon_PlusMinusPartner(battlerIdAtk)').replace('attacker->ability == ABILITY_MINUS && ABILITY_ON_FIELD2(ABILITY_PLUS)','attacker->ability == ABILITY_MINUS && Bacon_PlusMinusPartner(battlerIdAtk)')
  # Weather and Flash Fire modify physical elemental moves as well as special ones.
  start=f.index('        // Are effects of weather');end=f.rindex('\n    return damage + 2;')
  block=f[start:end];assert block.rstrip().endswith('}')
  f=f[:start]+'    }\n'+block[:block.rfind('    }')]+f[end:]
 elif name=='Cmd_accuracycheck':
  f=f.replace('IS_TYPE_PHYSICAL(type)','(Bacon_MoveCategory(move)==1)')
  f=f.replace('if (gBattleMons[gBattlerTarget].status2 & STATUS2_FORESIGHT)','if ((gBattleMons[gBattlerTarget].status2 & STATUS2_FORESIGHT) || ((gBattleMons[gBattlerAttacker].ability == ABILITY_KEEN_EYE || gBattleMons[gBattlerAttacker].ability == ABILITY_ILLUMINATE) && gBattleMons[gBattlerTarget].statStages[STAT_EVASION] > DEFAULT_STAT_STAGE))')
 elif name=='Cmd_datahpupdate':
  f=f.replace('!IS_TYPE_PHYSICAL(moveType)','(Bacon_MoveCategory(gCurrentMove)==2)').replace('IS_TYPE_PHYSICAL(moveType)','(Bacon_MoveCategory(gCurrentMove)==1)')
  pos=f.index('{')+1;f=f[:pos]+'\n    Bacon_ConfusionSturdy();\n'+f[pos:]
 elif name=='ChangeStatBuffs':
  f=f.replace('gBattleMons[gActiveBattler].ability == ABILITY_KEEN_EYE','(gBattleMons[gActiveBattler].ability == ABILITY_KEEN_EYE || gBattleMons[gActiveBattler].ability == ABILITY_ILLUMINATE)')
 elif name=='Cmd_settaunt':
  f=f.replace('if (gDisableStructs[gBattlerTarget].tauntTimer == 0)','if (gDisableStructs[gBattlerTarget].tauntTimer == 0 && gBattleMons[gBattlerTarget].ability != ABILITY_OBLIVIOUS)')
 elif name=='IsRunningFromBattleImpossible':
  f=f.replace('|| gBattleMons[gActiveBattler].ability == ABILITY_RUN_AWAY)', '|| gBattleMons[gActiveBattler].ability == ABILITY_RUN_AWAY || IS_BATTLER_OF_TYPE(gActiveBattler,TYPE_GHOST))')
  f=f.replace('&& gBattleMons[i].ability == ABILITY_SHADOW_TAG)', '&& gBattleMons[i].ability == ABILITY_SHADOW_TAG && gBattleMons[gActiveBattler].ability != ABILITY_SHADOW_TAG)')
 elif name=='GetMoveTarget':
  # Retain Follow Me priority; broaden Lightning Rod redirection to allies.
  at=f.index('    *(gBattleStruct->moveTarget')
  f=f[:at]+'''    if ((moveTarget==MOVE_TARGET_SELECTED || moveTarget==MOVE_TARGET_RANDOM)
        && !gSideTimers[GetBattlerSide(gBattlerAttacker)^BIT_SIDE].followmeTimer
        && Bacon_EffectiveMoveType(move)==TYPE_ELECTRIC) {
        u8 candidate=Bacon_LightningRodTarget();
        if(candidate<gBattlersCount){targetBattler=candidate;RecordAbilityBattle(candidate,ABILITY_LIGHTNING_ROD);gSpecialStatuses[candidate].lightningRodRedirected=1;}
    }
'''+f[at:]
 elif name=='AbilityBattleEffects':
  # Five-turn ability weather; field/map weather retains its original behaviour.
  for a,weather in [('DRIZZLE','RAIN'),('SAND_STREAM','SANDSTORM'),('DROUGHT','SUN')]:
   a1=f.index('            case ABILITY_'+a+':');a2=f.index('                break;',a1)+len('                break;');part=f[a1:a2]
   part=part.replace('B_WEATHER_'+weather+'_PERMANENT','B_WEATHER_'+weather)
   part=re.sub(r'gBattleWeather = [^;]+;', 'gBattleWeather = B_WEATHER_'+weather+'_TEMPORARY;\n                    gWishFutureKnock.weatherDuration=5;', part, count=1)
   f=f[:a1]+part+f[a2:]
  f=f.replace('maxHP / 16;\n                    if (gBattleMoveDamage == 0)', 'maxHP / 8;\n                    if (gBattleMoveDamage == 0)')
  f=f.replace('(Random() % 3) == 0','(Random() % 100) < 30')
  a=f.index('            case ABILITY_EFFECT_SPORE:');b=f.index('            case ABILITY_POISON_POINT:',a);part=f[a:b];part=part.replace('(Random() % 10) == 0','Bacon_Spore()');d=part.index('                    do\n');e=part.index('                    BattleScriptPushCursor();',d);part=part[:d]+part[e:];f=f[:a]+part+f[b:]
  f=f.replace('moveType == TYPE_ELECTRIC && gBattleMoves[move].power != 0','moveType == TYPE_ELECTRIC').replace('moveType == TYPE_WATER && gBattleMoves[move].power != 0','moveType == TYPE_WATER').replace('moveType == TYPE_FIRE && !(gBattleMons[battler].status1 & STATUS1_FREEZE)','moveType == TYPE_FIRE')
  f=f.replace('if (gBattleStruct->synchronizeMoveEffect == MOVE_EFFECT_TOXIC)\n                    gBattleStruct->synchronizeMoveEffect = MOVE_EFFECT_POISON;', '')
  f=f.replace('&& gBattleMons[battler].hp != 0)\n                {\n                    SET_BATTLER_TYPE', '&& gBattleMons[battler].hp != 0 && gMultiHitCounter <= 1)\n                {\n                    SET_BATTLER_TYPE')
  for target in ['target1','target2']:
   f=f.replace('gBattleMons['+target+'].ability != ABILITY_NONE','Bacon_Traceable(gBattleMons['+target+'].ability)')
  f=f.replace('if (gBattleMons[target1].ability && gBattleMons[target1].hp)','if (Bacon_Traceable(gBattleMons[target1].ability) && gBattleMons[target1].hp)')
  f=f.replace('BattleScript_IntimidateActivatesEnd3','Bacon_BattleScript_IntimidateActivatesEnd3').replace('BattleScript_IntimidateActivates;','Bacon_BattleScript_IntimidateActivates;')
  a=f.index('                case ABILITY_VOLT_ABSORB:');f=f[:a]+'''                case ABILITY_LIGHTNING_ROD:
                    if(moveType==TYPE_ELECTRIC && battler!=gBattlerAttacker){Bacon_ActivateLightningRod(battler);effect=3;}
                    break;
'''+f[a:]
  # Dynamic ability acquisition cures Taunt as well as blocking fresh Taunt attempts.
  a=f.index('        switch (caseID)');f=f[:a]+'''        if((caseID==ABILITYEFFECT_CHECK_OTHER_SIDE || caseID==ABILITYEFFECT_COUNT_OTHER_SIDE || caseID==ABILITYEFFECT_CHECK_FIELD_EXCEPT_BATTLER) && ((ability==ABILITY_SHADOW_TAG && gBattleMons[battler].ability==ABILITY_SHADOW_TAG) || ((ability==ABILITY_SHADOW_TAG || ability==ABILITY_ARENA_TRAP || ability==ABILITY_MAGNET_PULL) && IS_BATTLER_OF_TYPE(battler,TYPE_GHOST))))return 0;
        if(gLastUsedAbility==ABILITY_OBLIVIOUS)gDisableStructs[battler].tauntTimer=0;
'''+f[a:]
  a=f.index('                case ABILITY_RAIN_DISH:');f=f[:a]+'''                case ABILITY_PICKUP:
                    effect=Bacon_Pickup(battler);
                    break;
'''+f[a:]
 result.append(f)
(O/'modern_generated.c').write_text(pre+'\n\n'.join(result)+'\n')
(O/'selected-functions.json').write_text(json.dumps(selected,indent=2)+'\n')
print('Generated',len(result),'modern functions')
