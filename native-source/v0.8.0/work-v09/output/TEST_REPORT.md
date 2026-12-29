# v0.8.0 verification

## Passed: ROM

- A FireRed1.1 build from the pinned pret source matched retail SHA-1 `dd5945db9b930750cb39d00c84da8571feebf417`.
- All eight replaced function bodies are byte-identical between the matching retail build and the Faster/VS foundation, so no pre-existing changes inside those functions are discarded.
- All 17 hooked entry prologues match the original and the three v0.7.0 inputs. Payload allocations are checked free space.
- All 354 Classic base-damage calculations match the previous ROM exactly under the same fixture. ARM callee-saved registers and stack pointer are checked.
- Modern damage tests cover Bite, Shadow Ball, Hyper Beam, Fire Punch and Waterfall. Reflect and Light Screen follow the new categories; physical Fire/Water attacks follow weather, and Thick Fat affects physical Fire/Ice.
- Counter/Mirror Coat damage records distinguish physical, special and status moves.
- Sturdy tests: full HP, chipped HP, Substitute, 1-HP species and a subsequent multi-hit strike. A complete mGBA battle also demonstrates lethal damage leaving 1/155 HP with the Sturdy message. Test-only RAM sets Sturdy and increases enemy Attack/Speed; release ROM data is not changed by this fixture.
- Lightning Rod absorbs Thunderbolt and Thunder Wave, raises Sp. Atk, and respects the stage cap.
- Drizzle, Sand Stream and Drought activate temporary weather with a five-turn timer.
- Plus and Minus boost with either living Plus/Minus doubles ally; fainted allies are excluded.
- New-game Classic and Modern choices return to the lab, B cannot skip the choice, and About renders. Modern survives the ordinary in-game Save, a cold boot, and Continue back into the lab.
- The supplied current-run checkpoint loads in old and new ROMs with identical party, trainer identity, bag, money, flags, variables and map position. It remains Classic. The uploaded checkpoint is unchanged.
- The title renders in mGBA; 30 sampled animation frames contain more than20 distinct images.
- The same IPS reproduces each of the three v0.8.0 ROMs exactly from its corresponding v0.7.0 input.
- Each seed's bytes from0x800000 to the ROM end, plus the level-up learnset pointer table, are unchanged.

The JSON reports include fixture details and hashes. These checks are not a full campaign playthrough. Individual end-to-end battles have not been run for every updated ability, including all doubles/redirection, status-probability, Pickup and trapping combinations. No physical GBA or Android device gameplay test is claimed. Existing QoL patches were retained byte-for-byte outside the documented hook/title/lab-menu changes, rather than replaying every earlier feature test.

## Android

Compilation/test/signature results are added after the companion build completes. Source changes add explicit mode detection, Modern categories and ability descriptions; no native emulator library is intentionally changed.
