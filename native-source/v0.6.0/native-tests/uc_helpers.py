from unicorn import Uc,UC_ARCH_ARM,UC_MODE_THUMB,UC_HOOK_INTR
from unicorn.arm_const import *
from pathlib import Path
import struct
class Native:
 def __init__(self,rom,emu=None):
  self.u=Uc(UC_ARCH_ARM,UC_MODE_THUMB)
  for a,n in [(0,0x4000),(0x02000000,0x40000),(0x03000000,0x8000),(0x04000000,0x1000),(0x08000000,0x1000000)]:self.u.mem_map(a,n)
  self.u.mem_write(0x08000000,Path(rom).read_bytes())
  if emu:
   for a,n in [(0x02000000,0x40000),(0x03000000,0x8000)]:self.u.mem_write(a,bytes(emu.read8(a+i) for i in range(n)))
  self.u.hook_add(UC_HOOK_INTR,self.intr)
 def intr(self,u,intno,user):
  pc=u.reg_read(UC_ARM_REG_PC);ins=int.from_bytes(u.mem_read(pc-2,2),'little')&255
  if ins==6:
   x=u.reg_read(UC_ARM_REG_R0);y=u.reg_read(UC_ARM_REG_R1);q=x//y;u.reg_write(UC_ARM_REG_R0,q);u.reg_write(UC_ARM_REG_R1,x%y);u.reg_write(UC_ARM_REG_R3,abs(q))
  else:raise RuntimeError(f'Unsupported SWI {ins} at {pc:x}')
 def call(self,a,*args):
  for r,v in zip([UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3],args):self.u.reg_write(r,v)
  self.u.reg_write(UC_ARM_REG_SP,0x03007d00);self.u.reg_write(UC_ARM_REG_LR,0x080000f1)
  self.u.emu_start(a|1,0x080000f0,count=1000000)
  if self.u.reg_read(UC_ARM_REG_PC)!=0x080000f0:raise RuntimeError('did not return')
  return self.u.reg_read(UC_ARM_REG_R0)
 def r32(self,a):return int.from_bytes(self.u.mem_read(a,4),'little')
 def r16(self,a):return int.from_bytes(self.u.mem_read(a,2),'little')
 def sync(self,emu):
  for a,n in [(0x02000000,0x40000),(0x03000000,0x7500)]:
   b=self.u.mem_read(a,n)
   for i in range(0,n,4):emu.write32(a+i,int.from_bytes(b[i:i+4],'little'))
