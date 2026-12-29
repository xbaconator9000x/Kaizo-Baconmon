from pathlib import Path
import ctypes
from PIL import Image
root=Path(__file__).parent.resolve()
lib=ctypes.CDLL(str(root/'emulator/emu.so'))
for name in ['read8','read16','read32']:getattr(lib,name).restype=ctypes.c_uint
class Emu:
 def __init__(self,path):lib.boot(str(Path(path).resolve()).encode())
 def frames(self,n,keys=0):lib.frames(n,keys)
 def press(self,keys,n=1):self.frames(n,keys);self.frames(18)
 def shot(self,path):
  path=Path(path);ppm=path.with_suffix('.ppm');lib.shot(str(ppm).encode());Image.open(ppm).save(path)
 def read8(self,a):return lib.read8(a)
 def read16(self,a):return lib.read16(a)
 def read32(self,a):return lib.read32(a)
 def write8(self,a,v):lib.write8(a,v)
 def write16(self,a,v):lib.write16(a,v)
 def write32(self,a,v):lib.write32(a,v)
 def save(self,p):lib.save(str(p).encode())
 def load(self,p):lib.load(str(p).encode())
 def battery_load(self,p):lib.battery_load(str(p).encode())
 def battery_save(self,p):lib.battery_save(str(p).encode())
 def done(self):lib.done()
