#!/usr/bin/env python3
"""Apply BACON native-title delta to a separate v0.2.0 copy. Never overwrite files."""
from pathlib import Path
import argparse,json,struct,hashlib

def apply(src,patch):
 assert patch[:5]==b'PATCH','Invalid IPS header';out=bytearray(src);i=5
 while patch[i:i+3]!=b'EOF':
  a=int.from_bytes(patch[i:i+3],'big');n=int.from_bytes(patch[i+3:i+5],'big');i+=5
  if n:data=patch[i:i+n];i+=n
  else:n=int.from_bytes(patch[i:i+2],'big');data=patch[i+2:i+3]*n;i+=3
  assert a+len(data)<=len(out),'Patch exceeds input ROM';out[a:a+len(data)]=data
 return bytes(out)
def upgrade(input,output,patch=None):
 assert input.resolve()!=output.resolve(),'Use a different output path'
 assert not output.exists(),'Output already exists; choose a new filename'
 src=input.read_bytes();assert len(src)==16777216 and src[0xac:0xb0]==b'BPRE' and src[0xbc]==1,'Expected FireRed US 1.1, 16 MiB'
 assert src[0x755386:0x75538b]==bytes.fromhex('0540547508'),'Expected our v0.2.0 healed-nurse foundation'
 for a,value in [(0x78aa8,0x08eab6c4),(0x78aac,0x08800000),(0x78ab0,0x088018d0),(0x78ab4,0x08ead5e8),(0x78ab8,0x08801ad4),(0x78abc,0x088022bc)]:
  assert struct.unpack_from('<I',src,a)[0]==value,f'Unexpected title pointer at {a:x}; do not apply'
 assert src[0x780100:0x782100]==b'\xff'*0x2000,'New title allocation is occupied'
 if patch is None:patch=Path(__file__).parent/'rom/IronMon_BACON_Edition_v0.3.0_UPGRADE_FROM_v0.2.0.ips'
 dst=apply(src,patch.read_bytes())
 # Verify that changes remain in the audited title pointer words / new graphics block.
 permitted=set()
 for a in [0x78aa8,0x796d4,0x78aac,0x8087a,0x78ab0,0x78ab4,0x78fa4,0x796d8,0x78ab8,0x78abc]:permitted.update(range(a,a+4))
 permitted.update(range(0x780100,0x782100))
 assert all(a in permitted for a,(old,new) in enumerate(zip(src,dst)) if old!=new),'Delta touches non-title data'
 with output.open('xb') as file:file.write(dst)
 return {'input_sha256':hashlib.sha256(src).hexdigest(),'output_sha256':hashlib.sha256(dst).hexdigest(),'changed_bytes':sum(a!=b for a,b in zip(src,dst))}
if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('input',type=Path);parser.add_argument('output',type=Path);parser.add_argument('--patch',type=Path);args=parser.parse_args()
 print(json.dumps(upgrade(args.input,args.output,args.patch),indent=2))
