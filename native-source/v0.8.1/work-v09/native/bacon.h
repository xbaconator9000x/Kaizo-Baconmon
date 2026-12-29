#ifndef BACON_H
#define BACON_H
#define BACON_MODE_VAR 0x40FF
#define BACON_CLASSIC 0xBC00
#define BACON_MODERN 0xBC01
extern const u8 Bacon_Categories[355];
bool8 Bacon_IsModern(void);
u8 Bacon_MoveCategory(u16 move);
bool8 Bacon_PlusMinusPartner(u8 battler);
u8 Bacon_EffectiveMoveType(u16 move);
u8 Bacon_LightningRodTarget(void);
void Bacon_ActivateLightningRod(u8 battler);
u8 Bacon_Pickup(u8 battler);
void Bacon_ConfusionSturdy(void);
extern const u8 Bacon_BattleScript_IntimidateActivatesEnd3[];
extern const u8 Bacon_BattleScript_IntimidateActivates[];
extern const u8 Bacon_BattleScript_Sturdy[];
extern const u8 Bacon_BattleScript_LightningRod[];
extern const u8 Bacon_BattleScript_LightningRod_PPLoss[];
extern const u8 Bacon_BattleScript_LightningRodFull[];
extern const u8 Bacon_BattleScript_LightningRodFull_PPLoss[];
extern const u8 Bacon_BattleScript_Pickup[];
#endif
