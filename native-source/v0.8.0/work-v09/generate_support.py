from pathlib import Path
import re,json
R=Path(__file__).parent.resolve();P=next((R/'upstream/pret').iterdir());N=R/'native'
moveids={n:int(i) for n,i in re.findall(r'#define\s+(MOVE_\w+)\s+(\d+)',(P/'include/constants/moves.h').read_text())}
s=json.loads((R/'upstream/showdown-moves.json').read_text());cats=[3]*355;seen=set()
for move in s.values():
 i=move.get('num',-1)
 if 1<=i<355:
  cats[i]={'Physical':1,'Special':2,'Status':3}[move['category']];seen.add(i)
assert seen==set(range(1,355)),sorted(set(range(1,355))-seen)
# Status is based on the actual canonical move, never the randomized type or power.
assert cats[moveids['MOVE_BITE']]==1 and cats[moveids['MOVE_SHADOW_BALL']]==2 and cats[moveids['MOVE_HYPER_BEAM']]==2
assert cats[moveids['MOVE_GROWL']]==3
(N/'categories.c').write_text('#include "global.h"\nconst u8 Bacon_Categories[355] = {'+','.join(map(str,cats))+'};\n')
(R/'categories.json').write_text(json.dumps({name:cats[i] for name,i in moveids.items() if i<355},indent=2)+'\n')
# Battle strings use the game's own placeholder expander.
charmap=(P/'charmap.txt').read_text();placeholders={n:bytes.fromhex(h) for n,h in re.findall(r'^(B_\w+)\s*=\s*([A-F0-9 ]+)$',charmap,re.M)}
chars={' ':0,'.':0xAD,',':0xB8,'!':0xAB,'?':0xAC,'\n':0xFE,"'":0xB4,'-':0xAE,':':0xF0,'é':0x1B}
def enc(t):
 out=bytearray()
 for piece in re.split(r'(\{[^}]+\})',t):
  if piece.startswith('{'):out.extend(placeholders[piece[1:-1]])
  else:
   for c in piece:out.append(chars[c] if c in chars else 0xbb+ord(c)-65 if 'A'<=c<='Z' else 0xd5+ord(c)-97 if 'a'<=c<='z' else 0xa1+ord(c)-48)
 return bytes(out)+b'\xff'
texts={'Sturdy':"{B_DEF_NAME_WITH_PREFIX} hung on\nusing {B_DEF_ABILITY}!",'LightningRod':"{B_DEF_NAME_WITH_PREFIX}'s {B_DEF_ABILITY}\nraised its SP. ATK!",'Pickup':"{B_SCR_ACTIVE_NAME_WITH_PREFIX} found\n{B_LAST_ITEM} with {B_SCR_ACTIVE_ABILITY}!"}
(N/'text.c').write_text('#include "global.h"\n'+''.join('const u8 Bacon_Text_'+name+'[] = {'+','.join(map(str,enc(t)))+'};\n' for name,t in texts.items()))
# Reuse the native Intimidate script structure, with only the modern immunities added.
s=(P/'data/battle_scripts_1.s').read_text();intro='#include "constants/battle_script_commands.h"\n'+s[:s.index('\t.include "asm/macros/battle_script.inc"')+len('\t.include "asm/macros/battle_script.inc"')]
a=s.index('BattleScript_IntimidateActivatesEnd3::');b=s.index('\nBattleScript_SturdyPreventsOHKO::',a);part=s[a:b]
part=part.replace('BattleScript_Intimidate','Bacon_BattleScript_Intimidate').replace('BattleScript_DoIntimidate','Bacon_BattleScript_DoIntimidate')
needle='\tjumpifability BS_TARGET, ABILITY_WHITE_SMOKE, Bacon_BattleScript_IntimidateAbilityFail'
assert needle in part
part=part.replace(needle,needle+''.join('\n\tjumpifability BS_TARGET, ABILITY_'+a+', Bacon_BattleScript_IntimidateAbilityFail' for a in ['INNER_FOCUS','OWN_TEMPO','OBLIVIOUS']))
scripts='''
Bacon_BattleScript_Sturdy::
 printstring 0xB000
 waitmessage B_WAIT_TIME_LONG
 return
Bacon_BattleScript_LightningRod_PPLoss::
 ppreduce
Bacon_BattleScript_LightningRod::
 attackstring
 pause B_WAIT_TIME_SHORT
 playanimation BS_TARGET, B_ANIM_STATS_CHANGE, sB_ANIM_ARG1
 printstring 0xB001
 waitmessage B_WAIT_TIME_LONG
 goto BattleScript_MoveEnd
Bacon_BattleScript_LightningRodFull_PPLoss::
 ppreduce
Bacon_BattleScript_LightningRodFull::
 attackstring
 pause B_WAIT_TIME_SHORT
 printstring STRINGID_PKMNSXMADEYUSELESS
 waitmessage B_WAIT_TIME_LONG
 goto BattleScript_MoveEnd
Bacon_BattleScript_Pickup::
 printstring 0xB002
 waitmessage B_WAIT_TIME_LONG
 end3
'''
part=re.sub(r'(\w+)::',r'.global \1\n\1:',part);scripts=re.sub(r'(\w+)::',r'.global \1\n\1:',scripts)
(N/'battle_scripts.S').write_text(intro+'\n#undef sSTATCHANGER\n.set sSTATCHANGER,gBattleScripting+0x1A\n.set TRUE,1\n.set FALSE,0\n.set NULL,0\n.section .rodata.bacon_scripts,"a"\n.align 2\n'+part+scripts)
print('Categories and script support generated')
descriptions={
1:'Attacks may make\nfoes flinch.',2:'Summons rain for\nfive turns.',5:'Survives a hit at\nfull HP with 1 HP.',10:'ELECTRIC moves\nrestore HP.',11:'WATER moves\nrestore HP.',12:'Blocks attraction,\nTAUNT, INTIMIDATE.',16:'Changes type after\nthe final hit.',18:'FIRE moves boost\nits FIRE attacks.',20:'Blocks confusion\nand INTIMIDATE.',23:'Traps foes without\nSHADOW TAG.',24:'Contact hurts foes\nby one eighth HP.',27:'Contact may poison,\nparalyze or sleep.',28:'Reflects status,\nincluding bad poison.',31:'Absorbs ELECTRIC;\nraises SP. ATK.',35:'Blocks accuracy loss.\nIgnores evasion.',36:'Copies an eligible\nability from a foe.',39:'Blocks flinching\nand INTIMIDATE.',45:'Sandstorm lasts\nfive turns.',47:'Halves FIRE and\nICE attack damage.',51:'Blocks accuracy loss.\nIgnores evasion.',53:'Finds items, also\nused battle items.',57:'PLUS or MINUS allies\nboost SP. ATK.',58:'PLUS or MINUS allies\nboost SP. ATK.',70:'Summons sunlight\nfor five turns.'}
text='#include "global.h"\n'
for i,t in descriptions.items():text+='static const u8 Desc'+str(i)+'[] = {'+','.join(map(str,enc(t)))+'};\n'
text+='const u8 *const Bacon_AbilityDescriptions[78] = {'+','.join('Desc'+str(i) if i in descriptions else '0' for i in range(78))+'};\n'
(N/'descriptions.c').write_text(text)
