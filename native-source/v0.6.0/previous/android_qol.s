.syntax unified
.cpu arm7tdmi
.thumb
.section .text
.macro call symbol
 ldr r3, =\symbol
 bl call_r3
.endm
.align 2
.thumb_func
call_r3:
 bx r3
.align 2
@ Custom code occupies padding, not relocated vanilla tables.
.global hm_gate, checkpartymove_hook, surf_check, town_map_init, fly_set_callback, flash_choice, friendship_boost
@ r0: move; returns 0 for a non-HM, 1 for owned HM+badge+party, 2 otherwise.
.thumb_func
hm_gate:
 push {r4,r5,lr}
 ldr r4, =hm_table
1:
 ldrh r1, [r4]
 cmp r1, #0
 beq 4f
 cmp r0, r1
 beq 2f
 adds r4, #6
 b 1b
2:
 ldr r0, =0x02024029
 ldrb r0, [r0]
 cmp r0, #0
 beq 3f
 ldrh r0, [r4,#4]
 call FlagGet
 cmp r0, #0
 beq 3f
 ldrh r0, [r4,#2]
 movs r1, #1
 call CheckBagHasItem
 cmp r0, #0
 beq 3f
 movs r0, #1
 b 5f
3:
 movs r0, #2
 b 5f
4:
 movs r0, #0
5:
 pop {r4,r5}
 pop {r1}
 bx r1
.align 2
hm_table:
 .hword 15,339,0x821
 .hword 19,340,0x822
 .hword 57,341,0x824
 .hword 70,342,0x823
 .hword 148,343,0x820
 .hword 249,344,0x825
 .hword 127,345,0x826
 .hword 0,0,0
.ltorg
@ Original command prologue has already read move into r7 and set result=6.
.thumb_func
checkpartymove_hook:
 push {r4,lr}
 movs r0,r7
 bl hm_gate
 cmp r0,#0
 beq 3f
 cmp r0,#1
 bne 2f
 ldr r1,=0x020370d0
 movs r0,#0
 strh r0,[r1]
 ldr r0,=0x02024284
 movs r1,#11
 movs r2,#0
 call GetMonData
 ldr r1,=0x020370c0
 strh r0,[r1]
2:
 pop {r4}
 pop {r0}
 ldr r0,=0x0806c12b
 bx r0
3:
 movs r6,#0
 pop {r4}
 pop {r0}
 ldr r0,=0x0806c10b
 bx r0
.ltorg
.thumb_func
surf_check:
 push {lr}
 ldr r0,=0x02037078
 ldrb r0,[r0]
 movs r1,#8
 tst r0,r1
 bne 1f
 movs r0,#57
 bl hm_gate
 cmp r0,#1
 bne 1f
 movs r0,#1
 b 2f
1:
 movs r0,#0
2:
 pop {r1}
 bx r1
.ltorg
@ Both normal Town Map entry paths call this, preserving their exit callback.
.thumb_func
town_map_init:
 push {r4,r5,lr}
 movs r4,r0
 movs r5,r1
 movs r0,#19
 bl hm_gate
 cmp r0,#1
 bne 1f
 ldr r0,=0x02036dfc
 ldrb r0,[r0,#23]
 call Overworld_MapTypeAllowsTeleportAndFly
 cmp r0,#1
 bne 1f
 ldr r0,=0x0203ffe0
 str r5,[r0]
 ldr r0,=0x0203b0a0
 movs r1,#0
 strb r1,[r0,#9]
 call CB2_OpenFlyMap
 b 2f
1:
 ldr r0,=0x0203ffe0
 movs r1,#0
 str r1,[r0]
 movs r0,r4
 movs r1,r5
 call InitRegionMapWithExitCB
2:
 pop {r4,r5}
 pop {r0}
 bx r0
.ltorg
@ Clear marker on every Fly-map exit, restore the actual Town Map cancel target.
.thumb_func
fly_set_callback:
 push {lr}
 ldr r1,=0x0203ffe0
 ldr r2,[r1]
 movs r3,#0
 str r3,[r1]
 cmp r2,#0
 beq 1f
 ldr r1,=0x08124b29
 cmp r0,r1
 bne 1f
 movs r0,r2
1:
 call SetMainCallback2
 pop {r0}
 bx r0
.ltorg
@ HM05 USE in a dark cave casts Flash; other TM/HM uses retain vanilla teaching.
.thumb_func
flash_choice:
 push {r4,lr}
 ldr r4,=CB2_ShowPartyMenuForItemUse
 ldr r0,=0x0203ad30
 ldrh r0,[r0]
 ldr r1,=343
 cmp r0,r1
 bne 1f
 movs r0,#148
 bl hm_gate
 cmp r0,#1
 bne 1f
 ldr r0,=0x02036dfc
 ldrb r0,[r0,#21]
 cmp r0,#1
 bne 1f
 ldr r4,=flash_exit+1
1:
 movs r0,r4
 ldr r1,[r5]
 pop {r4}
 pop {r2}
 bx r2
.ltorg
.thumb_func
flash_exit:
 push {lr}
 ldr r1,=0x03005020
 ldr r0,=flash_field_callback+1
 str r0,[r1]
 ldr r0,=CB2_ReturnToField
 call SetMainCallback2
 pop {r0}
 bx r0
.ltorg
.thumb_func
flash_field_callback:
 push {lr}
 call FadeInFromBlack
 ldr r1,=0x03005020
 movs r0,#0
 str r0,[r1]
 call FldEff_UseFlash
 pop {r0}
 bx r0
.ltorg
.thumb_func
friendship_boost:
 push {lr}
 ldr r1,=0x020370d0
 movs r0,#0
 strh r0,[r1]
 ldr r0,=0x02024029
 ldrb r0,[r0]
 cmp r0,#0
 beq 1f
 ldr r0,=0x02024284
 movs r1,#32
 ldr r2,=max_friendship
 call SetMonData
 ldr r1,=0x020370d0
 movs r0,#1
 strh r0,[r1]
1:
 pop {r0}
 bx r0
.align 2
max_friendship: .byte 255
.ltorg
