# IronMon BACON Edition — Android tracker 0.5.0 / ROM 0.4.0

This release pins a **live current-Pokémon star rating** above the tracker tabs and moves the **Move Relearner into the Move Deleter's Fuchsia house**, in the existing chair on the other side of the table. The relearner now charges **one player-selected TM after a successful relearn**. Previous BACON title, nurse, tracker, cards and scoring features are retained.

## Install and keep your current run

Install `IronMon_BACON_Edition_v0.5.0.apk` **over our BACON v0.4.0/v0.3.0 or Wade VS v0.2.0 app**. It retains the same app identity and signing key, so Android can update it while keeping existing points and preferences. Do not uninstall first. It still installs separately from the original stock IronMon Emu.

The ROM file `IronMon_BACON_Edition_v0.4.0_Run001.gba` is the **same randomised seed as the previous Run001**, with the relearner relocated and paid in TMs. It is not a new randomisation. Use a fresh test folder for this supplied ROM.

To keep playing your own already-randomised run, apply `IronMon_BACON_Edition_v0.4.0_UPGRADE_FROM_v0.3.0.ips` to a **copy of your v0.3.0 ROM**. The upgrade changes only 978 NPC/event/menu/script bytes and does not replace Pokémon, trainer, item or encounter data. Keep the copied ROM's original filename and a copy of its matching battery save in a separate folder; the tracker uses filenames as part of run identity. Use an ordinary in-game save before switching copies. Existing save files were not edited here.

The small upgrade IPS is **not a clean-ROM patch**. Do not apply the complete original combined patch over an already-randomised ROM. The source ZIP contains a stricter Python upgrade tool that checks the v0.3.0 BACON title, healed-nurse foundation, original NPC/event/menu records and free script allocation, refuses in-place output, and explains mismatches. The updated BASE ROM in the source ZIP is for generating future randomised seeds with the existing Kaizo preset.

## New in this release

- **Live stars:** a fixed bar above the tracker tabs shows your current Pokémon's name, 0–5 stars/5+ and numerical score. It stays visible while changing tabs or scrolling details, updates from the stored party's current moves and stats, and follows the active battler when it differs from party slot one. Tap it for an explanation and the active rating ruleset.
- **Official formula:** GachaMon Version 2, as used by the Lua tracker. It evaluates randomized base-stat spread, BST-related banned-ability exceptions, ability, nature and currently known moves. The official formula does **not** score the entire future learnset. Collected cards keep their original snapshot rating; the live rating can change.
- **Kaizo default:** unset or invalid rating preferences now default to Kaizo. An explicitly saved preference is preserved; use Emulator Settings to choose Kaizo if you previously chose another ruleset.
- **Relearner location:** Fuchsia City, Move Deleter's house, right-hand chair across the table. He has been removed from his original Two Island house. The original Move Deleter remains available and unchanged. This house has no dedicated outside sign; unrelated city signs were left intact.
- **Payment selection:** the relearner offers only TM01–TM50 that you actually own, showing the TM number and this seed's move. Choose **Use this TM**, **Next TM**, or **Cancel**; B also cancels. Next cycles through owned TM numbers, including TM50.
- **Payment safety:** one chosen TM is removed only after the native relearner confirms a learned move. Declining help, cancelling payment/party/relearn menus, eggs, and no forgotten moves cost nothing. HMs and mushrooms are not payment. The traded TM is a fee; its contained move is not automatically taught.

The relearner uses the normal randomized level-up learnset and current level, including the native menu's usual eligibility rules. It does not reveal future level-up moves or grant arbitrary TM/tutor moves.

Save normally before changing ROM copies. If you resume in a house after updating, leave and re-enter to refresh its NPCs. Do not rely on old emulator save states to refresh changed map objects. Keep originals and their saves.

## Features carried forward

| Feature | Implemented behavior |
|---|---|
| Grumpig title | Native GBA title tiles show IRONMON / BACON / EDITION and the FireRed Grumpig front sprite. Existing Pokémon logo, background and title flow retained. |
| GachaMon v2 ratings | 77-point 5+ threshold; current bonuses, penalties, banned-ability exceptions, all ten official rulesets, expected move power, caps and star boundaries. Checked against 600 original-Lua rating cases. |
| Cards | Immutable first-sighting snapshots of owned Pokémon, including original moves, stats, rating, ruleset and run identity. Evolution creates a separate species card. |
| Collection | Keep cards manually; two distinct trainer wins or a shiny card auto-keeps one. Favorites automatically keep their card. Collection, current-run and favorites views include search. |
| Card shininess | Real shinies are retained; card-only shiny rolls use upstream 0.004695 odds; 5-star/5+ cards are shiny. This never changes a Pokémon in the game. |
| Card backups | Separate JSON export/import; validated merges preserve live cards and repeated imports do not duplicate them. Primary and recovery files protect against unreadable records. |
| TM locations | At run end, a separate “Review this seed's TM locations” button reads item numbers and TM moves from the loaded FireRed 1.1 ROM, with locations and tile coordinates. No randomizer log is needed for this panel. |
| Location coverage | Native map item balls, TM gifts and gym rewards, Celadon Department Store, Game Corner prizes, rooftop drinks and all sixteen Pickup slots. The canonical catalog accounts for all 50 TMs; an individual randomized seed may omit a TM from every location. |

GachaMon cards and TM-location review currently target **FireRed US 1.1**, including our BACON foundation. The existing general tracker still supports its upstream games and hacks; these new panels do not claim expanded-hack coverage. Choose **Kaizo** in Emulator Settings for this project; an existing ruleset preference is preserved.

Capture snapshots begin when the updated app first sees an owned Pokémon. They cannot recover its original starter/capture moves if you install partway through a run. Cards from different runs remain distinct. The Collection tab shows kept cards; This run also shows cards you have not kept. Unkept cards remain in the backup; no automatic deletion occurs.

The collection JSON is an **Android BACON backup format**. Desktop Lua share codes, desktop collection-file import, trainer prize packs and card battles are not implemented. We adapted the practical card collection rather than porting the entire desktop minigame. The numerical rating parity checks cover vanilla Gen III data and FireRed behavior, not every ROM hack.

## Preserved features

The forest nurse heals ordinary poison, toxic poison and clean status; both Rock Tunnel floors are lit without Flash. Enemy HP and other stat markings persist. Past level-up offers, first-observed permanently known moves, public evolution probabilities, Rate Notes, log linking, enemy moves, route encounters, 33-point VS scoring, points history and points backups remain available.

The own-move history starts when this version first sees your Pokémon. It cannot reconstruct which forgotten moves you accepted before tracking began. Past offers help fill that gap but are not proof that you accepted them.

## Seed logs and grading

The existing viewer already supports Pokémon base stats, types and abilities; actual random evolutions; level-up sets and TM compatibility; trainer parties and reconstructed moves; wild route encounters; gym TM rewards; and seed/settings metadata. Those features need the **matching Universal Pokémon Randomizer log**, not the emulator's diagnostic log.

Automatic filenames include `YourRun.gba.log` and `YourRun.log`. Alternatively, tap **Review Seed / Rate Notes → Choose log** at the end of the run. Select the correct seed's file: choosing a different seed's log would show and grade different data. Our supplied Run001's original randomiser log was not preserved in the earlier project; this update does not invent a replacement log or claim to recover its original random seed/settings.

The official notes grader uses fixed base-stat ranges with a ±25 tolerance: `+` nominally 115–255, `−` 11–70, `=` 70–115. It accounts for Huge/Pure Power, Hustle and Thick Fat as in the Lua implementation. The ranges overlap after tolerance; it is a generous practice grade. It does **not** compare each stat with that species' vanilla stat distribution. Speed, accuracy and evasion are excluded from grading, matching upstream. Blank marks and missing log data are skipped.

## Remaining work

Automatic numerical enemy-stat estimates remain incomplete. Grading still uses the official fixed tolerance ranges, not a comparison against a Pokémon's vanilla stat distribution. Full desktop GachaMon prize/battle/share-code features remain outside this Android collection implementation.

The location reader uses audited FireRed 1.1 script/table sites with surrounding-byte checks. If a different hack relocates scripts or a site cannot be verified, the panel reports unavailable sites rather than guessing. The canonical catalog covers every vanilla TM source type and the standard UPR field-TM/Pickup reshuffling used by this project; it is not a general script decompiler for arbitrary hacks. Finding a TM does not grant permission to use it under Kaizo rules.

## Verification and limitations

The Android APK compiles; shared JVM and Kotlin/Native tests cover the existing core, scoring, legacy storage compatibility, new marking persistence, grading boundaries/ability adjustments, published odds, past move offers and observed-move history. All 37 tests pass on both JVM and Kotlin/Native, including 600 original-Lua rating vectors in one test. See `tests/TEST_REPORT.md` in the source ZIP for final counts and logs. APK signature and native-library checks are included there too.

The nurse was tested by interacting with the actual NPC in Viridian Forest in desktop mGBA. The old ROM refused a poisoned Pokémon at 18/20 HP; the new ROM restored it to 20/20 and cleared poison. These were deliberately prepared progression/party fixtures, not a campaign playthrough. Both Rock Tunnel floors were also checked through controlled fresh map entries.

The new Android card/location screens, file-picker flow, device storage and live trainer-win/card integration still need phone testing. Your successful v0.2.0 experience is useful confirmation of that earlier build, not a test of all new 0.4.0 features. The prior untested full HM animations/full campaign limits still apply.

Points backup contains points records only. **Use the GachaMon panel’s own Backup button for cards.** New stat markings and own-move history are in the app's existing run-data files, so they are **not included in the VS points JSON backup**. Avoid uninstalling/clearing app data if you want to retain them.

## Sources and build

- [Ironmon Tracker](https://github.com/besteon/Ironmon-Tracker), audited commit `41e671124fbc1e944480adfe62fc62dac26fd5b8`: StatMarkingScoreSheet.lua, PokemonRevoData.lua, Constants.lua, AbilityData.lua, GachaMonData.lua and log-viewer sources.
- [IronMon VS](https://github.com/WaffleSmacker/IronmonVS-IronmonExtension), commit `c1d08f65ce925500350730f9e817e51b2f141f2e`: retained foundation and encounter behavior.
- [Faster FireRed](https://github.com/DrMaple/Faster-FireRed): original nurse poison refusal documented upstream and confirmed directly in the supplied foundation.
- [IronMon Emu](https://github.com/billgreenwald/ironmon_emu), base commit `abf9453ba031a2ff58ab9a11059cb8678aec15e1`: Android project and existing tracker features.
- [pret/pokefirered](https://github.com/pret/pokefirered), commit `037335f4c725d7c9aecdac87066f2002b4bd7e14`: script formats and map definitions used to validate the ROM change.

The source ZIP includes the modified Android project, a delta patch against v0.4.0, original ROM build sources, the nurse, title and strict relearner upgrade tools, native title assets, BASE ROM, Kaizo preset, notices, fixture inputs and test results. Build with full JDK 17, Gradle 8.4, Android SDK 34 / Build Tools 34.0.0. Reused official v3.9.0 native libraries are unchanged; no NDK is needed for this packaging route. A private development signing key is retained for compatible local updates.

Public derivative-release permissions for the original Faster FireRed/app code and game assets remain unresolved, as documented in the previous build. The MIT tracker license does not relicense those components. This remains a private test build; no public publication was performed.

- [GachaMon rating implementation](https://github.com/besteon/Ironmon-Tracker/blob/41e671124fbc1e944480adfe62fc62dac26fd5b8/ironmon_tracker/data/GachaMonData.lua), MIT notice included.
- [UPR ZX Gen III handler](https://github.com/Ajarmar/universal-pokemon-randomizer-zx/blob/master/src/com/dabomstew/pkrandom/romhandlers/Gen3RomHandler.java), GPL v3. Its map/Pickup parsing was inspected as a format reference; the Android reader and catalog generator are new code. Exact audited source snippets, relevant notice and source pins are included for review.
- [pret title screen](https://github.com/pret/pokefirered/blob/master/src/title_screen.c) and native Grumpig graphic are retained as external game-derived resources, not relicensed by the tracker’s MIT notice.

The source bundle includes this guide, BUILD.md, test results, original-Lua golden generator, the concrete TM-site audit and the exact title delta. This upgrade requires our v0.3.0 foundation. Older versions need the earlier nurse/title upgrades first. Do not apply this delta directly to a clean ROM. Do not uninstall the app or clear its data to update it.

## This release's checks

Actual desktop mGBA interactions verified successful learning with TM01 and with a chosen TM12. Each removed exactly one of the selected TM; other TMs, an HM and both mushroom types were preserved. Payment cancellation, party cancellation, native relearn cancellation, an egg, no forgotten moves and an HM/mushroom-only inventory all took nothing. The original deleter still opens his normal dialog, and the old Two Island house is empty of the relearner. The new house placement, payment text, menus, title and lab entry were visually inspected.

Both BASE and Run001 have exact IPS roundtrips; all 978 changed bytes are in the checked NPC/event/menu/script sites. Randomized Pokémon, trainer, move, item and encounter tables are unchanged. The same private app identity/signing certificate and all fifteen native library hashes were verified. Source patch dry-run, source ZIP integrity and 37 tests on both JVM and Native passed. The original 600 Lua rating comparisons remain in those tests.

Phone UI/live-memory integration, full campaign and fresh randomizer regeneration remain untested. ROM checks use controlled fresh party/progression fixtures, not a campaign playthrough or your actual saves.
