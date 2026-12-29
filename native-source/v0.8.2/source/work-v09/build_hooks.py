from pathlib import Path
import struct,json,re,subprocess,os,sys
R=Path(__file__).parent.resolve();N=R/'native';P=next((R/'upstream/pret').iterdir());sys.path.insert(0,str(R/'python-tools'))
from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB
from capstone.arm import ARM_REG_PC
symbols=json.loads((N/'original-symbols.json').read_text());original=(P/'pokefirered_rev1.gba').read_bytes();src=(R/'downloads/Kaizo_Baconmon_v0.7.0_BASE.gba').read_bytes()
selected=json.loads((N/'selected-functions.json').read_text())+['Cmd_adjustnormaldamage','Cmd_adjustnormaldamage2','Cmd_adjustsetdamage','Cmd_resultmessage','Cmd_removeitem','ItemBattleEffects','BufferStringBattle','AddTextPrinterParameterized3','AddTextPrinterParameterized4']
env=os.environ.copy();env['PATH']=str(R/'toolchain/armtools/usr/bin')+':'+env['PATH']
cs=Cs(CS_ARCH_ARM,CS_MODE_THUMB);cs.detail=True
asm=['.syntax unified','.cpu arm7tdmi','.thumb','.section .text.bacon_dispatch,"ax"','.align 2']
records=[];label_id=0
inv={'beq':'bne','bne':'beq','bhs':'blo','blo':'bhs','bmi':'bpl','bpl':'bmi','bvs':'bvc','bvc':'bvs','bhi':'bls','bls':'bhi','bge':'blt','blt':'bge','bgt':'ble','ble':'bgt'}
def jump(a):return ['push {r3}',f'ldr r3, ={a|1:#x}','mov ip,r3','pop {r3}','bx ip']
for name in selected:
 a=symbols[name]&~1;off=a-0x08000000;minimum=((a+8+3)&~3)+4-a;ins=[];size=0
 for x in cs.disasm(src[off:off+64],a):
  ins.append(x);size+=x.size
  if size>=minimum:break
 assert src[off:off+size]==original[off:off+size],f'Existing modified prologue {name}'
 asm+=['.align 2','.global Dispatch_'+name,'.thumb_func','Dispatch_'+name+':','mov r3,ip','push {r0-r3,lr}','bl Bacon_IsModern','cmp r0,#0',f'beq Classic_{name}',f'ldr r3, =Bacon_{name}',f'b DispatchDest_{name}',f'Classic_{name}:',f'ldr r3, =Original_{name}',f'DispatchDest_{name}:','mov ip,r3','ldr r3,[sp,#16]','mov lr,r3','pop {r0-r3}','add sp,#4','bx ip','.ltorg','.align 2','.global Original_'+name,'.thumb_func','Original_'+name+':']
 for x in ins:
  asm+=[f'Orig_{name}_{x.address:x}:']
  if x.mnemonic=='ldr' and len(x.operands)>1 and x.operands[1].type==3 and x.operands[1].mem.base==ARM_REG_PC:
   at=((x.address+4)&~3)+x.operands[1].mem.disp;value=struct.unpack_from('<I',src,at-0x08000000)[0];reg=x.reg_name(x.operands[0].reg);asm+=[f'ldr {reg}, ={value:#x}']
  elif x.mnemonic in ['b','bl'] or x.mnemonic in inv:
   target=x.operands[0].imm
   if a<=target<a+size:asm+=[f'{x.mnemonic} Orig_{name}_{target:x}']
   elif x.mnemonic=='bl':asm+=['push {r3}',f'ldr r3, ={target|1:#x}','mov ip,r3','pop {r3}','bl Bacon_CallIp']
   elif x.mnemonic=='b':asm+=jump(target)
   else:
    label_id+=1;asm+=[f'{inv[x.mnemonic]} RelocSkip_{label_id}']+jump(target)+[f'RelocSkip_{label_id}:']
  elif any(o.type==1 and o.reg==ARM_REG_PC for o in x.operands):raise AssertionError(f'Unhandled PC prologue: {name} {x.mnemonic} {x.op_str}')
  else:asm+=['.hword '+','.join(hex(struct.unpack_from('<H',x.bytes,i)[0]) for i in range(0,len(x.bytes),2))]
 asm+=jump(a+size)+['.ltorg']
 records.append({'name':name,'address':a,'length':size,'original':src[off:off+size].hex()})
asm+=['.align 2','.thumb_func','Bacon_CallIp:','bx ip']
# Local Thumb indirect-call helpers avoid any long-range dependency on vanilla helpers.
for i in range(8):asm+=['.global __call_via_r'+str(i),'.thumb_func','__call_via_r'+str(i)+':','bx r'+str(i)]
(N/'dispatch.s').write_text('\n'.join(asm)+'\n');subprocess.run(['arm-none-eabi-as','-meabi=gnu','-mcpu=arm7tdmi',str(N/'dispatch.s'),'-o',str(N/'dispatch.o')],env=env,check=True)
objects=[N/(n+'.o') for n in ['dispatch','modern_generated','runtime','categories','text','descriptions','battle_scripts']]
undefined=set()
for p in objects:
 for line in subprocess.check_output(['arm-none-eabi-nm','-u',str(p)],env=env,text=True).splitlines():undefined.add(line.split()[-1])
own=set()
for p in objects:
 for line in subprocess.check_output(['arm-none-eabi-nm','--defined-only',str(p)],env=env,text=True).splitlines():
  a=line.split()
  if len(a)==3:own.add(a[2])
unknown=undefined-own
lines=[]
for name in sorted(unknown):
 if name in ['__divsi3','__udivsi3','__umodsi3','__modsi3','__muldi3']:continue
 assert name in symbols,f'Unknown native dependency {name}'
 lines.append(f'PROVIDE({name} = {symbols[name]:#x});')
ld='\n'.join(lines)+'''\nSECTIONS {
 . = 0x08756000;
 .text : { *(.text.bacon_dispatch) *(.text*) }
 .rodata : ALIGN(4) { *(.rodata*) *(script_data) }
 .data : ALIGN(4) { *(.data*) }
 .bss : { *(.bss*) *(COMMON) }
 /DISCARD/ : { *(.comment) *(.ARM.attributes) *(.ARM.exidx*) *(.ARM.extab*) }
}\n'''
(N/'modern.ld').write_text(ld)
# Old agbcc libgcc uses EABI5 metadata but the same register/Thumb calling convention.
cmd=['arm-none-eabi-ld','--no-warn-mismatch','-T',str(N/'modern.ld'),'-Map',str(N/'modern.map'),'-o',str(N/'modern.elf')]+list(map(str,objects))+['-L',str(P/'tools/agbcc/lib'),'-lgcc']
x=subprocess.run(cmd,env=env,capture_output=True,text=True);(R/'native-link.log').write_text(x.stdout+x.stderr);assert x.returncode==0,x.stderr
subprocess.run(['arm-none-eabi-objcopy','-O','binary',str(N/'modern.elf'),str(N/'modern.bin')],env=env,check=True)
b=(N/'modern.bin').read_bytes();assert len(b)<0x20000;assert src[0x756000:0x756000+len(b)]==b'\xff'*len(b),'Occupied code allocation'
s={}
for l in subprocess.check_output(['arm-none-eabi-nm','-n',str(N/'modern.elf')],env=env,text=True).splitlines():
 p=l.split()
 if len(p)==3:
  try:s[p[2]]=int(p[0],16)
  except ValueError:pass
(N/'modern-symbols.json').write_text(json.dumps(s,indent=2)+'\n');(N/'hook-manifest.json').write_text(json.dumps(records,indent=2)+'\n');print('Modern code linked',len(b),'bytes;',len(records),'checked hooks')
