#include "constants/battle_script_commands.h"
#include "constants/global.h"
#include "constants/moves.h"
#include "constants/battle.h"
#include "constants/battle_move_effects.h"
#include "constants/battle_script_commands.h"
#include "constants/battle_anim.h"
#include "constants/items.h"
#include "constants/abilities.h"
#include "constants/species.h"
#include "constants/pokemon.h"
#include "constants/songs.h"
#include "constants/trainers.h"
#include "constants/game_stat.h"
#include "constants/battle_string_ids.h"
	.include "asm/macros/battle_script.inc"
#undef sSTATCHANGER
.set sSTATCHANGER,gBattleScripting+0x1A
.set TRUE,1
.set FALSE,0
.set NULL,0
.section .rodata.bacon_scripts,"a"
.align 2
.global Bacon_BattleScript_IntimidateActivatesEnd3
Bacon_BattleScript_IntimidateActivatesEnd3:
	call Bacon_BattleScript_DoIntimidateActivationAnim
	end3

.global Bacon_BattleScript_DoIntimidateActivationAnim
Bacon_BattleScript_DoIntimidateActivationAnim:
	pause B_WAIT_TIME_SHORT
.global Bacon_BattleScript_IntimidateActivates
Bacon_BattleScript_IntimidateActivates:
	setbyte gBattlerTarget, 0
	setstatchanger STAT_ATK, 1, TRUE
.global Bacon_BattleScript_IntimidateActivationAnimLoop
Bacon_BattleScript_IntimidateActivationAnimLoop:
	trygetintimidatetarget Bacon_BattleScript_IntimidateEnd
	jumpifstatus2 BS_TARGET, STATUS2_SUBSTITUTE, Bacon_BattleScript_IntimidateFail
	jumpifability BS_TARGET, ABILITY_CLEAR_BODY, Bacon_BattleScript_IntimidateAbilityFail
	jumpifability BS_TARGET, ABILITY_HYPER_CUTTER, Bacon_BattleScript_IntimidateAbilityFail
	jumpifability BS_TARGET, ABILITY_WHITE_SMOKE, Bacon_BattleScript_IntimidateAbilityFail
	jumpifability BS_TARGET, ABILITY_INNER_FOCUS, Bacon_BattleScript_IntimidateAbilityFail
	jumpifability BS_TARGET, ABILITY_OWN_TEMPO, Bacon_BattleScript_IntimidateAbilityFail
	jumpifability BS_TARGET, ABILITY_OBLIVIOUS, Bacon_BattleScript_IntimidateAbilityFail
	statbuffchange STAT_CHANGE_ALLOW_PTR | STAT_CHANGE_NOT_PROTECT_AFFECTED, Bacon_BattleScript_IntimidateFail
	jumpifbyte CMP_GREATER_THAN, cMULTISTRING_CHOOSER, 1, Bacon_BattleScript_IntimidateFail
	setgraphicalstatchangevalues
	playanimation BS_TARGET, B_ANIM_STATS_CHANGE, sB_ANIM_ARG1
	printstring STRINGID_PKMNCUTSATTACKWITH
	waitmessage B_WAIT_TIME_LONG
.global Bacon_BattleScript_IntimidateFail
Bacon_BattleScript_IntimidateFail:
	addbyte gBattlerTarget, 1
	goto Bacon_BattleScript_IntimidateActivationAnimLoop

.global Bacon_BattleScript_IntimidateEnd
Bacon_BattleScript_IntimidateEnd:
	return

.global Bacon_BattleScript_IntimidateAbilityFail
Bacon_BattleScript_IntimidateAbilityFail:
	pause B_WAIT_TIME_SHORT
	printstring STRINGID_PREVENTEDFROMWORKING
	waitmessage B_WAIT_TIME_LONG
	goto Bacon_BattleScript_IntimidateFail

.global BattleScript_DroughtActivates
BattleScript_DroughtActivates:
	pause B_WAIT_TIME_SHORT
	printstring STRINGID_PKMNSXINTENSIFIEDSUN
	waitstate
	playanimation BS_BATTLER_0, B_ANIM_SUN_CONTINUES
	call BattleScript_WeatherFormChanges
	end3

.global BattleScript_TookAttack
BattleScript_TookAttack:
	attackstring
	pause B_WAIT_TIME_SHORT
	printstring STRINGID_PKMNSXTOOKATTACK
	waitmessage B_WAIT_TIME_LONG
	orword gHitMarker, HITMARKER_ATTACKSTRING_PRINTED
	return

.global Bacon_BattleScript_Sturdy
Bacon_BattleScript_Sturdy:
 printstring 0xB000
 waitmessage B_WAIT_TIME_LONG
 return
.global Bacon_BattleScript_LightningRod_PPLoss
Bacon_BattleScript_LightningRod_PPLoss:
 ppreduce
.global Bacon_BattleScript_LightningRod
Bacon_BattleScript_LightningRod:
 attackstring
 pause B_WAIT_TIME_SHORT
 playanimation BS_TARGET, B_ANIM_STATS_CHANGE, sB_ANIM_ARG1
 printstring 0xB001
 waitmessage B_WAIT_TIME_LONG
 goto BattleScript_MoveEnd
.global Bacon_BattleScript_LightningRodFull_PPLoss
Bacon_BattleScript_LightningRodFull_PPLoss:
 ppreduce
.global Bacon_BattleScript_LightningRodFull
Bacon_BattleScript_LightningRodFull:
 attackstring
 pause B_WAIT_TIME_SHORT
 printstring STRINGID_PKMNSXMADEYUSELESS
 waitmessage B_WAIT_TIME_LONG
 goto BattleScript_MoveEnd
.global Bacon_BattleScript_Pickup
Bacon_BattleScript_Pickup:
 printstring 0xB002
 waitmessage B_WAIT_TIME_LONG
 end3
