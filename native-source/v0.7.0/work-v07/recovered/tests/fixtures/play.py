from pathlib import Path
import ctypes
root=Path('work-v03').resolve();lib=ctypes.CDLL(str(root/'mgba/emu.so'))
for n in ['read8','read16','read32']:getattr(lib,n).restype=ctypes.c_uint
class Emu:
 def __init__(self,p):lib.boot(str(p).encode())
 def frames(self,n,k=0):lib.frames(n,k)
 def press(self,k,n=1):self.frames(n,k);self.frames(18)
 def shot(self,name):lib.shot(str(root/(name+'.ppm')).encode())
 def read8(self,a):return lib.read8(a)
 def read16(self,a):return lib.read16(a)
 def read32(self,a):return lib.read32(a)
 def write8(self,a,v):lib.write8(a,v)
 def write16(self,a,v):lib.write16(a,v)
 def write32(self,a,v):lib.write32(a,v)
 def save(self,name):lib.save(str(root/name).encode())
 def load(self,name):lib.load(str(root/name).encode())
 def done(self):lib.done()
if __name__=='__main__':
 e=Emu(root/'output/IronMon_BACON_Edition_v0.2.0_Run001.gba');e.frames(200);e.press(8);e.press(1);e.frames(200);e.shot('lab')
 from PIL import Image
 Image.open(root/'lab.ppm').save(root/'lab.png')
 e.save('lab.state');print('party',e.read8(0x02024029),'SB1',hex(e.read32(0x03005008)))
