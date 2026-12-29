from pathlib import Path
import sys,struct,zlib,json,hashlib
R=Path(__file__).parent.resolve();sys.path.insert(0,str(R));from emu import Emu
original=R/'downloads/FireRed_1.1_FasterFireRed_v1.3.2_TEST-0006(1).ss0';data=original.read_bytes();pos=8;raw=None
while pos<len(data):
 size=struct.unpack_from('>I',data,pos)[0];tag=data[pos+4:pos+8];chunk=data[pos+8:pos+8+size]
 if tag==b'gbAs':raw=zlib.decompress(chunk)
 pos+=size+12
assert raw is not None
originalhash=hashlib.sha256(data).hexdigest()
def snapshot(e):
 s1=e.read32(0x03005008);s2=e.read32(0x0300500c);assert 0x02000000<=s1<0x02040000
 read=lambda a,n:bytes(e.read8(a+i) for i in range(n))
 return {'party':read(0x02024284,e.read8(0x02024029)*100).hex(),'count':e.read8(0x02024029),'identity':read(s2,14).hex(),'items_keys_balls_tms_berries':read(s1+0x310,0x2e8).hex(),'money':read(s1+0x290,8).hex(),'flags':read(s1+0xee0,0x120).hex(),'vars':read(s1+0x1000,0x200).hex(),'position':read(s1,6).hex(),'mode':e.read16(s1+0x11fe)}
snaps=[]
for version in ['0.7.0','0.8.0']:
 rom=R/('downloads' if version=='0.7.0' else 'output')/f'Kaizo_Baconmon_v{version}_CURRENT_RUN_0006.gba';state=bytearray(raw);struct.pack_into('<I',state,8,zlib.crc32(rom.read_bytes()));tmp=R/f'compat-{version}.state';tmp.write_bytes(state)
 e=Emu(rom);e.load(tmp);snaps.append(snapshot(e));e.frames(60);e.shot(R/f'current-{version}.png');assert e.read16(e.read32(0x03005008)+0x11fe)!=0xbc01;e.done()
assert snaps[0]==snaps[1];assert hashlib.sha256(original.read_bytes()).hexdigest()==originalhash
checks=['The supplied current-run checkpoint loads in both ROM versions with identical party, trainer identity, bag, money, flags, vars and map position.','The existing run remains Classic; its save file was not modified.']
(R/'compatibility-results.json').write_text(json.dumps({'passed':checks,'source_checkpoint_sha256':originalhash,'party_sha256':hashlib.sha256(bytes.fromhex(snaps[0]['party'])).hexdigest()},indent=2)+'\n');print(checks)
