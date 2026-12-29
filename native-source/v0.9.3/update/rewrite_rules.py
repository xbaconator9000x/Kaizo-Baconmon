from pathlib import Path
import sys,json,runpy
R=Path(__file__).parent/'rom';sys.path.insert(0,str(R))
base=runpy.run_path(str(R.parent.parent/'polish-update/rom/content.py'))
ARTICLES,MENUS,SOURCES=(base[k] for k in ['ARTICLES','MENUS','SOURCES'])
def page(k,title,text):ARTICLES[k]={'title':title,'text':text.strip()}
page('bacon_intro','Kaizo Baconmon rules',"""
Reach the Hall of Fame with one surviving runner. A fainted runner ends the run. Start the next attempt on a newly randomized seed. No reloading to undo a loss, bad catch, bad move choice or other result.

These pages give the complete FireRed Kaizo Baconmon rules. Read every page under Full rules, then the mode and score pages. The other challenge directories describe other formats; their rules do not replace these.

Developed by xbaconator9000x. Based on Kaizo Ironmon by iateyourpie and Ironmon VS, with WaffleSmacker's VS extension as the scoring reference.

The fixed starter ball, starter BST exception, TM-paid Move Reminder, friendship machine and forest nurse are Baconmon allowances. Agree on the same mode and rules before playing VS.
""")
page('bacon_setup','Seed and battle setup',"""
Randomize Pokemon species, abilities, stat spreads, learnsets, trainer teams, wild encounters and items with the FireRed Kaizo preset. Use a new seed after each loss. Keep the same declared starter ball between runs.

Boost ordinary trainer and wild levels by 50%. Do not boost static encounter levels. Force trainer Pokemon to be fully evolved from level 30. Add three Pokemon to boss teams. Use Fluctuating growth for ordinary Pokemon and Slow growth for legendaries. Leave easier evolutions disabled. Randomize Pickup items with bad items excluded. Use the complete FireRed preset for the other randomizer options.

Choose Classic or Modern before the run and keep it for the whole attempt. Use Set battle style. Speed controls are allowed; undoing outcomes with save states is not.

You begin in Oak's lab after choosing your gender, name and rival name. You do not need to leave the lab to talk to Mom. The opening rival is level 8 in either mode. Fight the opening battle even if you dislike your starter.

You receive one Master Ball and five Poke Balls early. They are legal to use for catches that obey the catch rules. A Master Ball does not make an otherwise illegal pivot legal.
""")
page('bacon_selection','Starter and species limits',"""
Choose left, middle or right before seeing any starter options. Keep that position across attempts. Do not inspect the choices and switch balls. In a VS event, agree on ball positions before anyone reveals the starters.

The Pokemon in your fixed ball is legal regardless of BST. This is only a BST exception: the move, ability and held-item restrictions still apply after the lab battle.

For wild pivots, 599 BST or higher is banned. Legendary and mythical Pokemon are banned except for at most one predeclared favourite, which must be below 600 BST. Declare up to three favourite species before starting; this list never overrides Baconmon's fixed starter ball. It does not remove the level, route or catch restrictions.

An evolution is allowed to take your legal runner above the BST limit or into a legendary species. You must let every evolution happen. Do not cancel it or use an Everstone. Catching an already over-limit wild Pokemon is not the same as evolving into it.

There is no starter reroll for a bad ability or moveset. Use the lab exceptions, then avoid prohibited actions or pivot. If your runner has no legal way to continue, the run is over.
""")
page('bacon_catches','Runner, catches and pivots',"""
Use one Pokemon in battle. No backups, switching between runners, sacrifice Pokemon or extra party abilities. This ROM does not need HM friends. Do not keep extra Pokemon for Pickup, weather, item bonuses or any other advantage.

Obtain no more than six Pokemon during the run, counting your starter and accepted pivots. You may accept at most one Pokemon from each named route or area. It need not be the first encounter. Gifts and static encounters also use that area's allowance. Separate floors of one named dungeon do not create extra catches.

A catch may be at most four levels above your current runner. Commit to a pivot when you catch it, before examining its stats, moves or ability. Permanently retire the old runner; you cannot return to it later. Do not catch several candidates and compare them.

You may immediately box an unwanted catch without viewing any stats or moves and continue as if it had not been accepted. This is not permission to scout caught Pokemon or use a second battler. Throwing a ball to escape a dangerous wild encounter is allowed.

Do not deliberately knock out wild Pokemon for experience. Scout or run instead. A wild Pokemon destroying itself is not deliberate training. If you accidentally knock one out while scouting, you must pivot to a legal catch from that area before leaving or healing. If that cannot be done legally, the run cannot continue.
""")
page('bacon_clauses','Shinies, nemesis and losses',"""
You may defeat a wild shiny as a bonus knockout. Do not raise the shiny rate. This is not an extra catch allowance or permission to replace your fixed starter ball.

You may declare one nemesis species before playing. Once per run, you may deliberately defeat it in the wild. You may never catch it as a pivot. Evolving into it is allowed. Baconmon's fixed ball takes priority over ordinary Kaizo's nemesis-based starter selection.

Your runner fainting ends the attempt, including poison damage outside battle. Do not revive it, continue with a backup or recover its held item for another runner. Begin again on a newly randomized seed.

Save normally to stop playing and continue later. Save states may be used as a suspension tool only if they do not undo outcomes or reveal information you then act on in an earlier state. No resets for better damage rolls, encounters, catches or rewards.

Each trainer can be defeated once. No VS Seeker grinding. Collect each renewable item location once; do not farm respawning hidden items. Guaranteed hidden-item appearances change availability, not that restriction.
""")
page('bacon_moves','Moves, TMs and abilities',"""
Use moves learned naturally by level or evolution, and compatible TMs handed to you directly for beating Gym Leaders. Ordinary found, bought or held TMs cannot be taught. General move tutors are banned.

Baconmon allows the Fuchsia Move Reminder in the Move Deleter's house. Pay one TM of your choice for each successfully remembered move. The payment TM's move is irrelevant. Cancelling or having no eligible move costs nothing. HMs cannot be payment. Do not relearn Sketch after that Pokemon has already used it to copy a move.

The following Gen III moves are banned in battle: Cut, Fly, Surf, Strength, Flash, Rock Smash, Waterfall and Dive; Spore and Assist; Absorb, Mega Drain, Giga Drain, Leech Life, Dream Eater, Leech Seed, Recover, Soft-Boiled, Rest, Milk Drink, Morning Sun, Synthesis, Moonlight, Wish, Slack Off, Ingrain, Swallow, Pain Split, Heal Bell, Aromatherapy and Refresh.

Do not use any other HP-restoring, draining or status-curing move if a modified seed includes one. Banned moves are still banned at full HP. Metronome may call one, and Mimic may temporarily copy and use one for that battle. Those exceptions do not let you permanently learn a banned move.

Huge Power and Pure Power prohibit physical attacks unless the Pokemon has 399 BST or less, or 400 to 410 BST inclusive and can still evolve. Special attacks remain legal. In Classic, category follows type; in Modern, use the move's physical or special icon.

The initial lab battle allows otherwise banned moves, abilities and held items. Once it ends, remove banned held items and stop using banned moves or prohibited physical attacks. Pivot if you cannot continue legally.
""")
page('bacon_items','Items, shops and stealing',"""
Only buy Poke Balls and Repels, including their different varieties. You may sell items. Do not buy healing items, vitamins, TMs, held items or other supplies. Do not ask an NPC to shop for you, or buy legal items to trade for prohibited supplies.

Use found or NPC-given items subject to the bans below. Lucky Egg and Sacred Ash are banned. Leftovers, Soul Dew and Everstone are banned. Focus Sash is banned if present. Do not use coloured flutes to cure status.

Allowed held items are items consumed when they activate, such as berries, Berry Juice and White Herb; items held solely for a required evolution; and Smoke Ball. Other permanent held items, including damage boosters and healing items, are banned. The initial lab battle is the held-item exception.

Do not intentionally steal wild held items with Thief, Covet or similar effects. If you accidentally take an item from a wild Pokemon you do not catch, discard it. Stealing from trainers is allowed, but you must remove a prohibited held item after the battle.

Using a found item does not waive the healing rules. The TM-paid Move Reminder is an express trade exception: you may spend an otherwise unusable TM there, but not buy TMs to supply him.
""")
page('bacon_healing','Healing and dungeon entries',"""
Use HP, status and PP recovery items only during battle. Do not use them from the Bag outside battle. PP Up and PP Max are allowed outside battle. Found vitamins and evolution stones are not recovery items.

Pokemon Centers and equivalent healers are allowed outside dungeons. Baconmon also allows the Viridian Forest nurse, including when poisoned. Forests are not dungeons. The lab machine changes friendship only and does not restore HP, status or PP.

Enter a gym or dojo ready to defeat every trainer. You may not leave until all of them are beaten. No optional Center-equivalent healing inside.

Enter each other dungeon once unless the story requires another visit. Dungeons include caves, hideouts and buildings containing trainers. You may skip optional trainers in an ordinary dungeon, but skipped trainers mean no full-clear bonus. Leaving before completion does not grant permission to return for them.

Do not use dungeon healing stations, including the S.S. Anne bed, Silph bed or an NPC doing the same job as a Center. A forced story heal is allowed; returning voluntarily for another is not.

For a scored full clear, defeat all required trainer groups in one continuous visit without optional Center-equivalent healing. Floors, internal lifts and Silph warp tiles stay within that visit. Leaving, healing and returning forfeits the bonus and breaks the one-entry rule unless that return is story-required. Legal in-battle recovery items do not spoil a clean clear.
""")
page('bacon_progress','FireRed route and helper rules',"""
On the S.S. Anne, fight the rival before any other ship trainer. On your first visit to Lavender Town, fight the Pokemon Tower rival before leaving town; return later with the Silph Scope for story progression. Do not travel to the Sevii Islands with Bill before beating the Elite Four.

The lab machine may set your runner's friendship to 255 or 0. Using it is allowed in Baconmon. The former friendship NPCs now point you to that machine and do not change friendship themselves.

Field HMs need their normal HM, badge and location or story prerequisites. Your runner need not learn the move, and no HM friend is required. Use the Town Map outdoors to Fly to an unlocked destination with HM02 and the Thunder Badge.

Cut needs Cascade; Fly needs Thunder; Surf needs Soul; Strength needs Rainbow; Flash needs Boulder; Rock Smash needs Marsh; Waterfall needs Volcano. Rock Tunnel is already lit. HMs are still banned as battle moves.

The tracker may record observed moves, abilities, notes, encounters, ratings, cards and progress. These are aids, not extra catches or battle permissions. Review unrevealed seed details only after your run ends; do not consult the randomizer's spoiler log during an active attempt.

The challenge ends when you beat the Champion and enter the Hall of Fame. A score record does not excuse a rule breach. All the rules above still apply if the game or tracker lets you perform an illegal action.
""")
MENUS['bacon']['items']=[('Full rules','bacon_rules'),('Starter and pivots','bacon_selection'),('Classic / Modern','modes'),('Helpers and fees','bacon_helpers'),('Healing rules','bacon_healing'),('Points and clears','bacon_points'),('Back','root')]
MENUS['bacon_rules']={'title':'Full Baconmon rules','parent':'bacon','items':[('Goal / introduction','bacon_intro'),('Seed and setup','bacon_setup'),('Starter / species','bacon_selection'),('Catches and pivots','bacon_catches'),('Shinies and losses','bacon_clauses'),('More rules','bacon_rules2'),('Back','bacon')]}
MENUS['bacon_rules2']={'title':'Baconmon rules continued','parent':'bacon_rules','items':[('Moves / abilities','bacon_moves'),('Items and shops','bacon_items'),('Healing / dungeons','bacon_healing'),('FireRed / helpers','bacon_progress'),('Points and clears','bacon_points'),('Back','bacon_rules')]}
MENUS['bacon_points']={'title':'Baconmon points','parent':'bacon','items':[('Point values','score_rules'),('Clean-clear rules','score_clean'),('Current score','@score'),('Dungeon checklists','dungeons'),('Tracking limits','score_limits'),('Back','bacon')]}
ARTICLES['bacon_starter']['text']=ARTICLES['bacon_catches']['text']
ARTICLES['bacon_helpers']['text']=ARTICLES['bacon_helpers']['text'].replace("The lab aide and outdoor Viridian helper repeatedly maximise the lead Pokemon's friendship. The inherited helper inside Viridian's house is a separate, limited-use service.","The lab aide and both Viridian friendship helpers now direct you to the lab machine. Talking to them does not change friendship.")
ARTICLES['rom_features']['text']=ARTICLES['rom_features']['text'].replace('The lab aide and Viridian helpers can raise friendship.', 'The former friendship helpers point you to the lab machine.')
ARTICLES['credits_tracker']['text']=ARTICLES['credits_tracker']['text'].replace('The dungeon trainer lists',"GachaMon's base move and ability ratings are by iateyourpie.\n\nThe dungeon trainer lists")
ARTICLES['rom_changes']['text']="v0.9.3: Friendship changes now use Oak's lab machine exclusively. The lab aide and both Viridian helpers point you there.\n\n"+ARTICLES['rom_changes']['text']
(R/'content.py').write_text('ARTICLES = '+repr(ARTICLES)+'\nMENUS = '+repr(MENUS)+'\nSOURCES = '+repr(SOURCES)+'\n')
(R/'content.json').write_text(json.dumps(dict(articles=ARTICLES,menus=MENUS,sources=SOURCES),indent=2,ensure_ascii=False))
