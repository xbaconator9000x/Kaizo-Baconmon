# IronMon BACON Edition — ROM 0.5.0 / Android tracker 0.5.0

This is a ROM-only update. Percentage-based renewable hidden items are guaranteed. The splash is unchanged: IronMon BACON Edition with Grumpig. The PNG is an actual 240×160 mGBA capture from this build.

## Downloads and use

- `IronMon_BACON_Edition_v0.5.0_Run001.gba`: playable copy of the same randomized Run001 seed, with this update.
- `IronMon_BACON_Edition_v0.5.0_UPGRADE_FROM_v0.4.0.ips`: small upgrade for a copy of your BACON ROM v0.4.0, including your own already-randomized seed. This is not a clean-ROM patch.
- `IronMon_BACON_Edition_v0.5.0_ROM_Update_Source.zip`: stricter Python updater, manifests, tests/results, this README, earlier feature documentation and a BASE ROM for generating future seeds.
- Keep using Android APK v0.5.0. No emulator update is needed for this ROM change.

Make an ordinary in-game save before switching ROM copies. Keep the copied ROM's original basename and its matching copied battery save together in a separate folder to retain tracker run identity. Do not rename, overwrite or remove your original ROM/save. The Python updater refuses existing outputs and in-place writes. Existing files were not edited during this release.

## Guaranteed hidden items

The FireRed renewable-hidden-item system normally chooses a 10% rare, 30% uncommon or 60% common list. All non-empty lists now become available together, at the existing map locations. The current BACON foundation has 22 unique hidden-item flags in these lists; its removed list entries remain removed. Ordinary hidden items were already guaranteed once available and keep their normal collection/story conditions.

All listed renewable items are available at the beginning of a new game. Collecting an item still removes it until the normal renewal cycle. **On an existing save, previously missing renewable items become available after the usual 1,500-step counter reaches its threshold and you enter a listed renewal map.** This update does not instantly reset collection flags on every map entry.

The change replaces three calls from FlagSet to FlagClear inside SetAllRenewableItemFlags, used during new-game initialization and renewal. The later RNG sample only clears a subset of already-cleared flags, so availability is guaranteed for every roll. The sample and the normal renewal trigger still run. Only three ROM bytes change, at offsets 0x15D8F2, 0x15D902 and 0x15D912. The IPS carries the three four-byte call instructions for a 35-byte patch.

Map events and randomized item IDs are byte-identical to ROM v0.4.0. Hidden-item quantities, bag capacity checks and normal collected flags still apply. Wild held-item chances, Pickup, move effects, encounters and capture rates are unchanged. Nurse healing, lit Rock Tunnel, the Grumpig title and the TM-paid Fuchsia relearner are retained.

## Verification

- Exact three-byte difference; identical upgrade behavior on BASE and randomized Run001.
- Actual fresh-game mGBA startup exposes all 22 listed renewable flags.
- Native ARM/Thumb execution confirms all rarity lists clear while unrelated collected flags remain set.
- Renewal tested for 100 distinct RNG seeds; all 22 flags available for every seed.
- Before 1,500 steps, collected items stay collected. Unlisted maps do not force renewal or reset the counter.
- Actual mGBA interaction at Mt Moon B1F finds the randomized Star Piece, adds exactly one to the bag, sets its collection flag and prevents another pickup before renewal. The temporary warp exists only in a test fixture, not the production ROM.
- Splash capture visually checked from this build.

This is a targeted native/emulator test, not a full campaign playthrough or Android-device test. Previously documented limitations remain; see `Previous_Android_0.5_ROM_0.4_README.md` in the ZIP.

## Source and reproduction

The strict updater needs a BACON ROM v0.4.0 input. Example:

```sh
python3 hidden_items_upgrade.py input-v0.4.gba new-v0.5.gba --ips upgrade.ips --manifest manifest.json
```

The earlier full source release is `IronMon_BACON_Edition_v0.5.0_Source.zip` (Android 0.5 / ROM 0.4). This update ZIP supplements it; it does not replace the Android sources. Native tests use that workspace's headless mGBA wrapper, Unicorn helpers and ready.state fixture. Test paths are preserved in source for reproducibility.

Primary format reference: [pret/pokefirered renewable_hidden_items.c](https://github.com/pret/pokefirered/blob/037335f4c725d7c9aecdac87066f2002b4bd7e14/src/renewable_hidden_items.c). The locally audited FireRed 1.1 machine code and existing BACON table were authoritative for this binary change. The script is newly written; the upstream reference and a rights note are included; the audited repository provides no root license file.

Private project build. Original game assets and prior foundation components retain their existing rights and unresolved public redistribution constraints. No public publication was performed.
