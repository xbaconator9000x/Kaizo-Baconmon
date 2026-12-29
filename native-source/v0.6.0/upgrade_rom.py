#!/usr/bin/env python3
"""Kaizo Baconmon v0.6 upgrade. Inputs are external; outputs never overwrite.
Requires Python 3 and Pillow. Read README before using on an ongoing run.
"""
from pathlib import Path
import argparse,struct,json,hashlib
from build_release import title_upgrade,patch_state
from build_release import make_ips
def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('input',type=Path);p.add_argument('output',type=Path)
 p.add_argument('--save-state',type=Path);p.add_argument('--state-out',type=Path)
 p.add_argument('--battery-save',type=Path);p.add_argument('--ips',type=Path);p.add_argument('--manifest',type=Path)
 args=p.parse_args();outputs=[x for x in [args.output,args.state_out,args.ips,args.manifest] if x]
 assert len({x.resolve() for x in outputs})==len(outputs),'Output files must be distinct'
 inputs=[x.resolve() for x in [args.input,args.save_state,args.battery_save] if x]
 assert all(x.resolve() not in inputs and not x.exists() for x in outputs),'Use new output names; no overwrite allowed'
 assert bool(args.save_state)==bool(args.state_out),'Both --save-state and --state-out are required together'
 original=args.input.read_bytes();assert len(original)==16777216 and original[0xac:0xb0]==b'BPRE' and original[0xbc]==1,'US FireRed 1.1 only'
 src=original;mode='BACON ROM v0.5'
 pointer=struct.unpack_from('<I',src,0x78aa8)[0]
 if pointer==0x08eab6c4:
  mode='Faster FireRed 1.3.2 randomized run';out=bytearray(src)
  for at,expected,value in json.loads((Path(__file__).parent/'assets/foundation_migration.json').read_text()):
   assert src[at] in [expected,value],f'Unreviewed patch conflict at {at:#x}'
   out[at]=value
  for at in [0x23b862,0x23b86a,0x23b872]:out[at]=6
  assert out[0x800000:]==src[0x800000:],'Randomized free-space data changed'
  src=bytes(out)
 else:
  assert pointer==0x08780100,'Expected older BACON title or audited Faster FireRed 1.3.2 title'
  # BACON v0.4 is also accepted: apply the three guaranteed-hidden-item calls.
  from build_release import bl
  out=bytearray(src)
  for at in [0x15d8f0,0x15d900,0x15d910]:
   assert src[at:at+4] in [bl(at,0x0806e694),bl(at,0x0806e6bc)]
   out[at:at+4]=bl(at,0x0806e6bc)
  src=bytes(out)
 dst,manifest=title_upgrade(src);manifest['input_type']=mode;manifest['original_sha256']=hashlib.sha256(original).hexdigest()
 state=None
 if args.save_state:
  battery=args.battery_save.read_bytes() if args.battery_save else None
  state=patch_state(args.save_state.read_bytes(),dst,battery)
 for path in outputs:path.parent.mkdir(parents=True,exist_ok=True)
 args.output.write_bytes(dst)
 if args.ips:args.ips.write_bytes(make_ips(original,dst))
 if args.state_out:args.state_out.write_bytes(state)
 if args.manifest:args.manifest.write_text(json.dumps(manifest,indent=2)+'\n')
 print(json.dumps({'mode':mode,'output':str(args.output),'sha256':hashlib.sha256(dst).hexdigest()},indent=2))
if __name__=='__main__':main()
