# Native build and audit notes

Target: US FireRed 1.1 (BPRE revision1), incrementally applied to the exact v0.7.0 Baconmon inputs listed in rom-manifest.json. Inputs and outputs are separate files; no in-place ROM/save writes.

The developer toolchain used GCC13.2.1 / binutils, Thumb ARM7TDMI APCS-GNU, `-mlong-calls`. The audited original is built with agbcc using `GAME_REVISION=1` and the original source build instructions. The source archive includes generated C, assembler, linked payload, symbols, hook manifest and verification scripts. The native hooks depend on the pinned pret headers and matching original symbol map. Obtain pret's source and install agbcc rather than assuming modern C compilation reproduces the original retail binary.

Pipeline: generate_modern.py -> generate_support.py -> compile_native.py -> assemble native/battle_scripts.S -> build_hooks.py -> build_rom.py. Title source layers are included. Native build scripts currently use relative work-v09/work-v08/work-v07 workspace paths; a clean checkout must reconstruct those documented source inputs or adjust path configuration. The output IPS is immediately usable without rebuilding. Toolchains, commercial ROM inputs and user saves are not bundled in source.

Original libgcc division routines have old EABI tags although their register calling convention matches these APCS Thumb callers. The linker uses `--no-warn-mismatch` for that explicit combination. Function tests assert preserved r4-r11 and SP on return. Hooks relocate original entry instructions into Classic trampolines. Each overwritten prologue is compared byte-for-byte with the matching original and each v0.7 input.

Persistent var: 0x40FF, unused by vanilla story scripts. 0xBC00=Classic, 0xBC01=Modern; any non-Modern value dispatches Classic. A new lab OnFrame entry chooses a value only before the starter; an existing party is assigned Classic silently if this entry runs. The menu table is copied and extended, leaving all old entries intact.

ROM: BKM2 metadata at 0x755500, executable payload at 0x756000 (20,176 bytes), title assets from 0x7A0000, mode scripts/menu from 0x7B8000. Every new allocation checks 0xFF free space. No Pokemon, move or save structure is expanded. Modern's tiny per-battle state uses the original BattleStruct's unused padding_1E4 (28 bytes).

Android: use JDK17, Gradle8.4, Android SDK34. Tasks: `:tracker-core:jvmTest :tracker-core:compileKotlinLinuxX64 :tracker-core:linuxX64Test :app:assembleDebug`. The existing Bacon test-signing key is retained to allow an in-place app update; it is a development key, not a production signing credential. On installations built from a different certificate Android may reject an in-place update; export tracker backups first before any uninstall.
