"""Generate checked BPS patches and offline browser update manifests.

All inputs are read-only. Patches reconstruct existing, validated releases;
this does not compile or change the ROM or APK features.
"""
from pathlib import Path
import hashlib,json,struct,zlib,zipfile,base64
ROOT=Path(__file__).resolve().parent.parent;O=ROOT/'source/output';I=ROOT/'patch-inputs';D=ROOT/'intro-patch-kit';P=D/'patches'
P.mkdir(parents=True,exist_ok=True)
def sha(b):return hashlib.sha256(b).hexdigest()
def crc(b):return zlib.crc32(b)&0xffffffff
def vint(n):
 out=bytearray()
 while True:
  x=n&127;n>>=7
  if n==0:out.append(x|128);return bytes(out)
  out.append(x);n-=1
def readint(b,p):
 n=0;s=1
 while True:
  x=b[p];p+=1;n+=(x&127)*s
  if x&128:return n,p
  s<<=7;n+=s
def ips(src,p):
 out=bytearray(src);at=5;assert p[:5]==b'PATCH'
 while p[at:at+3]!=b'EOF':
  a=int.from_bytes(p[at:at+3],'big');n=int.from_bytes(p[at+3:at+5],'big');at+=5
  if n:v=p[at:at+n];at+=n
  else:n=int.from_bytes(p[at:at+2],'big');v=p[at+2:at+3]*n;at+=3
  out[a:a+n]=v
 return bytes(out)
def rom_actions(src,dst):
 assert len(src)==len(dst)
 actions=[];i=0
 while i<len(dst):
  same=src[i]==dst[i];start=i;i+=1
  if same:
   while i<len(dst) and src[i]==dst[i]:i+=1
   actions.append(('s',start,i-start))
  else:
   # Coalescing eight-byte unchanged gaps is safe for exact-hash BPS inputs.
   while i<len(dst):
    if src[i]==dst[i] and src[i:i+8]==dst[i:i+8]:break
    i+=1
   actions.append(('l',start,i-start))
 return actions
def apk_actions(src,dst,source_path,target_path):
 def block(raw,e):
  n,x=struct.unpack_from('<HH',raw,e.header_offset+26);a=e.header_offset+30+n+x
  return a,raw[a:a+e.compress_size]
 spans=[]
 with zipfile.ZipFile(source_path) as az,zipfile.ZipFile(target_path) as bz:
  old={e.filename:e for e in az.infolist()}
  for e in bz.infolist():
   prior=old.get(e.filename)
   if prior is None or not e.compress_size:continue
   a,v=block(src,prior);b,w=block(dst,e)
   if v==w:spans.append((b,a,len(w)))
 spans.sort();actions=[];at=0
 for pos,source,n in spans:
  assert pos>=at
  if pos>at:actions.append(('l',at,pos-at))
  actions.append(('s',source,n));at=pos+n
 if at<len(dst):actions.append(('l',at,len(dst)-at))
 return actions
def bps(src,dst,actions,meta):
 m=json.dumps(meta,separators=(',',':')).encode();out=bytearray(b'BPS1'+vint(len(src))+vint(len(dst))+vint(len(m))+m)
 pos=0;relative=0
 for kind,at,n in actions:
  assert n>0
  if kind=='l':out+=vint(((n-1)<<2)|1)+dst[at:at+n]
  elif at==pos:out+=vint((n-1)<<2)
  else:
   out+=vint(((n-1)<<2)|2);delta=at-relative;out+=vint((abs(delta)<<1)|(delta<0));relative=at+n
  pos+=n
 assert pos==len(dst)
 out+=struct.pack('<II',crc(src),crc(dst));out+=struct.pack('<I',crc(out));return bytes(out)
def apply_bps(src,p):
 assert p[:4]==b'BPS1' and crc(p[:-4])==struct.unpack_from('<I',p,len(p)-4)[0]
 assert crc(src)==struct.unpack_from('<I',p,len(p)-12)[0]
 n,i=readint(p,4);assert n==len(src)
 length,i=readint(p,i);m,i=readint(p,i);i+=m;out=bytearray();rel=0;tr=0
 while len(out)<length:
  v,i=readint(p,i);kind=v&3;n=(v>>2)+1
  if kind==0:out+=src[len(out):len(out)+n]
  elif kind==1:out+=p[i:i+n];i+=n
  elif kind==2:
   delta,i=readint(p,i);rel+=-(delta>>1) if delta&1 else delta>>1;out+=src[rel:rel+n];rel+=n
  else:
   delta,i=readint(p,i);tr+=-(delta>>1) if delta&1 else delta>>1
   for _ in range(n):out.append(out[tr]);tr+=1
 assert i==len(p)-12 and crc(out)==struct.unpack_from('<I',p,len(p)-8)[0]
 return bytes(out)
class Bundle:
 def __init__(self,kind):self.kind=kind;self.routes=[];self.pool=[];self.index={};self.latest=[]
 def add(self,label,src,dst,actions,filename,outname,install):
  commands=[]
  for kind,at,n in actions:
   if kind=='s':commands.append([0,at,n]);continue
   end=at+n
   while at<end:
    nxt=min(end,((at//16384)+1)*16384);data=dst[at:nxt];h=sha(data)
    if h not in self.index:self.index[h]=len(self.pool);self.pool.append(data)
    commands.append([1,self.index[h]]);at=nxt
  meta=dict(label=label,input_sha256=sha(src),output_sha256=sha(dst),input_bytes=len(src),output_bytes=len(dst),output_name=outname,patch=filename,install=install)
  raw=bps(src,dst,actions,meta);assert apply_bps(src,raw)==dst
  (P/filename).write_bytes(raw)
  self.routes.append(meta|dict(commands=commands,patch_bytes=len(raw),patch_sha256=sha(raw)))
  print(label,'patch',len(raw),'bytes',flush=True)
 def finish(self):
  offsets=[];pool=bytearray()
  for b in self.pool:offsets.append([len(pool),len(b)]);pool+=b
  data=dict(kind=self.kind,routes=self.routes,pool=offsets,latest=self.latest)
  (ROOT/'intro-patcher'/f'{self.kind}-manifest.json').write_text(json.dumps(data,separators=(',',':')))
  payload=zlib.compress(pool,9);(ROOT/'intro-patcher'/f'{self.kind}-payload.txt').write_text(base64.b64encode(payload).decode())
  return dict(kind=self.kind,routes=[{k:v for k,v in r.items() if k!='commands'} for r in self.routes],literal_bytes=len(pool),compressed_literal_bytes=len(payload))
def main():
 rom=Bundle('rom');apk=Bundle('apk');target=O/'Kaizo_Baconmon_v0.9.4_BASE.gba';dst=target.read_bytes()
 clean=(I/'Pokemon - Fire Red Version (U) (V1.1).gba').read_bytes();assert hashlib.sha1(clean).hexdigest()=='dd5945db9b930750cb39d00c84da8571feebf417'
 faster=ips(clean,(I/'Faster.FireRed.1.3.2(1).ips').read_bytes())
 for label,src,filename in [('Clean US FireRed 1.1',clean,'ROM_FULL_FROM_CLEAN_FIRERED_1.1.bps'),('Unrandomized Faster FireRed 1.3.2',faster,'ROM_FULL_FROM_FASTER_FIRERED_1.3.2.bps')]:
  rom.add(label,src,dst,rom_actions(src,dst),filename,'Kaizo_Baconmon_v0.9.4_BASE.gba','New-run foundation. Randomize this BASE ROM with the FireRed Kaizo preset before starting a run. This patch does not upgrade an arbitrary existing randomized seed.')
 for variant in ['BASE','Run001','CURRENT_RUN_0006']:
  base=(O/f'Kaizo_Baconmon_v0.8.8_{variant}.gba').read_bytes();versions={'0.8.8':base}
  for version in ['0.9.0','0.9.2','0.9.3']:versions[version]=ips(base,(O/f'Kaizo_Baconmon_v{version}_UPGRADE_FROM_v0.8.8.ips').read_bytes())
  v=bytearray(versions['0.9.0']);symbols=json.loads((ROOT/'source/source/work-v09/native/original-symbols.json').read_text());a=symbols['gNameChoice_Gary']-0x8000000;v[a:a+5]=bytes.fromhex('d1bbbebfff');versions['0.9.1']=bytes(v)
  dst=(O/f'Kaizo_Baconmon_v0.9.4_{variant}.gba').read_bytes();rom.latest.append(dict(sha256=sha(dst),name=f'Kaizo Baconmon v0.9.4 {variant}'))
  for version,src in sorted(versions.items()):
   known=json.loads((O/f'Kaizo_Baconmon_v{version}_Validation.json').read_text())[variant]['output_sha256'];assert sha(src)==known,(version,variant)
   rom.add(f'Baconmon v{version} {variant}',src,dst,rom_actions(src,dst),f'ROM_UPDATE_v{version}_{variant}.bps',f'Kaizo_Baconmon_v0.9.4_{variant}.gba','Existing Baconmon seed preserved. Save normally, close the emulator, and back up the battery save. Keep the original ROM filename to keep its save association, or copy the battery save to match the new filename. Do not resume an old quick-save state.')
 report=dict(rom=rom.finish(),checks='Each BPS reconstructs the released ROM exactly. Original files are read only.')
 (D/'Patch_Manifest.json').write_text(json.dumps(report,indent=2))
if __name__=='__main__':main()
