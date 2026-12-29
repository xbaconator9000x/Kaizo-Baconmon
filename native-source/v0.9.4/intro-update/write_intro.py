from pathlib import Path
import runpy,json
R=Path(__file__).parent/'rom'
data=runpy.run_path(str(R.parent.parent/'update/rom/content.py'))
A,M,S=(data[k] for k in ['ARTICLES','MENUS','SOURCES'])
changes="""I implemented the following changes from core Kaizo Ironmon:

- Start in Oak's lab after choosing your gender, name and rival's name. The opening rival battle still happens at level 8.

- Choose Classic or Modern at the start. Classic keeps Gen III battles. Modern adds the physical/special move split and updates existing abilities. It does not add abilities, learnsets or BST changes.

- Pick a starter ball before seeing the choices and keep that same position across runs. Your chosen starter is legal regardless of BST. This replaces normal starter selection. It does not allow over-limit wild pivots.

- Start with a Master Ball and five Poke Balls for legal catches.

- Early encounters rotate as they do in Ironmon VS.

- Use field HMs without teaching them or carrying an HM friend. You still need the HM, badge and normal story prerequisites. Fly from the Town Map.

- Rock Tunnel is already lit, so you do not need Flash to see there.

- Use the Move Reminder in the Move Deleter's Fuchsia house. Each successful relearn costs one TM of your choice. The usual Sketch restriction still applies.

- Use Oak's lab machine to maximise or plummet your runner's friendship. The former friendship helpers point you there.

- Use the Viridian Forest nurse even when poisoned. Dungeon beds and other optional dungeon healers remain banned.

- Chance-based hidden items are guaranteed to appear at their normal refresh. Collect each renewable location once; farming is still banned.

- Track progress with the 33-point VS-style score and dungeon-clear log. The Android tracker keeps personal records and run history. A dungeon bonus requires all its trainers in one visit without optional Center-equivalent healing.

- Press L while choosing an attack to read its description. Move summaries show physical, special and status symbols.

- A Baconmon title screen starring Grumpig.

- Start with Nuz-guide: the complete Baconmon rules, other challenge formats, mode details, scoring, credits and ROM information.

The Android tracker adds persistent records and backups, GachaMon cards and ratings, observed enemy moves and abilities, notes, encounter information and adjustable speed controls. The ROM's clean-clear log and the app's score record are separate.

Everything else follows the full Kaizo Baconmon rules in this guide. Built-in conveniences do not waive the remaining restrictions."""
intro="""I made Kaizo Baconmon as a quality-of-life take on Kaizo Ironmon: Ironmon, but tastier.

Some changes are based on or inspired by Ironmon VS, with a few extra conveniences I wanted for my own runs. It keeps the Kaizo challenge, with less fiddling between fights.

"""+changes
A['bacon_intro']={'title':'Ironmon, but tastier','text':intro}
A['bacon_changes']={'title':'Core changes','text':changes}
A['bacon_goal']={'title':'Goal and run rules','text':"Reach the Hall of Fame with one surviving runner. A fainted runner ends the run. Start the next attempt on a newly randomized seed. Do not reload to undo a loss, bad catch, move choice or other result.\n\nThe Full rules pages include the inherited Standard, Ultimate and Kaizo restrictions with the Baconmon changes applied. Read both rules menus, the battle mode pages and the point rules. You do not need to combine rules from the other challenge directories.\n\nAgree on the same mode, starter-ball assignments and rules before a VS run. All restrictions still apply when the game or tracker allows an illegal action."}
M['bacon']['items']=[('Introduction','bacon_intro'),('Core changes','bacon_changes'),('Full rules','bacon_rules'),('Classic / Modern','modes'),('Helpers and fees','bacon_helpers'),('Points and clears','bacon_points'),('Back','root')]
M['bacon_rules']['items'][0]=('Goal and run rules','bacon_goal')
(R/'content.py').write_text('ARTICLES = '+repr(A)+'\nMENUS = '+repr(M)+'\nSOURCES = '+repr(S)+'\n')
(R/'content.json').write_text(json.dumps(dict(articles=A,menus=M,sources=S),indent=2,ensure_ascii=False))
for name in ['build.py']:
 p=R/name;p.write_text(p.read_text().replace('v0.9.3','v0.9.4'))
for name in ['test_rom_ui.py','test_friendship.py']:
 p=R.parent/name;p.write_text(p.read_text().replace('v0.9.3','v0.9.4'))
