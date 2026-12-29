from pathlib import Path
import shutil,json,zipfile,hashlib,xml.etree.ElementTree as E
R=Path(__file__).parent.resolve();P=R.parent/'work-v07';O=R/'output';V=R/'validation';V.mkdir(exist_ok=True)
counts={}
for target in ['jvmTest','linuxX64Test']:
 n=f=e=0
 for p in (R/'android-project/tracker-core/build/test-results'/target).glob('TEST-*.xml'):
  root=E.parse(p).getroot();n+=int(root.attrib['tests']);f+=int(root.attrib['failures']);e+=int(root.attrib['errors']);shutil.copy2(p,V/(target+'-'+p.name))
 assert n==38 and f==e==0,(target,n,f,e);counts[target]={'tests':n,'failures':f,'errors':e}
(V/'test-summary.json').write_text(json.dumps(counts,indent=2)+'\n')
shutil.copy2(R/'native-gradle-retry.log',V/'native-build.log')
shutil.copy2(R/'SOURCE_BUILD.md',V/'SOURCE_BUILD.md')
for n in ['rom-test-results.json','apk-validation.json','rom-manifest.json']:shutil.copy2(R/n,V/n)
# Keep original binary filename inside the current-run archive.
shutil.copy2(O/'README_v0.7.0.md',O/'current-run/READ_ME_FIRST.md')
with zipfile.ZipFile(O/'Kaizo_Baconmon_v0.7.0_CURRENT_RUN_0006.zip','w',zipfile.ZIP_DEFLATED) as z:
 for f in (O/'current-run').iterdir():z.write(f,f.name)
source=O/'Kaizo_Baconmon_v0.7.0_Source.zip'
with zipfile.ZipFile(source,'w',zipfile.ZIP_DEFLATED) as z:
 for f in (R/'android-project').rglob('*'):
  rel=f.relative_to(R/'android-project')
  if not f.is_file() or any(x in ['build','.gradle','.git'] for x in rel.parts) or f.name=='local.properties':continue
  z.write(f,str(Path('work-v08/android-project')/rel))
 for name in ['build_rom.py','check_rom.py','check_tutor.py','run_gradle.py','SOURCE_BUILD.md','package_release.py']:
  z.write(R/name,'work-v08/'+name)
 for folder in ['assets','validation']:
  for f in (R/folder).rglob('*'):
   if f.is_file():z.write(f,str(Path('work-v08')/f.relative_to(R)))
 for n in ['build_release.py','build-manifest.json','emu.py']:
  z.write(P/n,'work-v07/'+n)
 for n in ['title_layer.png','mascot_layer.png','background_layer.png','footer_layer.png','footer_palette.bin','original_logo_rgba.png']:
  z.write(P/'assets'/n,'work-v07/assets/'+n)
 for f in (P/'recovered').rglob('*'):
  rel=f.relative_to(P/'recovered')
  if f.is_file() and not any(x in ['rom','__pycache__'] for x in rel.parts):z.write(f,str(Path('work-v07/recovered')/rel))
 z.write(O/'README_v0.7.0.md','README.md');z.write(O/'Android_BACON_v0.6.0_FROM_v0.5.0.patch','Android_BACON_v0.6.0_FROM_v0.5.0.patch')
assert zipfile.ZipFile(source).testzip() is None
# Companion checksums and validation report remain readable outside the source archive.
shutil.copy2(V/'test-summary.json',O/'Validation_v0.7.0.json')
files=[f for f in O.iterdir() if f.is_file() and f.suffix not in ['.ppm']]
(O/'SHA256SUMS_v0.7.0.txt').write_text(''.join(hashlib.sha256(f.read_bytes()).hexdigest()+'  '+f.name+'\n' for f in sorted(files)))
print('source bytes',source.stat().st_size,'tests',counts)
