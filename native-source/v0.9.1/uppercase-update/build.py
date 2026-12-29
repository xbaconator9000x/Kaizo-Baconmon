"""v0.9.1: WADE in the native default rival list. No save edits."""
from pathlib import Path
import hashlib,json,struct,sys
R=Path(__file__).resolve().parent;ROOT=R.parent;O=ROOT/'output'
sys.path.insert(0,str(ROOT/'menu-update'))
from helpers.build import make_ips,ips_apply
S=json.loads((ROOT/'source/work-v09/native/original-symbols.json').read_text());V=json.loads((O/'Kaizo_Baconmon_v0.9.0_Validation.json').read_text())
sha=lambda b:hashlib.sha256(b).hexdigest()
def main():
 report={};patch=None;at=S['gNameChoice_Gary']-0x8000000
 for variant in ['BASE','Run001','CURRENT_RUN_0006']:
  inp=O/f'Kaizo_Baconmon_v0.9.0_{variant}.gba';src=inp.read_bytes();assert sha(src)==V[variant]['output_sha256']
  assert src[at:at+5]==bytes.fromhex('d1d5d8d9ff')
  out=bytearray(src);out[at:at+5]=bytes.fromhex('d1bbbebfff');out=bytes(out)
  changed=[i for i,(a,b) in enumerate(zip(src,out)) if a!=b];assert changed==[at+1,at+2,at+3]
  (O/f'Kaizo_Baconmon_v0.9.1_{variant}.gba').write_bytes(out)
  if patch is None:patch=make_ips(src,out);(O/'Kaizo_Baconmon_v0.9.1_UPGRADE_FROM_v0.9.0.ips').write_bytes(patch)
  assert bytes(ips_apply(src,patch))==out
  assert sha(inp.read_bytes())==sha(src)
  report[variant]=dict(input_sha256=sha(src),output_sha256=sha(out),changed_bytes=changed,default_rival='WADE',input_untouched=True,save_files_edited=False)
 (O/'Kaizo_Baconmon_v0.9.1_Validation.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
