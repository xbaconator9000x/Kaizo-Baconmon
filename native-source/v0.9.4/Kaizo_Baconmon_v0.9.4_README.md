# Kaizo Baconmon v0.9.4

Developed by xbaconator9000x.

The Baconmon menu now opens with Introduction, Core changes and Full rules. The intro explains the "Ironmon, but tastier" idea, the Ironmon VS inspiration and the extra conveniences, followed by the changes in point form. Core changes repeats that list without the introduction. Full rules remains a complete playable ruleset.

This is a guide text/menu update. Battle rules, saves, randomized seed data and the APK are unchanged. APK v0.7.5 remains compatible.

The IPS updates a supported v0.9.3 Baconmon ROM; it is not for clean FireRed or an unrelated randomized seed. The offline HTML updater supports the same verified clean/Faster inputs and earlier released variants as before, plus v0.9.3. Its BPS patches use exact input checks.

Keep the original ROM and battery save. Save normally, close the emulator, then copy the battery save so its name matches the updated ROM, or retain the original ROM filename after backing up the old file. Continue from the normal in-game save, not an old quick-save state. No save file is converted or edited.

The source update overlays the v0.9.2 source package alongside the v0.9.3 update. Copy intro-update into the source tree, run write_intro.py, then rom/build.py. The builder reuses the v0.9.2 native executable, relocating only immutable text pointers. It reads the same audited v0.8.8 ROM inputs as previous builds. Required third-party sources and notices remain in the earlier full source archive.
