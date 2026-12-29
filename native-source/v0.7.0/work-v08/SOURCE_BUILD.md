# Source layout and rebuilding

The ZIP retains `work-v08` and the small required `work-v07` helper/asset directories. It excludes downloaded toolchains, Gradle caches, previous ROM binaries and the user's original saves.

## Android

Build `work-v08/android-project` with a full JDK 17, Gradle 8.4, Android SDK 34 and build-tools 34.0.0. Set `ANDROID_HOME`, then run:

```
gradle --no-daemon :tracker-core:jvmTest :tracker-core:compileKotlinLinuxX64 :tracker-core:linuxX64Test :app:assembleDebug
```

In a container that cannot restore archive user IDs, set `TAR_OPTIONS=--no-same-owner` for Kotlin/Native's dependency extraction. APK output: `app/build/outputs/apk/debug/ironmon_emulator.apk`. No NDK build is performed; the previously shipped native libraries are preserved unchanged. `Android_BACON_v0.6.0_FROM_v0.5.0.patch` applies with `patch -p1` from the parent containing `android-project`.

The existing private debug signing key is included so this private build can update earlier BACON APKs. Preserve it if maintaining this installation; it is not a public production signing key. Package ID is `hh.game.mgba_android.wadevs`, versionCode 126.

## ROM

Supply the previously delivered 0.6.0 BASE and Run001 files under `work-v07/output`, plus the 0.6.0 seed 0006 ROM under `work-v07/output/current-run/FireRed_1.1_FasterFireRed_v1.3.2_TEST-0006.gba`. To regenerate the full original-seed IPS, also provide the original uploaded seed at `upload/FireRed_1.1_FasterFireRed_v1.3.2_TEST-0006.gba`. The builder strictly checks existing pointers and free-space allocations; never point it at a newer or different foundation.

With Python 3 and Pillow, run `python3 work-v08/build_rom.py` from the archive root. Outputs go to a separate `work-v08/output` folder. Existing inputs are only read. No saves are written by the release builder.

`build_rom.py` uses native title layers and the original Grumpig sprite, places graphics below 0x800000, and repoints checked title and tutor text pointers. No randomization data or battle mechanics are edited.

## Tests

`work-v08/check_rom.py` and `check_tutor.py` drove a locally built headless mGBA 0.10.5 with the bundled C ABI adapter and Unicorn. They use temporary fixture ROM/state copies; fixtures alter no release ROMs or original saves. Full reproducibility of emulator checks requires building mGBA/emu.so and supplying the previous privately supplied checkpoint. Their results, exact modified source, APK validation and shared Kotlin test reports are included in `work-v08/validation`.

Modern mode is an agreed future change and is not present in the emitted binaries. See the release README for its scope and remaining device QA.
