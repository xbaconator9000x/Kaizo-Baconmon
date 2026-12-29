# Kaizo Baconmon — ROM v0.6.0 / Android app v0.5.0

The new title uses the original Pokémon logo, KAIZO BACONMON underneath, the original FireRed Version badge below, and a corrected Grumpig in the requested arms-out pose. Native animated flames, the blinking PRESS START prompt and title transitions remain. Grumpig's pose is static. Its title cry is now Grumpig's. This is actual GBA tile/palette content, not a screenshot overlay.

## Which download to use

- `Kaizo_Baconmon_v0.6.0_Run001.gba`: ready-to-play example, same randomized Run001 seed as the earlier BACON release.
- `Kaizo_Baconmon_Current_Run_0006.zip`: your attached seed 0006, upgraded without rerandomization, plus its compatible .ss0 and fresh .sav. These retain the original basename.
- `Kaizo_Baconmon_v0.6.0_BASE.gba`: unrandomized foundation for future seeds; included in the source ZIP. Apply your existing Kaizo randomizer preset to this BASE, not to your ongoing run.
- `IronMon_BACON_Edition_v0.5.0.apk`: the earlier APK, unchanged. The app identity, signing key and stored records remain the same.

## Android installation / current run

Install the APK as an update over the earlier BACON/Wade VS app. Do not uninstall it or clear app data.

Extract the current-run ZIP into a NEW folder, keeping the GBA and matching .ss0/.sav together. Keep your original ROM/save separately. The files are copies; none of the uploaded originals were overwritten. Keep the same ROM filename you already used in the tracker to retain filename-based run identity. If your device originally added `(1)` to the name, use that same basename consistently for the copied ROM and save files too.

Open the upgraded seed-0006 GBA in the app, then use its load-state/import flow to load the supplied .ss0. Alternatively, import/use the matching .sav and choose Continue. Both routes were tested in desktop mGBA. The exact Android picker/directory flow depends on your app setup and has not been tested on your phone.

The .ss0 retains the original live game memory. Its ROM checksum now matches the patched GBA, and its embedded battery image matches the supplied .sav. The .sav was produced by loading your snapshot and making a normal in-game save, not by returning the older battery image from the original .ss0. Your trainer remains KMON; your level-75 Kingdra and level-26 Clefairy retain their exact party data. No bonus items, stat changes or retroactive starter grants were applied to the save.

## Current-run migration

Your upload was the earlier Faster FireRed 1.3.2 foundation. Its copy now includes the BACON gameplay updates: HM+badge use without teaching, Town Map Fly, friendship NPCs, healed forest nurse, lit Rock Tunnel, TM-paid relearner in the Fuchsia Move Deleter house, VS early rotation, the guaranteed renewable hidden-item patch and the new title. Starting in Oak's lab and the early ball grants apply to new games; your current progress is preserved.

All bytes where this seed differed from the audited Faster baseline are preserved except the three opening-rival level bytes, corrected from 8 to 6. Rival species, items and other trainer data stay the same. The opening fight is already behind your current run. The original entire 0x800000–0xFFFFFF region, including relocated randomized learnsets, is unchanged. Old VS graphics were deliberately excluded from that region because they would overwrite this seed's move data. All new title allocations were checked as unused before writing.

Renewable percentage-based hidden items are guaranteed on new games and at the normal 1,500-step renewal cycle. Collection flags and ordinary story-gated hidden items are retained; the current save was not reset to respawn previously collected items.

## Verification

Ten targeted checks passed, including:

- IPS roundtrips on BASE, Run001 and seed 0006; standalone updater reproduces the delivered current-run ROM and state exactly.
- PNG save-state chunk checksums and patched ROM checksum verified; original live state memory unchanged.
- Savestate resume and battery-save Continue both preserve the exact party, trainer identity, inventory, money, all saved story flags, persistent variables and location.
- Actual new-game startup reaches Oak's lab. Animated title captured from native mGBA frames.
- Native HM gate allows Cut without teaching it and enforces the owned badge/party requirements.
- All 22 renewable hidden-item flags clear in the upgraded current ROM.
- Grumpig title cry validated by native execution.
- Earlier APK matches its original SHA256.
- Original uploaded GBA and .ss0 hashes checked unchanged at the end.

This is a targeted native/emulator test, not a full campaign playthrough. Previous Android tracker screens and live integration still require phone testing; see the previous feature guide in the source bundle.

## Source / patches

`Kaizo_Baconmon_v0.6.0_Source.zip` includes the BASE, both patches, native title assets, composition/updater scripts, manifests and test results. The update IPS for older BACON ROM v0.5.0 contains only this title/cry change. The seed-0006 IPS is specific to your supplied original GBA and also contains its gameplay migration; do not apply it to another randomized seed or a clean ROM.

The standalone Python updater requires Pillow and an audited Faster FireRed 1.3.2 randomized input, or a BACON ROM v0.4/v0.5 input. It refuses existing output paths and never writes in place. It supports optional savestate rebinding. For exact reproduction, the original inputs are external and the freshly saved battery file must be supplied.

Example:

```sh
python3 upgrade_rom.py original.gba upgraded.gba --save-state original.ss0 --state-out upgraded.ss0 --battery-save current.sav --ips upgrade.ips --manifest manifest.json
```

The artist assets were composed from the existing generated concept after your explicit instruction to use the original game lettering and existing artwork. No newly generated revision was inserted. Original Pokémon logo/FireRed badge pixels and game-derived resources retain their existing rights. This remains a private project build; no public release was performed. Prior notices and limitations apply.
