#include "global.h"
#include "battle.h"
#define O(t,f) __builtin_offsetof(struct t,f)
const u32 layout[] = {sizeof(struct BattlePokemon),O(BattlePokemon,ability),O(BattlePokemon,type1),O(BattlePokemon,hp),O(BattlePokemon,maxHP),O(BattlePokemon,level),O(BattlePokemon,item),O(BattlePokemon,status1),O(BattlePokemon,status2),O(BattlePokemon,statStages),sizeof(struct ProtectStruct),sizeof(struct SpecialStatus),O(BattleStruct,padding_1E4),sizeof(struct BattleScripting)};
