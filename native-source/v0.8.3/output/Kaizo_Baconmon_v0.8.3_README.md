# Kaizo Baconmon v0.8.3 — title positions

FireRed Version now sits beneath the Pokemon logo. Kaizo Baconmon now sits
in the lower-left position previously occupied by FireRed Version.

The original pixel artwork is retained. The title tilemap moves FireRed
Version up 48 pixels and Kaizo Baconmon down 48 pixels. Only 169 bytes in
the existing title tilemap differ from v0.8.2. The Pokemon logo, Grumpig,
palettes, flames and Start prompt are preserved. Battle code, randomiser
data, mode choices and save format are byte-identical to v0.8.2.

Emulator verification: actual title capture; unchanged Pokemon header and
Grumpig regions at the same frame; more than 20 distinct frames across 30
animation samples; Start progresses to the mode menu. One IPS reproduces all
three variants exactly. Each input hash is checked before and after building.

Downloads: Run001 is the ready-to-play existing seed; BASE is the randomiser
foundation; CURRENT_RUN_0006 preserves your current seed. Its ZIP includes
the original ROM basename to match your existing saves. No save is supplied
or modified, and existing runs retain their mode.

The IPS is for the exact v0.8.2 BASE, Run001 or CURRENT_RUN_0006 ROM, not
vanilla FireRed or an earlier Baconmon version.

The source ZIP retains the previous source and adds title-swap/build_title.py
and title-swap/capture_title.py. Its latest instructions are in this file.
To reproduce the ROM update, place the three exact v0.8.2 ROMs in output/
with their existing filenames and run `python3 title-swap/build_title.py`.
No commercial ROMs or saves are bundled in source. The builder needs only
Python's standard library. Emulator captures additionally require the prior
mGBA test harness and Pillow, as described in the previous source release.
