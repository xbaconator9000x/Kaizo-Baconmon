# Kaizo Baconmon v0.8.0 — Classic / Modern

This release adds a Pokémon-style yellow-and-blue “Kaizo Baconmon” subtitle and a battle-mode choice before selecting your starter in Oak’s lab. The native moving flames, title transitions and blinking Start prompt remain; Grumpig’s pose is static.

## Which download to use

- **BASE.gba**: the unrandomised foundation for making a new seed with the existing FireRed randomiser workflow.
- **Run001.gba**: the supplied ready-to-play randomised seed. Start a new game and choose Classic or Modern in the lab.
- **CURRENT_RUN_0006.gba**: your existing seed with the update. Keep using your latest normal battery save. The ongoing run stays Classic.
- **UPGRADE_FROM_v0.7.0.ips**: applies to the corresponding v0.7.0 BASE, Run001 or current-seed ROM. It is not a patch for an untouched commercial ROM.
- **Current_Run_0006.zip**: the current-seed ROM under its original basename, plus instructions. It deliberately contains no older save to roll your progress back.

Keep a copy of your ROM and saves before replacing an emulator’s loaded ROM. Copy the updated ROM to a separate folder first. The ROM and your current `.sav` need matching basenames if your emulator associates them by filename. Do not start a new game over your current save. Prefer an ordinary in-game Save and Continue when upgrading; a state captured in the middle of a battle can contain old battle execution state.

## Choosing a mode

**Classic** uses the previous Gen III damage rules and original ability routines. **Modern** uses each move’s physical/special/status category, with the existing abilities updated as listed below. The choice is saved for that run and is not a mid-run toggle. Old saves, including seed 0006, default to Classic. A new game can choose either mode before the starter selection.

No new Pokémon, abilities, moves or learnsets are added. Move types, power and accuracy remain the seed’s values. Modern is a targeted battle-mechanics update, not a complete later-generation battle engine.

## Modern mechanics

- All 354 Gen III moves have explicit modern physical/special/status categories. Reflect, Light Screen, Hustle accuracy and Counter/Mirror Coat bookkeeping use those categories. Fire/Ice/Water physical attacks receive the appropriate Thick Fat, weather and Flash Fire modifiers.
- **Sturdy**: survive a lethal hit at full HP with 1 HP, with an ability message. Chipped HP and Substitute do not gain this protection. A subsequent hit can KO. The existing OHKO immunity remains.
- **Lightning Rod**: Electric move immunity, a Sp. Atk boost, and single-target redirection, including allies. Follow Me priority is retained.
- **Drizzle / Drought / Sand Stream**: five-turn ability weather. Field/map weather is unchanged.
- **Rough Skin**: 1/8 maximum HP contact damage.
- **Effect Spore**: 30% combined chance (11% sleep, 9% poison, 10% paralysis); Grass attackers are immune.
- **Static, Poison Point, Flame Body, Cute Charm and Shed Skin**: 30% chances.
- **Inner Focus / Own Tempo / Oblivious**: immunity to Intimidate. Oblivious also blocks Taunt and clears it when its ability is checked.
- **Keen Eye / Illuminate**: accuracy-drop protection and ignore positive enemy evasion stages.
- **Flash Fire** can activate while frozen. **Synchronize** retains toxic poison when reflecting it.
- **Plus / Minus** work with either ability on a living doubles partner.
- **Color Change** waits until the final hit of a multi-hit move. **Trace** excludes Trace and Forecast.
- **Shadow Tag** does not trap another Shadow Tag user. Ghosts bypass the ability-based trapping checks.
- **Stench** adds a non-stacking 10% flinch chance to eligible damaging attacks. **Pickup** can retrieve eligible berries/White Herb/Mental Herb consumed that turn; the original out-of-battle Pickup remains.

Unchanged Gen III abilities retain their original behaviour unless explicitly listed. Later-generation overworld ability bonuses, general type-system changes, new critical-hit rules, later move-power balancing and other engine-wide changes are not included. Do not assume complete Gen IX parity for every interaction.

## Earlier features retained

This is an incremental upgrade from v0.7.0. It preserves the previous Faster FireRed 1.3.2 foundation, direct lab start, starter rival battle at level 6, early ball gifts, friendship helpers, VS early encounters, field HMs from ownership and badge, Town Map Fly, bright Rock Tunnel, forest healing helper, guaranteed renewable hidden items, and the TM-paid Move Reminder beside the Fuchsia Move Deleter. These earlier patches were not rewritten in this release.

## Android companion v0.7.0

The companion reads the ROM’s mode metadata, shows Classic/Modern, uses the Modern move categories for move displays and the existing star-rating calculation, and displays updated descriptions for the modified abilities. Modern run identities are distinguished in the VS history; the existing lifetime ledger and personal record remain shared.

The established Gacha V2 rating formula and ability coefficients are retained. It does not invent new coefficients to value every Modern ability buff, so the rating is a heuristic rather than a newly balanced Modern ranking. Existing scoring, tracking, backups and history are retained. A physical Android device installation/layout check has not been performed in this environment.

## Verification and compatibility

See TEST_REPORT.md and the supplied JSON reports for the checks actually run. The important distinction is between function-level automated checks, full emulator checks, and ability interactions that have been implemented but have not received individual end-to-end battle tests. No full campaign completion is claimed.

The three ROMs remain 16 MiB. The original Pokémon/move record sizes are unchanged, the level-up pointer table is preserved, and all bytes at/above 0x800000 in each seed are identical to its v0.7.0 input. The IPS reproduces all three outputs exactly. This protects the existing randomiser allocation layout; a newly randomised seed still deserves its own smoke test. No compatibility with arbitrary other battle-engine patches is claimed.

Your original ROM and uploaded checkpoint are preserved. The current-run checkpoint was used only in temporary emulator copies to compare party, inventory, money, trainer identity, flags, variables and map position.

## Source and credits

Native changes are generated from the matching US FireRed 1.1 `pret/pokefirered` source (commit 037335f4c725d7c9aecdac87066f2002b4bd7e14). A matching source build reproduced the original SHA-1 `dd5945db9b930750cb39d00c84da8571feebf417` before hook addresses were used.

References: https://github.com/pret/pokefirered ; https://github.com/rh-hideout/pokeemerald-expansion ; https://github.com/smogon/pokemon-showdown/blob/master/data/moves.ts . Showdown’s move category data is used for existing move IDs only. No complete expansion engine or other hack’s ROM is transplanted.

“Pokemon Solid” font: https://www.dafont.com/pokemon.font . This fan font is not a Nintendo font licence; obtain its current permission terms before redistribution. The source package records its origin and does not include the font file.

This is a private fan modification containing game-derived data. Pokémon assets and commercial game content remain their owners’ property. The patch/source is not a grant of rights to distribute a commercial ROM or its assets. Preserve all upstream notices for the emulator and tracker. The source archive contains those existing project notices; review them and the font/asset provenance before public redistribution.

Upstream Android port: https://github.com/billgreenwald/ironmon_emu (previous base commit abf9453ba031a2ff58ab9a11059cb8678aec15e1). Public derivative-release permission for that app and Faster FireRed remains unresolved. The Ironmon Tracker MIT licence does not relicense those components. Existing mGBA MPL2, SDL zlib and Oboe Apache2 notices are included with the recovered licence/notice files. This release has not been publicly published.
