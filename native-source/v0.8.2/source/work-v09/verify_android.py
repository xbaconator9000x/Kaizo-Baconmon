from pathlib import Path
import zipfile,json,hashlib,subprocess,os,xml.etree.ElementTree as ET,shutil
R=Path(__file__).parent.resolve();P=R/'android-project';O=R/'output';apk=P/'app/build/outputs/apk/debug/ironmon_emulator.apk';assert apk.is_file(),apk
results={}
for target in ['jvmTest','linuxX64Test']:
 files=list((P/'tracker-core/build/test-results'/target).glob('TEST-*.xml'));assert files,target
 totals={'tests':0,'failures':0,'errors':0,'skipped':0}
 for p in files:
  root=ET.parse(p).getroot()
  for k in totals:totals[k]+=int(root.get(k,0))
 assert totals['tests']>=39 and totals['failures']==totals['errors']==0,(target,totals)
 results[target]=totals
with zipfile.ZipFile(apk) as z,zipfile.ZipFile(R/'downloads/Kaizo_Baconmon_v0.7.0_Source.zip') as old:
 libs=[n for n in z.namelist() if n.startswith('lib/') and n.endswith('.so')];assert len(libs)==15,libs
 for n in libs:
  source='work-v08/android-project/app/src/main/jniLibs/'+n[4:]
  assert hashlib.sha256(z.read(n)).digest()==hashlib.sha256(old.read(source)).digest(),n
 results['native_libraries']='All 15 packaged native libraries are byte-identical to the previous source release.'
 assert any(b'BaconModeReader;' in z.read(n) for n in z.namelist() if n.endswith('.dex'))
 results['modern_mode_code']='BaconModeReader is present in the packaged DEX.'
env=os.environ.copy();env['JAVA_HOME']=str(R/'toolchain/jdk-system');env['JAVA_TOOL_OPTIONS']='-Djava.home='+env['JAVA_HOME'];sdk=R/'toolchain/android-sdk/build-tools/34.0.0'
a=subprocess.run([str(sdk/'aapt'),'dump','badging',str(apk)],env=env,capture_output=True,text=True,check=True).stdout
assert "name='hh.game.mgba_android.wadevs'" in a and "versionCode='127'" in a,a[:400]
results['package_badging']=a.splitlines()[0]
s=subprocess.run([str(sdk/'apksigner'),'verify','--print-certs',str(apk)],env=env,capture_output=True,text=True,check=True).stdout
cert='89d933a20482e790149b8b948b13771dde69b211ff31cb1130ceac02eab581e1';assert cert in s,s
results['signing_certificate_sha256']=cert;results['apk_sha256']=hashlib.sha256(apk.read_bytes()).hexdigest();results['device_testing']='No physical Android installation/layout test performed.'
shutil.copy2(apk,O/'IronMon_BACON_Edition_v0.7.0.apk');(R/'android-results.json').write_text(json.dumps(results,indent=2)+'\n');print(json.dumps(results,indent=2))
