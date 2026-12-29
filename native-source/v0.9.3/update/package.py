from pathlib import Path
import sys,json,zipfile,hashlib,shutil
R=Path(__file__).parent;ROOT=R.parent;O=ROOT/'output';sys.path[:0]=[str(R/'rom'),str(ROOT/'menu-update/helpers')]
from content import ARTICLES,MENUS,SOURCES
from build import ips_apply
import importlib.util
spec=importlib.util.spec_from_file_location('rombuilder',R/'rom/build.py');b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for variant in ['BASE','Run001','CURRENT_RUN_0006']:
 old=bytes(ips_apply((O/f'Kaizo_Baconmon_v0.8.8_{variant}.gba').read_bytes(),(O/'Kaizo_Baconmon_v0.9.2_UPGRADE_FROM_v0.8.8.ips').read_bytes()))
 expected=json.loads((R/'previous-validation.json').read_text())[variant]['output_sha256'];assert hashlib.sha256(old).hexdigest()==expected
 new=(O/f'Kaizo_Baconmon_v0.9.3_{variant}.gba').read_bytes()
 patch=b.strict_ips(old,new)
 if variant=='BASE':(O/'Kaizo_Baconmon_v0.9.3_UPGRADE_FROM_v0.9.2.ips').write_bytes(patch);basepatch=patch
 assert patch==basepatch and bytes(ips_apply(old,patch))==new
 # All seed data, expanded battle mechanics and ordinary engine code are unchanged.
 for name,n in [('gSpeciesInfo',412*28),('gBattleMoves',355*12),('gLevelUpLearnsets',412*4),('sTMHMLearnsets',412*8),('gTrainers',743*40)]:
  at=b.S[name]-0x8000000;assert new[at:at+n]==old[at:at+n]
 assert new[0x800000:]==old[0x800000:]
rules=['# Kaizo Baconmon v0.9.3\n\nDeveloped by xbaconator9000x.\n']
keys=['bacon_intro','bacon_setup','bacon_selection','bacon_catches','bacon_clauses','bacon_moves','bacon_items','bacon_healing','bacon_progress','classic','modern_split','modern_a','modern_b','modern_c','modern_limits','score_rules','score_clean','score_limits','credits_challenges','credits_tracker','credits_rom']
for k in keys:rules+=['\n## '+ARTICLES[k]['title']+'\n\n'+ARTICLES[k]['text']+'\n']
rules+=['\n## Sources\n\n'+json.dumps(SOURCES,indent=2,ensure_ascii=False)+'\n']
(O/'Kaizo_Baconmon_v0.9.3_Rules.md').write_text(''.join(rules))
(O/'Kaizo_Baconmon_v0.9.3_README.md').write_text('''# Kaizo Baconmon v0.9.3

Developed by xbaconator9000x.

The lab aide and both Viridian friendship helpers now say:

“Try the machine in Oak's lab if you want to make your Pokémon like or hate you more!”

Those three NPCs no longer change friendship. Oak's lab machine still offers Maximise, Plummet and Cancel.

Nuz-guide > Kaizo Baconmon > Full rules now contains a complete set of playable rules, including inherited Standard, Ultimate and Kaizo restrictions and the Baconmon exceptions. The second rules menu covers moves, abilities, items, healing and FireRed progression. Battle mode descriptions and the scoring menus remain available. The standalone Rules file includes those sections too.

Use Run001 for the existing first randomized seed, CURRENT_RUN_0006 for the previously supplied run, or BASE as the foundation to randomize. The IPS upgrades v0.9.2 Baconmon ROMs; it is not a patch for clean FireRed. Do not apply it to unrelated hacks.

Keep your original ROM and saves. Save normally in-game before changing ROMs, close the emulator, and make a copy of the battery save for the new ROM filename. Do not resume an old quick-save/state after a ROM update. This release changes no save layout and requires no save conversion. No save file was edited.

The Android APK is unchanged: v0.7.5 remains compatible. The app's score and ROM clean-clear log remain separate.

Validation details are in the test report. A full challenge playthrough and Android hardware testing are outside these checks.
''')
with zipfile.ZipFile(O/'Kaizo_Baconmon_v0.9.3_Source_and_Patch.zip','w',zipfile.ZIP_DEFLATED) as z:
 for p in sorted(R.rglob('*')):
  if p.is_file() and '__pycache__' not in p.parts and p.suffix not in ['.state','.ppm']:z.write(p,'update/'+str(p.relative_to(R)))
 for p in [O/'Kaizo_Baconmon_v0.9.3_UPGRADE_FROM_v0.9.2.ips',O/'Kaizo_Baconmon_v0.9.3_UPGRADE_FROM_v0.8.8.ips',O/'Kaizo_Baconmon_v0.9.3_README.md',O/'Kaizo_Baconmon_v0.9.3_Rules.md',O/'Kaizo_Baconmon_v0.9.3_Validation.json']:
  z.write(p,p.name)
 z.writestr('SOURCE_BASE.txt','Apply the update folder alongside the source folders from Kaizo_Baconmon_v0.9.2_Source_and_Patches.zip. This update reuses the tested native executable and relocates its immutable string pointers. Inputs are the hash-checked v0.8.8 ROMs. No ARM compiler is needed for this text/script release. Python dependencies: capstone, unicorn, pillow; desktop UI tests also need mGBA and the included emu.c wrapper. Existing notices and licences remain in the v0.9.2 source package.\n')
print('Packaged v0.9.3; one identical, seed-preserving patch passed for all three ROMs.')
