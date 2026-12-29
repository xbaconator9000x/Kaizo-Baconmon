# BACON APK 0.5.0 / ROM 0.4.0 verification

- APK assembly passed. Same update identity/certificate, versionCode 125; all 15 native library hashes match the verified prior engine.
- 37 JVM and 37 Kotlin/Native tests passed, zero skips/errors/failures. Native common compilation passed. Includes prior 600 Lua rating vectors and two new live-rating/active-slot tests.
- Rating renderer is fixed above tabs, outside scrolling details. Every decoded party slot is rated each poll, so switching into another slot does not leave its rating blank. Unset rating preferences default to Kaizo; explicit saved preferences remain.
- Native mGBA 0.10.5 interactions: relearner appears in the right-hand chair at (7,4), facing across the table; former Two Island house has no relearner. Original deleter still opens his original dialog.
- Successful native relearns with selected TM01 and TM12 each removed exactly one of that TM; other TMs, an HM and tiny/big mushrooms were untouched. Learned move was confirmed in the actual encrypted party structure.
- Payment B-cancel, party cancel, native move-relearner give-up/cancel, next-TM then cancel, no forgotten moves, egg, and no TMs with HM/mushrooms only all changed neither items nor moves. Relevant screenshots were inspected and included.
- Native payment offer displays this seed's TM move using the original BufferTMHMMoveName special. Only item IDs 289..338 can be selected; HMs are excluded. Three choices: Use this TM / Next TM / Cancel.
- Both ROM outputs match the strict upgrade exactly; IPS roundtrip exact on BASE and Run001. All 978 changed bytes lie in new script/text/object/menu allocations and audited event/menu pointer/count fields. Original deleter, nurse and cave-header bytes are unchanged; all randomizer gameplay tables remain untouched.
- Title boot and lab entry verified again. Source delta dry-run passed against the actual v0.4.0 source. Source ZIP integrity checked.

The checks use prepared progression/party fixtures, not the user's saves or a campaign playthrough. Phone layout/live-memory/storage integration, full campaign and new randomizer regeneration remain untested. The live formula scores current moves; it does not analyze the entire future learnset. The rating is displayed by the Android tracker, not drawn into the GBA frame. No existing ROM or user save was edited.
