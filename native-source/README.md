# Kaizo Baconmon native source archive

This branch preserves the available game-side source and patcher updates. The main branch holds the current browser patcher. Start with the README in v0.9.4 for the last native update.

## Coverage

* v0.6.0 through v0.8.3 include the available ROM builders, native code, tests and historical build notes. The v0.8.1 and v0.8.2 source ZIPs lacked a readable central directory. Only entries with verified lengths and CRCs were recovered.
* v0.9.1, v0.9.3 and v0.9.4 are incremental updates. The v0.9.2 source base and matching v0.8.8 inputs are still required to reproduce the final build. The number 0.9.4 refers to the game update, independent of the public patcher version.
* Each folder follows its original package layout. Some scripts expect the original build workspace. Check paths before use.

This is a source archive. ROMs, saves, prebuilt executables, generated linker outputs, patch payloads, upstream code bundles and the separate Android emulator project are excluded. Obtain required dependencies separately. Original credits and licences apply. See also the main branch's Credits_and_Permissions.md.

Use sha256sum -c SHA256SUMS from this folder to check the archived files.
