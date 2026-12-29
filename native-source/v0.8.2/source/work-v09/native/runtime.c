#include "global.h"
#include "battle.h"
#include "util.h"
#include "pokemon.h"

#include "battle_scripts.h"
#include "battle_message.h"
#include "battle_controllers.h"
#include "event_data.h"
#include "battle_ai_script_commands.h"
u8 GetBattlerAtPosition(u8);
u8 GetBattlerPosition(u8);
#include "item.h"
#include "random.h"
#include "constants/abilities.h"
#include "constants/moves.h"
#include "constants/items.h"
#include "constants/hold_effects.h"
#include "constants/battle_script_commands.h"
#include "constants/battle_string_ids.h"
#include "bacon.h"
// Use only the original engine's unused, zero-initialised battle padding.
// No save/party structure is enlarged and no hard-coded heap address is reserved.
struct BaconBattle {u8 sturdy;u8 sequence;u16 consumed[4];u8 turns[4];u8 order[4];};
STATIC_ASSERT(sizeof(struct BaconBattle)<=0x1c,bacon_battle_fits_padding);
static struct BaconBattle *State(void){return (void*)gBattleStruct->padding_1E4;}
bool8 Bacon_IsModern(void){u32 p=(u32)gSaveBlock1Ptr;return p>=0x02000000 && p<=0x0203C000 && VarGet(BACON_MODE_VAR)==BACON_MODERN;}
u8 Bacon_MoveCategory(u16 move){return move<355?Bacon_Categories[move]:3;}
bool8 Bacon_PlusMinusPartner(u8 b){u8 p=GetBattlerAtPosition(GetBattlerPosition(b)^BIT_FLANK);return (gBattleTypeFlags&BATTLE_TYPE_DOUBLE)&&p<gBattlersCount&&gBattleMons[p].hp&&!(gAbsentBattlerFlags&gBitTable[p])&&(gBattleMons[p].ability==ABILITY_PLUS||gBattleMons[p].ability==ABILITY_MINUS);}
u8 Bacon_EffectiveMoveType(u16 m){
 if(m==MOVE_HIDDEN_POWER){struct BattlePokemon *b=&gBattleMons[gBattlerAttacker];u8 t=(b->hpIV&1)|((b->attackIV&1)<<1)|((b->defenseIV&1)<<2)|((b->speedIV&1)<<3)|((b->spAttackIV&1)<<4)|((b->spDefenseIV&1)<<5);t=t*15/63+1;return t>=TYPE_MYSTERY?t+1:t;}
 if(m==MOVE_WEATHER_BALL){if(gBattleWeather&B_WEATHER_RAIN)return TYPE_WATER;if(gBattleWeather&B_WEATHER_SUN)return TYPE_FIRE;if(gBattleWeather&B_WEATHER_SANDSTORM)return TYPE_ROCK;if(gBattleWeather&B_WEATHER_HAIL)return TYPE_ICE;}
 return gBattleMoves[m].type;
}
u8 Bacon_LightningRodTarget(void){u8 i,b;for(i=0;i<gBattlersCount;i++){b=gBattlerByTurnOrder[i];if(b<gBattlersCount&&b!=gBattlerAttacker&&gBattleMons[b].hp&&!(gAbsentBattlerFlags&gBitTable[b])&&gBattleMons[b].ability==ABILITY_LIGHTNING_ROD)return b;}return 0xff;}
void Bacon_ActivateLightningRod(u8 b){
 bool8 loss=!gProtectStructs[gBattlerAttacker].notFirstStrike;
 gLastUsedAbility=ABILITY_LIGHTNING_ROD;gBattleScripting.battler=b;gMoveResultFlags|=MOVE_RESULT_DOESNT_AFFECT_FOE;RecordAbilityBattle(b,ABILITY_LIGHTNING_ROD);
 if(gBattleMons[b].statStages[STAT_SPATK]<MAX_STAT_STAGE){gBattleMons[b].statStages[STAT_SPATK]++;gBattleScripting.animArg1=14+STAT_SPATK;gBattleScripting.animArg2=0;gBattlescriptCurrInstr=loss?Bacon_BattleScript_LightningRod_PPLoss:Bacon_BattleScript_LightningRod;}
 else gBattlescriptCurrInstr=loss?Bacon_BattleScript_LightningRodFull_PPLoss:Bacon_BattleScript_LightningRodFull;
}
static void Sturdy(u8 b){
 if(b<gBattlersCount&&gBattleMons[b].ability==ABILITY_STURDY&&gBattleMons[b].hp&&gBattleMons[b].hp==gBattleMons[b].maxHP&&gBattleMoveDamage>=gBattleMons[b].hp&&!(gBattleMons[b].status2&STATUS2_SUBSTITUTE)){
  gBattleMoveDamage=gBattleMons[b].hp-1;gMoveResultFlags|=MOVE_RESULT_FOE_ENDURED;gLastUsedAbility=ABILITY_STURDY;State()->sturdy|=gBitTable[b];RecordAbilityBattle(b,ABILITY_STURDY);
 }
}
void Bacon_ConfusionSturdy(void){u8 b=GetBattlerForBattleScript(gBattlescriptCurrInstr[1]);if(gProtectStructs[b].confusionSelfDmg)Sturdy(b);}
extern void Original_Cmd_adjustnormaldamage(void),Original_Cmd_adjustnormaldamage2(void),Original_Cmd_adjustsetdamage(void),Original_Cmd_resultmessage(void),Original_Cmd_removeitem(void);
void Bacon_Cmd_adjustnormaldamage(void){Original_Cmd_adjustnormaldamage();Sturdy(gBattlerTarget);}
void Bacon_Cmd_adjustnormaldamage2(void){Original_Cmd_adjustnormaldamage2();Sturdy(gBattlerTarget);}
void Bacon_Cmd_adjustsetdamage(void){Original_Cmd_adjustsetdamage();Sturdy(gBattlerTarget);}
void Bacon_Cmd_resultmessage(void){
 if(!gBattleControllerExecFlags&&(State()->sturdy&gBitTable[gBattlerTarget])){State()->sturdy&=~gBitTable[gBattlerTarget];gMoveResultFlags&=~MOVE_RESULT_FOE_ENDURED;gLastUsedAbility=ABILITY_STURDY;BattleScriptPushCursor();gBattlescriptCurrInstr=Bacon_BattleScript_Sturdy;return;}Original_Cmd_resultmessage();
}
void Bacon_Cmd_removeitem(void){u8 b=GetBattlerForBattleScript(gBattlescriptCurrInstr[1]);u16 item=gBattleMons[b].item;u8 h=ItemId_GetHoldEffect(item);Original_Cmd_removeitem();if(item&&(ItemId_GetPocket(item)==POCKET_BERRY_POUCH||h==HOLD_EFFECT_RESTORE_STATS||h==HOLD_EFFECT_CURE_ATTRACT)){State()->consumed[b]=item;State()->turns[b]=gBattleResults.battleTurnCounter+1;State()->order[b]=++State()->sequence;}}
u8 Bacon_Pickup(u8 b){
 u8 i,c=0xff,last=0;if(gBattleMons[b].item)return 0;
 for(i=0;i<gBattlersCount;i++)if((i!=b||!(gBattleTypeFlags&BATTLE_TYPE_TRAINER))&&State()->consumed[i]&&State()->turns[i]==(u8)(gBattleResults.battleTurnCounter+1)&&State()->order[i]>=last){c=i;last=State()->order[i];}
 if(c==0xff)return 0;gLastUsedItem=State()->consumed[c];State()->consumed[c]=0;gBattleStruct->usedHeldItems[c]=0;gBattleMons[b].item=gLastUsedItem;gBattleStruct->usedHeldItems[b]=0;
 gActiveBattler=b;BtlController_EmitSetMonData(BUFFER_A,REQUEST_HELDITEM_BATTLE,0,2,&gBattleMons[b].item);MarkBattlerForControllerExec(b);gBattleScripting.battler=b;BattleScriptPushCursorAndCallback(Bacon_BattleScript_Pickup);return 1;
}
extern u8 Original_ItemBattleEffects(u8,u8,bool8);
u8 Bacon_ItemBattleEffects(u8 c,u8 b,bool8 turn){u8 result=Original_ItemBattleEffects(c,b,turn);if(c==ITEMEFFECT_KINGSROCK_SHELLBELL&&gBattleMons[gBattlerAttacker].ability==ABILITY_STENCH&&ItemId_GetHoldEffect(gBattleMons[gBattlerAttacker].item)!=HOLD_EFFECT_FLINCH&&!(gMoveResultFlags&MOVE_RESULT_NO_EFFECT)&&TARGET_TURN_DAMAGED&&(gBattleMoves[gCurrentMove].flags&FLAG_KINGS_ROCK_AFFECTED)&&gBattleMons[gBattlerTarget].hp&&(Random()%100)<10){gBattleCommunication[MOVE_EFFECT_BYTE]=MOVE_EFFECT_FLINCH;BattleScriptPushCursor();SetMoveEffect(FALSE,0);BattleScriptPop();}return result;}
extern void Original_BufferStringBattle(u16);
extern const u8 Bacon_Text_Sturdy[],Bacon_Text_LightningRod[],Bacon_Text_Pickup[];
void Bacon_BufferStringBattle(u16 id){if(id>=0xB000&&id<=0xB002){const u8 *texts[]={Bacon_Text_Sturdy,Bacon_Text_LightningRod,Bacon_Text_Pickup};Original_BufferStringBattle(STRINGID_BUTITFAILED);BattleStringExpandPlaceholders(texts[id-0xB000],gDisplayedStringBattle);}else Original_BufferStringBattle(id);}
#include "menu.h"
extern const u8 *const gAbilityDescriptionPointers[];
extern const u8 *const Bacon_AbilityDescriptions[78];
static const u8 *ModernDescription(const u8 *str){u8 i;for(i=1;i<78;i++)if(str==gAbilityDescriptionPointers[i]&&Bacon_AbilityDescriptions[i])return Bacon_AbilityDescriptions[i];return str;}
extern void Original_AddTextPrinterParameterized3(u8,u8,u8,u8,const u8*,s8,const u8*);
extern void Original_AddTextPrinterParameterized4(u8,u8,u8,u8,u8,u8,const u8*,s8,const u8*);
void Bacon_AddTextPrinterParameterized3(u8 w,u8 f,u8 x,u8 y,const u8*c,s8 speed,const u8*str){Original_AddTextPrinterParameterized3(w,f,x,y,c,speed,ModernDescription(str));}
void Bacon_AddTextPrinterParameterized4(u8 w,u8 f,u8 x,u8 y,u8 ls,u8 lines,const u8*c,s8 speed,const u8*str){Original_AddTextPrinterParameterized4(w,f,x,y,ls,lines,c,speed,ModernDescription(str));}
