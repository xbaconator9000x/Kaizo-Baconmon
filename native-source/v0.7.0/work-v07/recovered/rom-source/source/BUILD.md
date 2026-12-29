# Rebuild the base ROM

Requires Python 3 and binutils for ARM (`arm-none-eabi-as`, `ld`, `objcopy`, `nm`). Run from this directory:

```bash
python build.py --base /absolute/path/to/clean-firered-1.1.gba --faster Faster.FireRed.1.3.2.ips --vs IronMonVS_reference.ips --symbols firered_1_1_symbols.json --out /absolute/path/to/new-output-directory
```

The builder validates exact input hashes and hook bytes. It writes a new ROM, IPS and manifest. It does not write to its inputs. Keep the output directory separate from your input ROMs and saves.

Randomise the resulting ROM with the FRLG Kaizo preset. The base lab rival level is 4; the preset's 50% increase makes it level 6. The IPS targets the clean input only. It is not safe to apply it to an already randomised ROM.

Custom code is in `android_qol.s`. The verified symbol subset is data, not a rebuilt replacement game. The original vanilla Pokémon/trainer/encounter locations remain unchanged; custom code occupies checked padding at 0x2C2000, and new scripts at 0x2C3000 and 0x2C3800. The existing VS encounter-state buffer is preserved. The transient Town Map cancel marker is at 0x0203FFE0 and does not enter battery saves.

The included VS reference IPS is external input. The original FireRed ROM and randomiser binaries are not included in source.
