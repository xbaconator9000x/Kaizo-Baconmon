"""v0.8.3: relocate native title-map rows, preserving all existing artwork.

Input: exact v0.8.2 ROMs under output/ (never modified).
Output: separate v0.8.3 files, plus one IPS for all three variants.
"""
from pathlib import Path
import sys,struct,json,hashlib
R=Path(__file__).resolve().parent;ROOT=R.parent;O=ROOT/'output'
sys.path.insert(0,str(ROOT/'menu-update/helpers'))
from build import make_ips,ips_apply

def unlz(data):
 assert data[0]==0x10
 size=int.from_bytes(data[1:4],'little');p=4;out=bytearray()
 while len(out)<size:
  flags=data[p];p+=1
  for bit in range(7,-1,-1):
   if len(out)>=size:break
   if flags&(1<<bit):
    a,b=data[p:p+2];p+=2;length=(a>>4)+3;distance=((a&15)<<8|b)+1
    for _ in range(length):out.append(out[-distance])
   else:out.append(data[p]);p+=1
 return bytes(out),p

def literal(data):
 return b'\x10'+len(data).to_bytes(3,'little')+b''.join(b'\x00'+data[i:i+8] for i in range(0,len(data),8))

def sha(data):return hashlib.sha256(data).hexdigest()
def main():
 old=json.loads((O/'Kaizo_Baconmon_v0.8.2_Validation.json').read_text())
 report={};patch=None
 for variant,previous in old.items():
  source=O/f'Kaizo_Baconmon_v0.8.2_{variant}.gba';src=source.read_bytes()
  assert sha(src)==previous['output_sha256'],'Exact v0.8.2 input required'
  address=struct.unpack_from('<I',src,0x78ab0)[0]-0x08000000
  tilemap,used=unlz(src[address:]);assert len(tilemap)==2048
  rows=[tilemap[i*64:(i+1)*64] for i in range(32)]
  # Both labels already reside in the same 8bpp title layer. Move map cells,
  # keeping their original tile indices, flip bits, palette and exact pixels.
  original=list(rows);empty=bytes(64)
  assert any(any(row) for row in original[8:12]) and any(any(row) for row in original[13:19])
  for row in list(range(8,12))+list(range(13,19)):rows[row]=empty
  rows[7:13]=original[13:19]  # FireRed Version: up 48 pixels, below Pokemon.
  rows[14:18]=original[8:12]  # Kaizo Baconmon: down 48 pixels, lower left.
  assert rows[:7]==original[:7] and rows[19:]==original[19:]
  encoded=literal(b''.join(rows));assert len(encoded)==used
  out=bytearray(src);out[address:address+used]=encoded
  assert src[:address]==out[:address] and src[address+used:]==out[address+used:]
  assert out[0x800000:]==src[0x800000:]
  if patch is None:
   patch=make_ips(src,out);(O/'Kaizo_Baconmon_v0.8.3_UPGRADE_FROM_v0.8.2.ips').write_bytes(patch)
  assert bytes(ips_apply(src,patch))==out
  (O/f'Kaizo_Baconmon_v0.8.3_{variant}.gba').write_bytes(out)
  report[variant]={'input_sha256':sha(src),'output_sha256':sha(out),'tilemap_offset':address,'encoded_length':used,'changed_bytes':sum(a!=b for a,b in zip(src,out)),'FireRed_Version_delta_y':-48,'Kaizo_Baconmon_delta_y':48}
  assert sha(source.read_bytes())==previous['output_sha256']
 (O/'Kaizo_Baconmon_v0.8.3_Validation.json').write_text(json.dumps(report,indent=2)+'\n')
 print(json.dumps(report,indent=2))

if __name__=='__main__':main()
