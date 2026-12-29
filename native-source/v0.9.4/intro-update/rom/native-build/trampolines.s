.syntax unified
.cpu arm7tdmi
.thumb
.section .text,"ax"
.align 2
.global Original_OverworldBasic
.thumb_func
Original_OverworldBasic:
.hword 0xb500
push {r3}
ldr r3, =0x8069abd
mov ip,r3
pop {r3}
bl NG_CallIp
push {r3}
ldr r3, =0x807758d
mov ip,r3
pop {r3}
bl NG_CallIp
push {r3}
ldr r3, =0x8056597
mov ip,r3
pop {r3}
bx ip
.ltorg
.align 2
.global Original_HealPlayerParty
.thumb_func
Original_HealPlayerParty:
.hword 0xb5f0
.hword 0x4657
.hword 0x464e
.hword 0x4645
push {r3}
ldr r3, =0x80a0075
mov ip,r3
pop {r3}
bx ip
.ltorg
.align 2
.global Original_FlagSet
.thumb_func
Original_FlagSet:
.hword 0xb510
.hword 0x400
.hword 0xc04
.hword 0x1c20
push {r3}
ldr r3, =0x806e69d
mov ip,r3
pop {r3}
bx ip
.ltorg
.align 2
.global Original_DoWhiteOut
.thumb_func
Original_DoWhiteOut:
.hword 0xb510
ldr r0, =0x81a65c3
push {r3}
ldr r3, =0x8069b5d
mov ip,r3
pop {r3}
bl NG_CallIp
push {r3}
ldr r3, =0x8054be5
mov ip,r3
pop {r3}
bx ip
.ltorg
.align 2
.global Original_CreateNPCTrainerParty
.thumb_func
Original_CreateNPCTrainerParty:
.hword 0xb5f0
.hword 0x4657
.hword 0x464e
.hword 0x4645
push {r3}
ldr r3, =0x80112fd
mov ip,r3
pop {r3}
bx ip
.ltorg
.thumb_func
NG_CallIp:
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
