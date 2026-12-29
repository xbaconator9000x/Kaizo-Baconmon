# Kaizo Baconmon ROM 0.7.0 / Android tracker 0.6.0

This update fixes the Grumpig title sprite, improves the TM relearner dialogue, and moves the tracker’s score/card actions into one Tools menu. The live Pokémon rating remains visible above the tabs, while the Pokémon details remain vertically scrollable.

## Downloads and installation

- `Kaizo_Baconmon_v0.7.0_Run001.gba`: the existing example randomized seed, with this update. Start a new run with this file; it is not your current seed.
- `Kaizo_Baconmon_v0.7.0_BASE.gba`: the unrandomized foundation for generating new seeds with the same UPR ZX workflow as before.
- `Kaizo_Baconmon_v0.7.0_CURRENT_RUN_0006.zip`: your supplied seed 0006, updated. It contains the ROM with its original filename and instructions, **no replacement save**.
- `IronMon_BACON_Edition_v0.6.0.apk`: install over the previous BACON app. Do not uninstall it first. Same app ID and signing key; existing preferences, scoring records, notes and cards remain in the app’s storage.
- `Kaizo_Baconmon_v0.7.0_UPGRADE_FROM_v0.6.0.ips`: presentation-only upgrade for the exact Baconmon 0.6.0 ROMs, including their randomized variants. Do not apply it to Faster FireRed alone or an older Bacon release.
- `Kaizo_Baconmon_v0.7.0_CURRENT_RUN_FROM_ORIGINAL.ips`: complete patch specifically for the supplied original Faster FireRed seed 0006, SHA-256 `b5d678cba647593d07f8768c1193c1145aaa226416c42ad44845d1212c1fc86e`.

### Continue your current run safely

1. Make a normal in-game save in your current emulator. Keep the original ROM and all saves as backups.
2. Extract the current-run ZIP into a **new folder**. Copy your latest `.sav` into that folder, alongside `FireRed_1.1_FasterFireRed_v1.3.2_TEST-0006.gba`, using the matching basename.
3. Open that ROM and choose **Continue**. This update changes graphics and dialogue only; it retains your randomized tables and save format.
4. Keep the ROM filename unchanged. The existing VS run identity includes the ROM filename and trainer ID; renaming the ROM can create another score record. When downloading the GBA individually, remove any automatic `(3)` or similar suffix before pairing it with your save.

There is no new `.sav` or `.ss0` in this release, because the screenshots show progress made after your last uploaded checkpoint. Supplying an older save could roll your run back. Headless mGBA accepted the old test state, but a live Android state may check the ROM CRC; normal save/Continue is the tested update route. If loading a state while talking to the tutor, close and reopen the conversation to see the new text.

## Implemented

- Original FireRed Grumpig sprite, enlarged exactly 2x with nearest-neighbour pixels. All 15 visible native sprite colours are retained, with binary transparency. No generated face, added pearl shapes or smudged cutout.
- Pokémon logo, Kaizo Baconmon subtitle and FireRed Version badge retained. The logo is slightly smaller to keep the entire sprite and face clear of the lettering. Native animated flames, blinking prompt and Grumpig cry remain; the mascot itself is static.
- MOVE REMINDER dialogue explains the one-TM fee and player-selected payment; proper `POKéMON` character encoding. NPC and teaching/payment script logic unchanged.
- One tracker Tools menu for history, score backup/import, GachaMon cards and post-run TM locations. Removes the two separate pinned action rows, increasing the details viewport. Existing tab content remains vertically scrollable.
- Reopening an existing run signature resumes its score record. Switching A→B→A no longer awards A’s milestones to a new record. Explicitly starting a new attempt still creates a separate record.
- VS flag processing skips pre-game screens without a valid map, matching the official Lua tracker’s `Program.hasDefeatedTrainer` guard.

## Limits / pending

- **Classic / Modern selection is not implemented in these files.** This build retains the existing Classic battle mechanics.
- Agreed Modern scope: move-based physical/special split and updated mechanics for existing abilities, including Sturdy’s full-HP survival. No new abilities, Pokémon, moves or learnsets. It must be chosen for a new game, saved with that run, and leave Classic behaviour unchanged. Move displays, ratings and battle AI must use the selected split; modern behaviour must be tested separately before release.
- Android UI compiles, but device layout/touch/scroll validation is still pending. The supplied screenshots are ROM captures, not fabricated Android previews.
- Existing scoring history is preserved, including any earlier duplicates. This release does not guess which records to delete or retroactively change lifetime points. The screenshots alone do not prove why Total changed from 6 to 12.
- The relearner house can still show “Unknown Location”: it uses a generic house layout shared by several maps; no global location ID was renamed.

## Validation

See bundled test results for exact outcomes. Native ROM checks cover animated boot and Oak’s lab, current save-state and battery Continue with complete party/trainer/inventory/money/story flag/variable/location fingerprint, tutor text rendering, cancellation, successful selected-TM payment, and unchanged NPC/script logic. Build checks cover the Android APK and shared Kotlin logic on JVM and Linux/Native. Randomizer data at and above 0x800000 and the level-up pointer table are byte-identical to 0.6.0; IPS round trips match the emitted ROMs.

## Source and notices

Source bundle includes the full changed Android project, ROM builder, pixel assets, build/test scripts, tests and retained upstream notices. Toolchain downloads and compiled build caches are excluded. The Android signing certificate is the existing private test certificate used in earlier BACON builds.

The underlying repositories and licences remain those audited in the previous source package: IronMon Emu/mGBA, Faster FireRed, IronMon VS, Ironmon Tracker and pret/pokefirered. This update makes no CFRU/expansion-engine import. Generated project code does not confer rights to publish copyrighted Pokémon ROM data or native artwork. Treat the supplied ROMs as private project copies; verify each upstream licence before distributing another hack’s code. Upstream source pins and notices are retained in `previous-release-source`.
