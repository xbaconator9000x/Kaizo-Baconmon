# Kaizo Baconmon v0.9.1 — WADE

The native default rival name is now WADE, all caps. Exactly three text bytes
change from v0.9.0 in each ROM. All gameplay, guide, scoring and level-8 rival
changes are retained. Existing saves keep their already-chosen rival names.

Run001 is the same ready-to-play example seed. BASE is the unrandomized
foundation for future seeds. Current_Run_0006.zip retains the existing filename
FireRed_1.1_FasterFireRed_v1.3.2_TEST-0006.gba. Save normally before updating;
extract to a new folder and copy your matching .sav beside the ROM. No save
is bundled or edited. The current run will not be renamed by this update.

The incremental IPS applies only to the three audited v0.9.0 builds. The
correction kit includes the patch, source, native naming-screen screenshots,
validation and test report. Use the full v0.9.0 source bundle for dependencies.
Rebuild with python3 uppercase-update/build.py after supplying the three
v0.9.0 ROMs and their validation JSON in output/. Original inputs are hash
checked and remain untouched. One IPS is verified to reproduce all three.

Desktop mGBA confirmed WADE in the default list and confirmation screen, and
confirmed an existing saved Wade name stays unchanged. No gameplay logic or
save-format changes; the APK/native-score separation documented in v0.9.0
still applies.
