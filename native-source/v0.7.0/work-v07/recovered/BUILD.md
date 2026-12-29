# BACON APK v0.5.0 / ROM v0.4.0

Android prerequisites: JDK 17, Gradle 8.4, Android SDK Platform 34 / Build Tools 34.0.0. Set JAVA_HOME and ANDROID_HOME, then:

```sh
gradle -p android-project :app:clean :app:assembleDebug :tracker-core:jvmTest :tracker-core:compileKotlinLinuxX64 :tracker-core:linuxX64Test
```

APK output is android-project/app/build/outputs/apk/debug/ironmon_emulator.apk. The original development key and application ID hh.game.mgba_android.wadevs are retained; versionCode 125. Native v3.9.0 libraries are unchanged and no NDK is needed for this route. Keep the private signing key private. The source delta applies inside android-project from our v0.4.0 source ZIP.

## Relearner ROM upgrade

```sh
python3 relearner_upgrade.py my-v0.3.0-copy.gba separate-updated-copy.gba
```

The strict script refuses existing output or in-place operation. It checks FireRed 1.1, our BACON title/nurse foundation, original house/NPC/menu bytes and unused injection space. It copies the deleter record, relocates the relearner into a separate two-object array, removes the former Two Island object, and installs a native script plus three-choice TM menu. Optional --ips and --manifest outputs are supported. All text and opcode bytes are generated deterministically; no external assembler is needed.

The existing mushroom menu index 51 is reused by the new TM selector; its original Two Island NPC is removed. The script stores the selected fee in VAR_0x8007, enumerates owned TM01–TM50 using native checkitem, buffers the randomized TM move with special 406, and invokes native party/move-relearner specials 219/224. One native removeitem occurs only after VAR_0x8004 reports success. Eggs use native special 328. HMs never enter the offered range. Source reference commands and specials are included in upstream-reference/pret/.

The reserved data begins at 0x782200, after the earlier title assets, and ends before 0x783000. Vanilla/randomized gameplay tables remain at their existing locations. Future Kaizo seeds can use the included BASE; regeneration of this exact newest version was not tested.

## Checks

37 JVM and 37 Kotlin/Native tests, plus common Native compilation, passed. The unchanged 600 original-Lua rating vectors remain included. The two added tests verify current move/stat refresh and active-party selection. The fixed rating bar renders immutable TrackerState data, and all party slots now have live ratings.

The mGBA 0.10.5 C wrapper, ctypes/Unicorn helpers, party/state fixtures and interactive test scripts are bundled under tests/fixtures/. Their paths reflect the author's original work-v03/work-v05 workspace and need adjustment outside that layout. Build the wrapper against the same mGBA headers and generated flags.h. Do not use the test fixture states as gameplay saves. Actual menu/payment, cancellation/refusal and original-deleter behavior were tested and photographed. Source/ZIP/signature/native-hash verification is included in tests/TEST_REPORT.md.

Phone UI/picker/storage integration and full campaign checks are not available from these desktop fixture tests. Original ROMs and user saves were never edited.
