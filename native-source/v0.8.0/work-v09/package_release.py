from pathlib import Path
import zipfile,json,hashlib,shutil
R=Path(__file__).parent.resolve();base=R.parent;O=R/'output'
# Copyable current seed with the user's established basename. No save files.
with zipfile.ZipFile(O/'Kaizo_Baconmon_v0.8.0_Current_Run_0006.zip','w',zipfile.ZIP_DEFLATED,9) as z:
 z.write(O/'Kaizo_Baconmon_v0.8.0_CURRENT_RUN_0006.gba','FireRed_1.1_FasterFireRed_v1.3.2_TEST-0006.gba')
 z.writestr('READ_ME_FIRST.txt',"Updated seed0006 ROM only. Your ongoing run remains Classic. Keep your latest normal .sav and match its basename to this ROM. Back up both before replacing anything. No older save is included; this download cannot restore progress newer than your own save. Choose Modern on a NEW game with a separate save.\n")
# Actual source, not build caches or original commercial/user inputs.
paths=[]
for p in (R/'android-project').rglob('*'):
 if not p.is_file():continue
 rel=p.relative_to(R/'android-project')
 if any(x in ['build','.gradle','.git','.kotlin'] for x in rel.parts) or p.name=='local.properties':continue
 paths.append(p)
paths+=list(R.glob('*.py'))
paths=[p for p in paths if p.name not in ['run_gradle.py','test_sturdy_battle.py','test_sturdy_second.py','test_battle.py','test_save_menu.py']]
paths+=list((R/'native').glob('*'))
paths+=list((R/'assets/rom').glob('*'))+[R/'assets/title_layer.png']
paths+=[base/'work-v07/build_release.py']
paths+=list((base/'work-v07/recovered/licenses').rglob('*'))
paths+=list((base/'work-v07/recovered/upstream-notices').rglob('*'))
paths+=[base/'work-v07/recovered/README.md']
paths+=list((base/'work-v07/recovered/rom-source/source').rglob('*.py'))
paths+=list((base/'work-v07/recovered').glob('*.py'))
paths+=[base/'work-v07/recovered/tests/fixtures'/n for n in ['emu.c','uc_helpers.py']]
paths+=list((base/'work-v08/assets').glob('*'))
paths+=[R/'upstream/showdown-moves.json']
paths+=[R/n for n in ['rom-manifest.json','native-test-results.json','more-results.json','battle-results.json','compatibility-results.json','animation-results.json','save-results.json','native-body-audit.json','android-results.json','android-changed-files.json'] if (R/n).exists()]
paths+=list(O.glob('*.md'))
with zipfile.ZipFile(O/'Kaizo_Baconmon_v0.8.0_Source.zip','w',zipfile.ZIP_DEFLATED,9) as z:
 for p in sorted(set(paths)):
  if p.is_file() and '__pycache__' not in p.parts:z.write(p,p.relative_to(base))
 z.writestr('SOURCE_README.txt','Native ROM v0.8.0 and Android companion v0.7.0 source. See work-v09/output/BUILD_NATIVE.md and README. Bring the three original v0.7.0 ROM inputs into work-v09/downloads; commercial ROMs, user saves and toolchains are intentionally excluded. For Android open work-v09/android-project. Native test fixtures are temporary only and are not installed in release ROMs.\n')
# Freeze report copies next to downloads.
for name in ['rom-manifest.json','native-test-results.json','more-results.json','battle-results.json','compatibility-results.json','animation-results.json','save-results.json','native-body-audit.json','android-results.json','android-changed-files.json']:
 if (R/name).exists():shutil.copy2(R/name,O/name)
checks=[]
for p in sorted(O.iterdir()):
 if p.is_file() and p.name!='SHA256SUMS.txt':checks.append(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+p.name)
(O/'SHA256SUMS.txt').write_text('\n'.join(checks)+'\n')
print('Packaged',len(paths),'source files')
