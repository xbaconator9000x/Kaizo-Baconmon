.syntax unified
.cpu arm7tdmi
.thumb
.section .text.bacon_dispatch,"ax"
.align 2
.align 2
.global Dispatch_CalculateBaseDamage
.thumb_func
Dispatch_CalculateBaseDamage:
mov r3,ip
push {r0-r3,lr}
bl Bacon_IsModern
cmp r0,#0
beq Classic_CalculateBaseDamage
ldr r3, =Bacon_CalculateBaseDamage
b DispatchDest_CalculateBaseDamage
Classic_CalculateBaseDamage:
ldr r3, =Original_CalculateBaseDamage
DispatchDest_CalculateBaseDamage:
mov ip,r3
ldr r3,[sp,#16]
mov lr,r3
pop {r0-r3}
add sp,#4
bx ip
.ltorg
.align 2
.global Original_CalculateBaseDamage
.thumb_func
Original_CalculateBaseDamage:
Orig_CalculateBaseDamage_803ed00:
.hword 0xb5f0
Orig_CalculateBaseDamage_803ed02:
.hword 0x4657
Orig_CalculateBaseDamage_803ed04:
.hword 0x464e
Orig_CalculateBaseDamage_803ed06:
.hword 0x4645
Orig_CalculateBaseDamage_803ed08:
.hword 0xb4e0
Orig_CalculateBaseDamage_803ed0a:
.hword 0xb08b
push {r3}
ldr r3, =0x803ed0d
mov ip,r3
pop {r3}
bx ip
.ltorg
.align 2
.global Dispatch_AbilityBattleEffects
.thumb_func
Dispatch_AbilityBattleEffects:
mov r3,ip
push {r0-r3,lr}
bl Bacon_IsModern
cmp r0,#0
beq Classic_AbilityBattleEffects
ldr r3, =Bacon_AbilityBattleEffects
b DispatchDest_AbilityBattleEffects
Classic_AbilityBattleEffects:
ldr r3, =Original_AbilityBattleEffects
DispatchDest_AbilityBattleEffects:
mov ip,r3
ldr r3,[sp,#16]
mov lr,r3
pop {r0-r3}
add sp,#4
bx ip
.ltorg
.align 2
.global Original_AbilityBattleEffects
.thumb_func
Original_AbilityBattleEffects:
Orig_AbilityBattleEffects_8019f2c:
.hword 0xb5f0
Orig_AbilityBattleEffects_8019f2e:
.hword 0x4657
Orig_AbilityBattleEffects_8019f30:
.hword 0x464e
Orig_AbilityBattleEffects_8019f32:
.hword 0x4645
Orig_AbilityBattleEffects_8019f34:
.hword 0xb4e0
Orig_AbilityBattleEffects_8019f36:
.hword 0xb08a
push {r3}
ldr r3, =0x8019f39
mov ip,r3
pop {r3}
bx ip
.ltorg
.align 2
.global Dispatch_Cmd_accuracycheck
.thumb_func
Dispatch_Cmd_accuracycheck:
mov r3,ip
push {r0-r3,lr}
bl Bacon_IsModern
cmp r0,#0
beq Classic_Cmd_accuracycheck
ldr r3, =Bacon_Cmd_accuracycheck
b DispatchDest_Cmd_accuracycheck
Classic_Cmd_accuracycheck:
ldr r3, =Original_Cmd_accuracycheck
DispatchDest_Cmd_accuracycheck:
mov ip,r3
ldr r3,[sp,#16]
mov lr,r3
pop {r0-r3}
add sp,#4
bx ip
.ltorg
.align 2
.global Original_Cmd_accuracycheck
.thumb_func
Original_Cmd_accuracycheck:
Orig_Cmd_accuracycheck_801ddd8:
.hword 0xb5f0
Orig_Cmd_accuracycheck_801ddda:
.hword 0x4657
Orig_Cmd_accuracycheck_801dddc:
.hword 0x464e
Orig_Cmd_accuracycheck_801ddde:
.hword 0x4645
Orig_Cmd_accuracycheck_801dde0:
.hword 0xb4e0
Orig_Cmd_accuracycheck_801dde2:
.hword 0xb082
push {r3}
ldr r3, =0x801dde5
mov ip,r3
pop {r3}
bx ip
.ltorg
.align 2
.global Dispatch_Cmd_datahpupdate
.thumb_func
Dispatch_Cmd_datahpupdate:
mov r3,ip
push {r0-r3,lr}
bl Bacon_IsModern
cmp r0,#0
beq Classic_Cmd_datahpupdate
ldr r3, =Bacon_Cmd_datahpupdate
b DispatchDest_Cmd_datahpupdate
Classic_Cmd_datahpupdate:
ldr r3, =Original_Cmd_datahpupdate
DispatchDest_Cmd_datahpupdate:
mov ip,r3
ldr r3,[sp,#16]
mov lr,r3
pop {r0-r3}
add sp,#4
bx ip
.ltorg
.align 2
.global Original_Cmd_datahpupdate
.thumb_func
Original_Cmd_datahpupdate:
Orig_Cmd_datahpupdate_801f698:
.hword 0xb5f0
Orig_Cmd_datahpupdate_801f69a:
.hword 0xb081
Orig_Cmd_datahpupdate_801f69c:
ldr r0, =0x2023bc8
Orig_Cmd_datahpupdate_801f69e:
.hword 0x6800
Orig_Cmd_datahpupdate_801f6a0:
.hword 0x2800
Orig_Cmd_datahpupdate_801f6a2:
bne RelocSkip_1
push {r3}
ldr r3, =0x801f6a7
mov ip,r3
pop {r3}
bx ip
RelocSkip_1:
push {r3}
ldr r3, =0x801f6a5
mov ip,r3
pop {r3}
bx ip
.ltorg
.align 2
.global Dispatch_ChangeStatBuffs
.thumb_func
Dispatch_ChangeStatBuffs:
mov r3,ip
push {r0-r3,lr}
bl Bacon_IsModern
cmp r0,#0
beq Classic_ChangeStatBuffs
ldr r3, =Bacon_ChangeStatBuffs
b DispatchDest_ChangeStatBuffs
Classic_ChangeStatBuffs:
ldr r3, =Original_ChangeStatBuffs
DispatchDest_ChangeStatBuffs:
mov ip,r3
ldr r3,[sp,#16]
mov lr,r3
pop {r0-r3}
add sp,#4
bx ip
.ltorg
.align 2
.global Original_ChangeStatBuffs
.thumb_func
Original_ChangeStatBuffs:
Orig_ChangeStatBuffs_8027c10:
.hword 0xb5f0
Orig_ChangeStatBuffs_8027c12:
.hword 0x4657
Orig_ChangeStatBuffs_8027c14:
.hword 0x464e
Orig_ChangeStatBuffs_8027c16:
.hword 0x4645
Orig_ChangeStatBuffs_8027c18:
.hword 0xb4e0
Orig_ChangeStatBuffs_8027c1a:
.hword 0x4698
push {r3}
ldr r3, =0x8027c1d
mov ip,r3
pop {r3}
bx ip
.ltorg
.align 2
.global Dispatch_Cmd_settaunt
.thumb_func
Dispatch_Cmd_settaunt:
mov r3,ip
push {r0-r3,lr}
bl Bacon_IsModern
cmp r0,#0
beq Classic_Cmd_settaunt
ldr r3, =Bacon_Cmd_settaunt
b DispatchDest_Cmd_settaunt
Classic_Cmd_settaunt:
ldr r3, =Original_Cmd_settaunt
DispatchDest_Cmd_settaunt:
mov ip,r3
ldr r3,[sp,#16]
mov lr,r3
pop {r0-r3}
add sp,#4
bx ip
.ltorg
.align 2
.global Original_Cmd_settaunt
.thumb_func
Original_Cmd_settaunt:
Orig_Cmd_settaunt_802bfd8:
.hword 0xb510
Orig_Cmd_settaunt_802bfda:
ldr r4, =0x2023e0c
Orig_Cmd_settaunt_802bfdc:
ldr r3, =0x2023d6c
Orig_Cmd_settaunt_802bfde:
.hword 0x7818
Orig_Cmd_settaunt_802bfe0:
.hword 0xc1
Orig_Cmd_settaunt_802bfe2:
.hword 0x1a09
push {r3}
ldr r3, =0x802bfe5
mov ip,r3
pop {r3}
bx ip
.ltorg
.align 2
.global Dispatch_IsRunningFromBattleImpossible
.thumb_func
Dispatch_IsRunningFromBattleImpossible:
mov r3,ip
push {r0-r3,lr}
bl Bacon_IsModern
cmp r0,#0
beq Classic_IsRunningFromBattleImpossible
ldr r3, =Bacon_IsRunningFromBattleImpossible
b DispatchDest_IsRunningFromBattleImpossible
Classic_IsRunningFromBattleImpossible:
ldr r3, =Original_IsRunningFromBattleImpossible
DispatchDest_IsRunningFromBattleImpossible:
mov ip,r3
ldr r3,[sp,#16]
mov lr,r3
pop {r0-r3}
add sp,#4
bx ip
.ltorg
.align 2
.global Original_IsRunningFromBattleImpossible
.thumb_func
Original_IsRunningFromBattleImpossible:
Orig_IsRunningFromBattleImpossible_8013d68:
.hword 0xb5f0
Orig_IsRunningFromBattleImpossible_8013d6a:
.hword 0xb081
Orig_IsRunningFromBattleImpossible_8013d6c:
ldr r1, =0x2023be4
Orig_IsRunningFromBattleImpossible_8013d6e:
ldr r0, =0x2023bc4
Orig_IsRunningFromBattleImpossible_8013d70:
.hword 0x7802
Orig_IsRunningFromBattleImpossible_8013d72:
.hword 0x2058
push {r3}
ldr r3, =0x8013d75
mov ip,r3
pop {r3}
bx ip
.ltorg
.align 2
.global Dispatch_GetMoveTarget
.thumb_func
Dispatch_GetMoveTarget:
mov r3,ip
push {r0-r3,lr}
bl Bacon_IsModern
cmp r0,#0
beq Classic_GetMoveTarget
ldr r3, =Bacon_GetMoveTarget
b DispatchDest_GetMoveTarget
Classic_GetMoveTarget:
ldr r3, =Original_GetMoveTarget
DispatchDest_GetMoveTarget:
mov ip,r3
ldr r3,[sp,#16]
mov lr,r3
pop {r0-r3}
add sp,#4
bx ip
.ltorg
.align 2
.global Original_GetMoveTarget
.thumb_func
Original_GetMoveTarget:
Orig_GetMoveTarget_801d070:
.hword 0xb5f0
Orig_GetMoveTarget_801d072:
.hword 0x4647
Orig_GetMoveTarget_801d074:
.hword 0xb480
Orig_GetMoveTarget_801d076:
.hword 0xb081
Orig_GetMoveTarget_801d078:
.hword 0x400
Orig_GetMoveTarget_801d07a:
.hword 0xc07
push {r3}
ldr r3, =0x801d07d
mov ip,r3
pop {r3}
bx ip
.ltorg
.align 2
.global Dispatch_Cmd_adjustnormaldamage
.thumb_func
Dispatch_Cmd_adjustnormaldamage:
mov r3,ip
push {r0-r3,lr}
bl Bacon_IsModern
cmp r0,#0
beq Classic_Cmd_adjustnormaldamage
ldr r3, =Bacon_Cmd_adjustnormaldamage
b DispatchDest_Cmd_adjustnormaldamage
Classic_Cmd_adjustnormaldamage:
ldr r3, =Original_Cmd_adjustnormaldamage
DispatchDest_Cmd_adjustnormaldamage:
mov ip,r3
ldr r3,[sp,#16]
mov lr,r3
pop {r0-r3}
add sp,#4
bx ip
.ltorg
.align 2
.global Original_Cmd_adjustnormaldamage
.thumb_func
Original_Cmd_adjustnormaldamage:
Orig_Cmd_adjustnormaldamage_801f118:
.hword 0xb5f0
Orig_Cmd_adjustnormaldamage_801f11a:
push {r3}
ldr r3, =0x8044edd
mov ip,r3
pop {r3}
bl Bacon_CallIp
Orig_Cmd_adjustnormaldamage_801f11e:
.hword 0x400
Orig_Cmd_adjustnormaldamage_801f120:
.hword 0xc00
Orig_Cmd_adjustnormaldamage_801f122:
.hword 0x210f
push {r3}
ldr r3, =0x801f125
mov ip,r3
pop {r3}
bx ip
.ltorg
.align 2
.global Dispatch_Cmd_adjustnormaldamage2
.thumb_func
Dispatch_Cmd_adjustnormaldamage2:
mov r3,ip
push {r0-r3,lr}
bl Bacon_IsModern
cmp r0,#0
beq Classic_Cmd_adjustnormaldamage2
ldr r3, =Bacon_Cmd_adjustnormaldamage2
b DispatchDest_Cmd_adjustnormaldamage2
Classic_Cmd_adjustnormaldamage2:
ldr r3, =Original_Cmd_adjustnormaldamage2
DispatchDest_Cmd_adjustnormaldamage2:
mov ip,r3
ldr r3,[sp,#16]
mov lr,r3
pop {r0-r3}
add sp,#4
bx ip
.ltorg
.align 2
.global Original_Cmd_adjustnormaldamage2
.thumb_func
Original_Cmd_adjustnormaldamage2:
Orig_Cmd_adjustnormaldamage2_801f2c8:
.hword 0xb5f0
Orig_Cmd_adjustnormaldamage2_801f2ca:
push {r3}
ldr r3, =0x8044edd
mov ip,r3
pop {r3}
bl Bacon_CallIp
Orig_Cmd_adjustnormaldamage2_801f2ce:
.hword 0x400
Orig_Cmd_adjustnormaldamage2_801f2d0:
.hword 0xc00
Orig_Cmd_adjustnormaldamage2_801f2d2:
.hword 0x210f
push {r3}
ldr r3, =0x801f2d5
mov ip,r3
pop {r3}
bx ip
.ltorg
.align 2
.global Dispatch_Cmd_adjustsetdamage
.thumb_func
Dispatch_Cmd_adjustsetdamage:
mov r3,ip
push {r0-r3,lr}
bl Bacon_IsModern
cmp r0,#0
beq Classic_Cmd_adjustsetdamage
ldr r3, =Bacon_Cmd_adjustsetdamage
b DispatchDest_Cmd_adjustsetdamage
Classic_Cmd_adjustsetdamage:
ldr r3, =Original_Cmd_adjustsetdamage
DispatchDest_Cmd_adjustsetdamage:
mov ip,r3
ldr r3,[sp,#16]
mov lr,r3
pop {r0-r3}
add sp,#4
bx ip
.ltorg
.align 2
.global Original_Cmd_adjustsetdamage
.thumb_func
Original_Cmd_adjustsetdamage:
Orig_Cmd_adjustsetdamage_8025ff4:
.hword 0xb5f0
Orig_Cmd_adjustsetdamage_8025ff6:
ldr r7, =0x2023be4
Orig_Cmd_adjustsetdamage_8025ff8:
ldr r6, =0x2023d6c
Orig_Cmd_adjustsetdamage_8025ffa:
.hword 0x7832
Orig_Cmd_adjustsetdamage_8025ffc:
.hword 0x2558
Orig_Cmd_adjustsetdamage_8025ffe:
.hword 0x1c10
push {r3}
ldr r3, =0x8026001
mov ip,r3
pop {r3}
bx ip
.ltorg
.align 2
.global Dispatch_Cmd_resultmessage
.thumb_func
Dispatch_Cmd_resultmessage:
mov r3,ip
push {r0-r3,lr}
bl Bacon_IsModern
cmp r0,#0
beq Classic_Cmd_resultmessage
ldr r3, =Bacon_Cmd_resultmessage
b DispatchDest_Cmd_resultmessage
Classic_Cmd_resultmessage:
ldr r3, =Original_Cmd_resultmessage
DispatchDest_Cmd_resultmessage:
mov ip,r3
ldr r3,[sp,#16]
mov lr,r3
pop {r0-r3}
add sp,#4
bx ip
.ltorg
.align 2
.global Original_Cmd_resultmessage
.thumb_func
Original_Cmd_resultmessage:
Orig_Cmd_resultmessage_801fbb4:
.hword 0xb5f0
Orig_Cmd_resultmessage_801fbb6:
.hword 0x2300
Orig_Cmd_resultmessage_801fbb8:
ldr r0, =0x2023bc8
Orig_Cmd_resultmessage_801fbba:
.hword 0x6800
Orig_Cmd_resultmessage_801fbbc:
.hword 0x2800
Orig_Cmd_resultmessage_801fbbe:
bne RelocSkip_2
push {r3}
ldr r3, =0x801fbc3
mov ip,r3
pop {r3}
bx ip
RelocSkip_2:
push {r3}
ldr r3, =0x801fbc1
mov ip,r3
pop {r3}
bx ip
.ltorg
.align 2
.global Dispatch_Cmd_removeitem
.thumb_func
Dispatch_Cmd_removeitem:
mov r3,ip
push {r0-r3,lr}
bl Bacon_IsModern
cmp r0,#0
beq Classic_Cmd_removeitem
ldr r3, =Bacon_Cmd_removeitem
b DispatchDest_Cmd_removeitem
Classic_Cmd_removeitem:
ldr r3, =Original_Cmd_removeitem
DispatchDest_Cmd_removeitem:
mov ip,r3
ldr r3,[sp,#16]
mov lr,r3
pop {r0-r3}
add sp,#4
bx ip
.ltorg
.align 2
.global Original_Cmd_removeitem
.thumb_func
Original_Cmd_removeitem:
Orig_Cmd_removeitem_8026170:
.hword 0xb570
Orig_Cmd_removeitem_8026172:
.hword 0xb081
Orig_Cmd_removeitem_8026174:
ldr r6, =0x2023d74
Orig_Cmd_removeitem_8026176:
.hword 0x6830
Orig_Cmd_removeitem_8026178:
.hword 0x7840
Orig_Cmd_removeitem_802617a:
push {r3}
ldr r3, =0x8016e39
mov ip,r3
pop {r3}
bl Bacon_CallIp
push {r3}
ldr r3, =0x802617f
mov ip,r3
pop {r3}
bx ip
.ltorg
.align 2
.global Dispatch_ItemBattleEffects
.thumb_func
Dispatch_ItemBattleEffects:
mov r3,ip
push {r0-r3,lr}
bl Bacon_IsModern
cmp r0,#0
beq Classic_ItemBattleEffects
ldr r3, =Bacon_ItemBattleEffects
b DispatchDest_ItemBattleEffects
Classic_ItemBattleEffects:
ldr r3, =Original_ItemBattleEffects
DispatchDest_ItemBattleEffects:
mov ip,r3
ldr r3,[sp,#16]
mov lr,r3
pop {r0-r3}
add sp,#4
bx ip
.ltorg
.align 2
.global Original_ItemBattleEffects
.thumb_func
Original_ItemBattleEffects:
Orig_ItemBattleEffects_801bc7c:
.hword 0xb5f0
Orig_ItemBattleEffects_801bc7e:
.hword 0x4657
Orig_ItemBattleEffects_801bc80:
.hword 0x464e
Orig_ItemBattleEffects_801bc82:
.hword 0x4645
Orig_ItemBattleEffects_801bc84:
.hword 0xb4e0
Orig_ItemBattleEffects_801bc86:
.hword 0xb08b
push {r3}
ldr r3, =0x801bc89
mov ip,r3
pop {r3}
bx ip
.ltorg
.align 2
.global Dispatch_BufferStringBattle
.thumb_func
Dispatch_BufferStringBattle:
mov r3,ip
push {r0-r3,lr}
bl Bacon_IsModern
cmp r0,#0
beq Classic_BufferStringBattle
ldr r3, =Bacon_BufferStringBattle
b DispatchDest_BufferStringBattle
Classic_BufferStringBattle:
ldr r3, =Original_BufferStringBattle
DispatchDest_BufferStringBattle:
mov ip,r3
ldr r3,[sp,#16]
mov lr,r3
pop {r0-r3}
add sp,#4
bx ip
.ltorg
.align 2
.global Original_BufferStringBattle
.thumb_func
Original_BufferStringBattle:
Orig_BufferStringBattle_80d7288:
.hword 0xb5f0
Orig_BufferStringBattle_80d728a:
.hword 0x4657
Orig_BufferStringBattle_80d728c:
.hword 0x464e
Orig_BufferStringBattle_80d728e:
.hword 0x4645
Orig_BufferStringBattle_80d7290:
.hword 0xb4e0
Orig_BufferStringBattle_80d7292:
.hword 0x400
push {r3}
ldr r3, =0x80d7295
mov ip,r3
pop {r3}
bx ip
.ltorg
.align 2
.global Dispatch_AddTextPrinterParameterized3
.thumb_func
Dispatch_AddTextPrinterParameterized3:
mov r3,ip
push {r0-r3,lr}
bl Bacon_IsModern
cmp r0,#0
beq Classic_AddTextPrinterParameterized3
ldr r3, =Bacon_AddTextPrinterParameterized3
b DispatchDest_AddTextPrinterParameterized3
Classic_AddTextPrinterParameterized3:
ldr r3, =Original_AddTextPrinterParameterized3
DispatchDest_AddTextPrinterParameterized3:
mov ip,r3
ldr r3,[sp,#16]
mov lr,r3
pop {r0-r3}
add sp,#4
bx ip
.ltorg
.align 2
.global Original_AddTextPrinterParameterized3
.thumb_func
Original_AddTextPrinterParameterized3:
Orig_AddTextPrinterParameterized3_812e594:
.hword 0xb570
Orig_AddTextPrinterParameterized3_812e596:
.hword 0xb084
Orig_AddTextPrinterParameterized3_812e598:
.hword 0x1c0c
Orig_AddTextPrinterParameterized3_812e59a:
.hword 0x9e08
Orig_AddTextPrinterParameterized3_812e59c:
.hword 0x9d09
Orig_AddTextPrinterParameterized3_812e59e:
.hword 0x990a
push {r3}
ldr r3, =0x812e5a1
mov ip,r3
pop {r3}
bx ip
.ltorg
.align 2
.global Dispatch_AddTextPrinterParameterized4
.thumb_func
Dispatch_AddTextPrinterParameterized4:
mov r3,ip
push {r0-r3,lr}
bl Bacon_IsModern
cmp r0,#0
beq Classic_AddTextPrinterParameterized4
ldr r3, =Bacon_AddTextPrinterParameterized4
b DispatchDest_AddTextPrinterParameterized4
Classic_AddTextPrinterParameterized4:
ldr r3, =Original_AddTextPrinterParameterized4
DispatchDest_AddTextPrinterParameterized4:
mov ip,r3
ldr r3,[sp,#16]
mov lr,r3
pop {r0-r3}
add sp,#4
bx ip
.ltorg
.align 2
.global Original_AddTextPrinterParameterized4
.thumb_func
Original_AddTextPrinterParameterized4:
Orig_AddTextPrinterParameterized4_812e61c:
.hword 0xb570
Orig_AddTextPrinterParameterized4_812e61e:
.hword 0x464e
Orig_AddTextPrinterParameterized4_812e620:
.hword 0x4645
Orig_AddTextPrinterParameterized4_812e622:
.hword 0xb460
Orig_AddTextPrinterParameterized4_812e624:
.hword 0xb084
Orig_AddTextPrinterParameterized4_812e626:
.hword 0x1c0d
push {r3}
ldr r3, =0x812e629
mov ip,r3
pop {r3}
bx ip
.ltorg
.align 2
.thumb_func
Bacon_CallIp:
bx ip
.global __call_via_r0
.thumb_func
__call_via_r0:
bx r0
.global __call_via_r1
.thumb_func
__call_via_r1:
bx r1
.global __call_via_r2
.thumb_func
__call_via_r2:
bx r2
.global __call_via_r3
.thumb_func
__call_via_r3:
bx r3
.global __call_via_r4
.thumb_func
__call_via_r4:
bx r4
.global __call_via_r5
.thumb_func
__call_via_r5:
bx r5
.global __call_via_r6
.thumb_func
__call_via_r6:
bx r6
.global __call_via_r7
.thumb_func
__call_via_r7:
bx r7
