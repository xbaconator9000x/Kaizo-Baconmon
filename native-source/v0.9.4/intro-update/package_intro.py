from pathlib import Path
import sys,json,zipfile,hashlib,importlib.util
R=Path(__file__).parent;ROOT=R.parent;O=ROOT/'output';sys.path.insert(0,str(R/'rom'))
from content import ARTICLES,MENUS,SOURCES
spec=importlib.util.spec_from_file_location('builder',R/'rom/build.py');b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b)
patch=None
for variant in ['BASE','Run001','CURRENT_RUN_0006']:
 old=(O/f'Kaizo_Baconmon_v0.9.3_{variant}.gba').read_bytes();new=(O/f'Kaizo_Baconmon_v0.9.4_{variant}.gba').read_bytes()
 p=b.strict_ips(old,new)
 if patch is None:patch=p
 assert p==patch and bytes(b.ips_apply(old,p))==new
 # This release changes guide text/scripts and their immutable pointers only.
 allowed=set(range(0x760000,0x780000))|set(range(641900,641904))|set(range(643048,643052))
 v=json.loads((O/'Kaizo_Baconmon_v0.9.4_Validation.json').read_text())[variant]
 for d in v['dialogue']:
  for at in d['pointer_sites']:allowed.update(range(at,at+4))
 for d in v['friendship_scripts']:
  at=d['address']-0x8000000;allowed.update(range(at,at+len(bytes.fromhex(d['after']))))
 item=b.S['gItems']-0x8000000+347*44;allowed.update(range(item,item+44))
 assert all(a==v or i in allowed for i,(a,v) in enumerate(zip(old,new))),variant
(O/'Kaizo_Baconmon_v0.9.4_UPGRADE_FROM_v0.9.3.ips').write_bytes(patch)
keys=['bacon_intro','bacon_changes','bacon_goal','bacon_setup','bacon_selection','bacon_catches','bacon_clauses','bacon_moves','bacon_items','bacon_healing','bacon_progress','classic','modern_split','modern_a','modern_b','modern_c','modern_limits','score_rules','score_clean','score_limits']
md='# Kaizo Baconmon v0.9.4\n\nDeveloped by xbaconator9000x.\n\n'
for key in keys:md+='## '+ARTICLES[key]['title']+'\n\n'+ARTICLES[key]['text']+'\n\n'
(O/'Kaizo_Baconmon_v0.9.4_Guide.md').write_text(md)
(O/'Kaizo_Baconmon_v0.9.4_README.md').write_text('''# Kaizo Baconmon v0.9.4

Developed by xbaconator9000x.

The Baconmon menu now opens with Introduction, Core changes and Full rules. The intro explains the "Ironmon, but tastier" idea, the Ironmon VS inspiration and the extra conveniences, followed by the changes in point form. Core changes repeats that list without the introduction. Full rules remains a complete playable ruleset.

This is a guide text/menu update. Battle rules, saves, randomized seed data and the APK are unchanged. APK v0.7.5 remains compatible.

The IPS updates a supported v0.9.3 Baconmon ROM; it is not for clean FireRed or an unrelated randomized seed. The offline HTML updater supports the same verified clean/Faster inputs and earlier released variants as before, plus v0.9.3. Its BPS patches use exact input checks.

Keep the original ROM and battery save. Save normally, close the emulator, then copy the battery save so its name matches the updated ROM, or retain the original ROM filename after backing up the old file. Continue from the normal in-game save, not an old quick-save state. No save file is converted or edited.

The source update overlays the v0.9.2 source package alongside the v0.9.3 update. Copy intro-update into the source tree, run write_intro.py, then rom/build.py. The builder reuses the v0.9.2 native executable, relocating only immutable text pointers. It reads the same audited v0.8.8 ROM inputs as previous builds. Required third-party sources and notices remain in the earlier full source archive.
''')
files=[R/'write_intro.py',R/'package_intro.py',R/'test_rom_ui.py',R/'test_friendship.py',R/'previous-validation.json']
files+=[p for p in (R/'rom').rglob('*') if p.is_file() and '__pycache__' not in p.parts]
with zipfile.ZipFile(O/'Kaizo_Baconmon_v0.9.4_Source_and_Patches.zip','w',zipfile.ZIP_DEFLATED) as z:
 for p in files:z.write(p,'intro-update/'+str(p.relative_to(R)))
 for suffix in ['UPGRADE_FROM_v0.9.3.ips','UPGRADE_FROM_v0.8.8.ips','Validation.json','Guide.md','README.md','UI_Tests.json']:
  p=O/f'Kaizo_Baconmon_v0.9.4_{suffix}';z.write(p,p.name)
 for p in sorted((ROOT.parent/'intro-patcher').glob('*')):
  if p.suffix in ['.py','.js','.cjs']:z.write(p,'intro-patcher/'+p.name)
 for p in sorted((ROOT.parent/'intro-patch-kit').rglob('*')):
  if p.is_file() and p.suffix!='.html':z.write(p,'patches/'+str(p.relative_to(ROOT.parent/'intro-patch-kit')))
 z.write(ROOT.parent/'patch-kit/PATCHER_LICENSE.txt','PATCHER_LICENSE.txt')
print('v0.9.3 -> v0.9.4 changes limited to guide content and pointers; one IPS passed on all three seed variants.')
