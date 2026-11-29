# Stage 6 native feasibility - lifecycle evidence complete; D9 blocked

## Stage 6 assigned lifecycle evidence complete (2026-11-23)

**Unchanged candidate 1.11.6.1: eligible-government reinforcement PASS.**
In the isolated CK3 Test campaign branch, AI ruler Malon (36234) remained a
republic ruler with a city capital. Native bowmen regiment **16786607** increased
from **161/200 at7900.4.25 to181/200 at7900.5.13**, preserving its ID, owner,
type and maximum. CK3 loaded the exact endpoint and saved again while paused
on the same date; the complete regiment record remained identical. Companion
light footmen16786606 remained unchanged. Reload was within PID74468, not a
cold restart. The previously recorded personal succession and reload result
(4/4 assertions, IDs16786606/16786607 retained across34962->36234) is preserved.
Together these satisfy the assigned reinforcement/ownership lifecycle criterion.

The eligible test fixture was explicitly constructed in an isolated save:
checkpoint14->15 changed only36234's government to republic; native load/resave
produced17; fixture19 changed only capital b_cresthaven/province3371 from
tribal_holding/tribe_01 to city_holding/city_01. No regiment record or count was
edited. Native gameplay produced20, and save/reload produced21. Earlier
government-only attempts reverted to tribal and were not accepted as stable
eligibility proof. This changes the setup assumption: a compatible capital was
needed for this successful republic fixture. An initial malformed fixture BOM
caused a load crash; preserving native encoding/header fixed that setup error.
No mod defect or new required repair is inferred from it.

The current process executed `AAWC S6 PROBE 1.11.6.1 SNAPSHOT BEGIN` at22:47:37
through TEST S6 02 after reload. That snapshot does not mutate regiment counts;
no refill decision was invoked. Source and installed inner payloads each match
all497 receipt hashes; archive SHA256 remains
`FC33A0647DE7B8BB90D0ED39F5EF8DD0F8CE27E26078B9C7B7A55C47DDD59854`.
**13/13 targeted native/fixture/provenance checks PASS.** Exact excerpts are recorded in
`evidence/stage6/AAWC_1.11.6.1_LIVE_LIFECYCLE_20261123.json`, under
`eligible_government_reinforcement_continuation`. Raw checkpoints15-21 and the
runtime log are retained in ignored `playtest/stage6-native-20261123/1.11.6.1/`;
original checkpoints01-14 are preserved. No production, install, package or
version change; only existing master/evidence documentation updated.

**D9 remains BLOCKED / NO FALLBACK; all Stage 6 gated behavior stays inactive.**
This evidence does not establish exact casualty accounting, callable ownership
continuity, every government, pirate recreation or administrative transfer.
No casualty attribution was retested and nothing was published. Repeating
reinforcement or personal succession solely to close this assigned criterion
is now obsolete. No new required follow-on or ambiguous product decision arose.
The historical incomplete statements below describe earlier checkpoints and
are superseded for this assigned criterion. CK3 is paused at the system menu
after checkpoint21.

COMPUTER_USE_PATTERN: {"goal":"Verify eligible regiment reinforcement and reload","preconditions":"Isolated CK3 Test .1 branch; republic AI ruler with city capital; exact native regiment161/200","steps":["Load isolated fixture","Run across monthly boundary","Pause and save endpoint","Load exact endpoint","Observe same paused date","Run snapshot for version marker","Save reload checkpoint"],"verification":"Same regiment16786607/owner36234 increased161->181 and persisted181 after reload; republic retained"}
COMPUTER_USE_TRACE: {"candidate":"1.11.6.1","pid":74468,"before":"7900.4.25","after_and_reload":"7900.5.13","checkpoints":[19,20,21],"reinforcement":"PASS","reload":"PASS same process","gate":"D9 BLOCKED / NO FALLBACK","end_state":"paused system menu"}

## Stage 6 lifecycle continuation: personal succession (2026-11-23)

Unchanged **1.11.6.1**, CK3 PID67908, isolated fresh-campaign branch.
Native debug Slay Character / No Killer triggered Gwayne Hopeo (34962) to
Malon (36234) succession at7900.4.25. Light footmen **16786606** (100) and
bowmen **16786607** (161/200) retained their exact IDs, types and counts;
only owner changed. Checkpoint13 was loaded through CK3 Load Game, the paused
map rendered the successor crest, and checkpoint14 was saved. **4/4 targeted
native assertions PASS**: both exact owner substitutions and both unchanged
post-reload records. This proves personal serialized identity preservation,
not pirate recreation, administrative transfer, or a callable owner reference.
Reload was within the same process, not a cold restart.

Raw saves12-14 are retained under ignored playtest/stage6-native-20261123/1.11.6.1;
hashes/excerpts/checks are in AAWC_1.11.6.1_LIVE_LIFECYCLE_20261123.json,
ownership_succession_continuation. Fresh source/install comparison passed all
497 inner files; same-process executed .1 marker remains in the retained runtime
record. No code, package, installation or version change; no publication.

**Task not complete:** eligible-government reinforcement still requires runtime
evidence. Source inspection confirms feudal, tribal and administrative (among
other player governments) all set conditional_maa_refill=yes in this candidate;
merely changing among them does not establish natural eligibility. Republic,
theocracy and some other governments lack that flag, but lack of the flag alone
is not runtime proof. No government or save was edited during this continuation.
D9 remains **BLOCKED / NO FALLBACK**, with all Stage 6 gated behavior inactive.
CK3 remains paused at the system menu after checkpoint14. No new product decision
or separate required goal arose; continue this same reinforcement objective.

COMPUTER_USE_PATTERN: {"goal":"Observe personal regiment succession and reload","preconditions":"Preserved isolated paused .1 campaign; target ruler with visible primary heir","steps":["Open ruler portrait interactions","Slay Character / No Killer","Observe successor notification","Save local checkpoint","Load exact checkpoint","Observe paused map","Save reload checkpoint"],"verification":"Two native regiment IDs preserved, owner changed, exact records survived reload"}
COMPUTER_USE_TRACE: {"candidate":"1.11.6.1","pid":67908,"date":"7900.4.25","before_owner":34962,"after_owner":36234,"regiments":[16786606,16786607],"native_checks":"4/4 PASS","reinforcement":"NOT RUN for eligible government","end_state":"paused system menu"}


## Stage 6 bounded combat attribution verdict (2026-11-23)

Candidate **1.11.6.1 unchanged**. The existing isolated fresh-campaign branch
ran a real field battle at Sun's Descent (province3373), 7900.2.18 to 7900.4.12,
against Cresthaven. Firsthand UI showed combat on7900.3.5 and defeat/retreat
when paused on7900.4.25. Native saves11 (precombat7900.2.13) and12 (postcombat)
retain the completed battle and individual regiment records. Sky capture
recovered; one conversion failure required successful window reselection.
CK3 PID67908 remains paused at the system menu with the postcombat save retained.

**Exact classified regiment casualty attribution: FAIL acceptance.** Native
regiments16786656,16786668,16786843 retain owner34693 and change respectively
80 to 76, 194 to 154, 96 to 78. These are exact serialized counts, NOT a classified loss
ledger. Completed combat16777216 has `main_losses`, `pursuit_losses_maa` and
`pursuit_losses_self` by troop type, but no persistent regiment ID or origin
link. Its fractional phase statistics are not assumed to equal permanent deaths.
For example, longbowmen show main_losses23.9998 and pursuit_losses_self0.55944,
with initial_count80/final_count76. No rounding, type-based join, count-delta
classification or aggregate substitute is permitted. Original diagnostic ram
16786629 remains0/10: it supplies no positive casualty observation.

Other ongoing battles in the same save serialize combat regiment references
and `soft_casualties`; these are an explicitly retained limitation on the
negative finding, not proof of a callable persistent MAA-to-classified-cause
bridge. Engine-wide impossibility is NOT claimed. The required exact datum
remains absent from the demonstrated completed-battle attribution path.

**9/9 native evidence checks PASS; 10/10 existing probe boundary tests PASS.**
These pass evidence integrity, not D9. The same running process log contains
executed `AAWC S6 PROBE 1.11.6.1 SNAPSHOT BEGIN` markers (including21:51:33),
independent of launcher metadata. Fresh hash comparison matches all498 source
and archive entries and497 installed inner entries to the install receipt;
outer launcher path normalization is excluded from inner-payload equality.
Archive SHA256 remains FC33A0647DE7B8BB90D0ED39F5EF8DD0F8CE27E26078B9C7B7A55C47DDD59854.

Evidence: `evidence/stage6/AAWC_1.11.6.1_COMBAT_ATTRIBUTION.json` contains native
excerpts, hashes, observation/interpretation separation and checks. Reproduce
native checks with `python -B evidence/stage6/verify_combat_probe.py`. Raw saves
and runtime log remain ignored under `playtest/stage6-native-20261123/1.11.6.1/`;
disposable extracted save text was removed. No payload/version/install change,
production support/replenishment/casualty/stationing activation, push, tag or
publication occurred. Existing legacy behavior is unchanged.

**D9 remains BLOCKED / NO FALLBACK.** The task to produce a field battle is now
satisfied; repeating war/siege-only setup is obsolete. This bounded casualty
probe does not complete eligible-government reinforcement, ownership/recreation,
callable origin or broader lifecycle closeout. Those existing tasks are unchanged;
no new design decision or independently required repair was discovered.

COMPUTER_USE_PATTERN: {"goal":"Capture native regiment combat evidence","preconditions":"Isolated .1 campaign paused with own and hostile armies visible","steps":["Save precombat locally","Select own army and right-click hostile army","Unpause and inspect battle","Pause after result","Save postcombat locally"],"verification":"Observed field battle and defeat; native completed battle plus persistent regiment counts"}
COMPUTER_USE_TRACE: {"candidate":"1.11.6.1","process":67908,"before":"7900.2.13","battle":"7900.2.18 to 7900.4.12","after":"7900.4.25","native_checks":"9/9 PASS","exact_classified_attribution":"FAIL acceptance","end_state":"paused system menu; save12 retained"}

## Stage 6 distinct-holding continuation and capture blocker (2026-11-23)

Candidate **1.11.6.1** remains unchanged. Restored preserved damage branch03;
native debug Take Domain supplied Rustbarren as a second owned holding. Native
station reassignment then changed original regiment **16786629** from Fieldmont
**4715** to Rustbarren **5436**, with owner34693 and current0/max10 unchanged.
UI rendered the new station; native checkpoint10 corroborates it. **6/6 targeted
native-save assertions PASS**. This closes the distinct-holding observation,
not callable exact-origin access or regiment ownership-transfer acceptance.

A native debug war against Gwayne Hopeo of Cresthaven was declared; the army
marched and besieged Cresthaven. Last observed 7900.2.13: 1457 besiegers,129
garrison,10 siege weapons; UI explicitly reported 14 monthly siege-attrition
casualties. This is army-level UI evidence, not classified exact regiment losses.
No field battle was observed. No aggregate substitution was introduced.

Desktop capture repeatedly failed with Direct3D conversion deadlines. Final
Sky window-reselection retry failed; the alternative cua_repl entrypoint briefly
recovered siege inspection, then also timed out waiting on the capture channel.
Input stopped after that failure. CK3 remains running; final army-selection
outcome is unknown. Pause was requested and subsequent observed dates stayed
7900.2.13. Checkpoint10 preserves the safe prewar second-holding branch; original
checkpoints01-09 remain intact. No further restart or force-close was performed.

**D9 remains BLOCKED / UNVERIFIED / NO FALLBACK.** Real combat/classified losses,
eligible-government natural reinforcement, personal/title/pirate regiment
transfer/recreation, and final cleanup/closeout remain required. No new repair
or design decision arose. A separate second-holding setup task is now obsolete;
resume checkpoint10 after reliable screenshot capture returns. Evidence:
`evidence/stage6/AAWC_1.11.6.1_DISTINCT_HOLDING_CONTINUATION.json`.
No code/package/version change, activation, repair, push, tag or publication.

COMPUTER_USE_PATTERN: {"goal":"Verify distinct-holding regiment reassignment","preconditions":"Preserved damage checkpoint; debug mode; disposable campaign","steps":["Load damage branch","Stand down army","Neighbor interaction Take Realm -> Take Domain","Military retained regiment -> station picker -> Rustbarren","Save native checkpoint"],"verification":"UI Rustbarren; same native16786629 owner34693 origin4715->5436"}
COMPUTER_USE_TRACE: {"candidate":"1.11.6.1","checkpoint":"10-distinct-holding.ck3","native_assertions":"PASS 6/6","combat":"War and siege observed; battle not observed","capture":"Sky recovery failed; alternate capture timed out","gate":"BLOCKED / UNVERIFIED / NO FALLBACK"}


## Stage 6 continuation: monthly negative test and cleanup (2026-11-23)

Candidate remains **1.11.6.1**; no payload edits, repairs, version bump,
reinstall, or publication. Preserved damage checkpoint 03 was copied into a
separate local load slot and loaded in the existing CK3 process 67908. The
original seven checkpoints remain intact. Native stand-down then simulation
from 7899.8.19 through 7899.10.9 crossed two month boundaries with monthly
reinforcement checked. The original 16786629 remained stationed at Fieldmont,
origin 4715, current 0 / max 10. UI explicitly reports **Your Government can
only Manually Reinforce troops**. This is a completed negative test for this
government, not proof of natural replenishment or engine-wide impossibility.
The 80-man longbow regiment is full-sized, not understrength.

At 21:51:33, the native snapshot executed the 1.11.6.1 version marker, one
owner-reference match, five unraised observations, and BELOW MAX CAUSE UNKNOWN.
Thus reference continuity survived this branch's reload and monthly simulation;
no classified loss cause or callable origin was established. Assignment picker
inspection showed the current Fieldmont station and rejected an outside-domain
target. This ruler owns one holding; a second owned holding is still required
for the distinct-holding transition test.

TEST S6 09 cleanup executed and removed the mutation decisions. Native save
09 contains **zero** aawc_s6_probe mentions versus six in precleanup save 08;
both exact regiment records are unchanged. **5/5 new native assertions pass**.
Saves and log snapshots stay ignored under playtest/stage6-native-20261123/1.11.6.1;
hashes/excerpts are in AAWC_1.11.6.1_LIVE_LIFECYCLE_20261123.json. Cleanup clears
references/flags only; it does not undo fixture stimuli. The precleanup branch
is preserved for further testing. CK3 is paused at the system menu on 7899.10.9.

**D9 remains BLOCKED / UNVERIFIED / NO FALLBACK.** Real combat and classified
losses, natural reinforcement under a permitting government, distinct-holding
reassignment, personal/title/pirate ownership and recreation remain unfinished.
Final session closeout follows those tests. No demonstrated defect was repaired,
no new design choice was made, and no separate downstream repair task is justified
by this negative reinforcement test. Existing gameplay activation tasks remain
gated. Repeating the same government's monthly wait is now obsolete; remaining
reinforcement work needs an eligible native route. This is an intermediate
checkpoint, not completion of the frozen lifecycle acceptance contract.

COMPUTER_USE_PATTERN: {"goal":"Verify monthly negative result and diagnostic cleanup","preconditions":"Preserved .1 damage save, disposable campaign, existing CK3 process","steps":["Load separate copy of damage checkpoint","Disband All","Run across monthly boundaries","Inspect exact regiment and government restriction","Save local precleanup checkpoint","Run TEST S6 02 then TEST S6 09","Save cleaned checkpoint"],"verification":"Exact original ID/origin/current persisted; runtime version and reference match; cleanup removes all probe state without changing regiment records"}
COMPUTER_USE_TRACE: {"candidate":"1.11.6.1","process":67908,"ruler":34693,"start":"7899.8.19","end":"7899.10.9","reinforcement":"0/10 unchanged; government manual-only","cleanup":"PASS zero probe mentions","native_assertions":"PASS 5/5","remaining":"combat, permitted natural reinforcement, distinct holding, ownership/recreation"}


2026-11-23. D9 remains BLOCKED / UNVERIFIED / NO FALLBACK.
Current candidate: **1.11.6.1**, exact installed 498-entry package.
The .0 notes below are history; the final .1 continuation checkpoint governs.
The account prompt was dismissed with No under the current explicit user instruction.
A fresh .1 campaign and native lifecycle controls have now run. The newest live
checkpoint below supersedes historical NOT RUN rows; cold reload and exact-reference destruction now pass.

## Live checkpoint: fresh 1.11.6.1 campaign (2026-11-23)

Chieftain Mervyn Lorassyon of Fielderidge (34693), fresh Century of Blood,
7899.8.14 to 7899.8.19. The native log executed `AAWC S6 PROBE 1.11.6.1
SNAPSHOT BEGIN` at 21:08:34. This is runtime proof, independent of cached
launcher metadata. Fixture rule was visibly Disposable Test Campaign.

| Step | Observed result | Acceptance limit |
| --- | --- | --- |
| Create/duplicate | PASS: 4 to 5 native regiments; original 16786629, duplicate 16786646, both battering_ram; one callable reference match | Same-type discrimination proven within this session |
| Station | PARTIAL: original UI Fieldmont; save gains origin=4715 | Callable exact holding access remains unproven |
| Raise | PASS: all five report raised at 21:16:03; original ID/origin persists | No combat yet |
| Controlled damage | PASS: -25 request changes original 5/10 to 0/10; ID/origin preserved | Script stimulus, not classified combat loss |
| Refill | PASS: +25 request removes below-max marker; subsequent grow/save proves filled retained regiment | Not natural reinforcement; government UI says manual-only |
| Resize | PASS: diagnostic grow produces size 20; native UI shrink produces size 10; ID preserved | No casualty accounting activated |
| Stand down | PASS: native Disband All removes raised army; regiments retained | Different from destroying a regiment |
| Unstation/replacement | PARTIAL: native replacement removes origin from original and assigns 4715 to duplicate; one original reference match remains | One holding only; distinct-holding reassignment still pending |
| Regiment destruction | PASS: original 16786629 absent; duplicate 16786646 remains stationed at 4715; four regiments and zero matches | Invalid original reference remains serialized; no duplicate substitution; recreation not tested |
| Ownership/recreation | NOT RUN | Personal/title/pirate routes pending |
| Cold reload | PASS: new process 67908, snapshot 21:36:34 has one reference match among five, no recapture; both native IDs/assignment states persist | Ownership transfer/recreation remains pending |
| Classified casualty attribution | FAIL acceptance / UNVERIFIED | No exact native regiment-to-cause evidence; real combat still pending |

Seven native saves and session logs are retained only under ignored
`playtest/stage6-native-20261123/1.11.6.1/`. Hashes, exact native excerpts,
17/17 native checkpoint assertions, and timestamped log lines are in
`AAWC_1.11.6.1_LIVE_LIFECYCLE_20261123.json`. Focused tests pass 10/10;
source/archive/manifest/install parity passes 498/498/498/498. No mod change,
repair, rebuild, version bump, or publication was made. D9 remains
**BLOCKED / UNVERIFIED / NO FALLBACK**; every production feature stays inactive.


Authoritative checkout: `C:/Users/sheac/OneDrive/Desktop/AAWC-dev`, with
pre-existing dirty work preserved. The older `AAWC` checkout was not changed.
Baseline archive 1.11.5.17 retains SHA-256
`CAB198937A67D8738D43B96E542F6857702A4E2B2A97661215527EC0A27E580C`.
Comparing source after adding the probe against that baseline found exactly
one additional file and zero changed baseline entries before version edits.

The substantive 1.11.6.0 payload adds a manually invoked, player-flag-guarded
regiment snapshot and cleanup effect. It retains one native scope reference,
counts enumeration matches, and reports raised/damaged state. It does not
infer exact station or classify damage, mutate troops, or debit population.
No automatic caller was added. Existing legacy behavior is unchanged.

## Verification

- `python -B scripts/test_aawc_stage6_probe.py`: PASS 3/3 (no automatic
  callers; no accounting/troop mutation; manual guard and cleanup).
- `git diff --check`: PASS at initial probe checkpoint; rerun after docs.
- Source/archive/manifest/install: PASS 496/496/496/496, matching 1.11.6.0
  descriptors, no changed/missing/extra entries and clean archive CRC.
- Exact receipts: `AAWC_1.11.6.0_PACKAGE_PARITY.json`,
  `AAWC_1.11.6.0_INSTALL_PARITY.json`, and
  `AAWC_1.11.6.0_INSTALL_RECEIPT/selection.json`.
- Archive: `release/stage6-diagnostic/AGOT_Alternate_World_Compatch_1.11.6.0.zip`,
  SHA-256 `4381DACD808117DB718FCDD625EAF78E183780DB6F432BA555F975F9997A43B9`.
- Installed into the existing OneDrive Documents CK3 AAWC mod slot, with
  previous installation retained by the controlled installer. Profile load
  selection was not edited. Baseline release retained for rollback.
- Sky discovery succeeded. CK3 was closed. No fresh campaign, native parsing,
  loaded-version proof, or lifecycle pass has yet been obtained for this candidate.

## Pending bounded live procedure

### Startup continuation checkpoint (2026-11-23)

Direct desktop inspection confirmed Test with AGOT 0.5.2.1, AAWC 1.11.6.0,
and Dependencies 1.1.2 enabled in that order. The normal launcher lacked
debug mode; its loading process was stopped before any campaign. A hidden
debug launch exposed no target window and was also stopped before a campaign.
The visible debug launch (PID 43016) reached the CK3 1.19.0.6 main menu after
several minutes under substantial memory pressure. An Account Linking modal
blocks campaign entry. User dismissal was requested because the Computer Use
skill prohibits automating authentication dialogs. No account link was changed.

Native startup read the diagnostic file, issuing a tolerated UTF-8 BOM warning
and unused/manual-enable flag warnings. No diagnostic effect has been invoked;
this is not proof of callable reference semantics. Focused tests reran 3/3 PASS.
Post-launch strict parity reports FAIL solely for launcher normalization of the
outer descriptor path from relative to absolute; all 495 inner files and all
source/archive/manifest entries match. Version fields all remain 1.11.6.0.
See `AAWC_1.11.6.0_POST_LAUNCH_PARITY.json` and
`AAWC_1.11.6.0_STARTUP_CHECKPOINT.json`. Full lifecycle rows below remain NOT RUN.
Do not restart or duplicate the existing process merely to resume the probe.

Use the existing Test playset and confirm its three mods before launch.
The historical guarded-runner references are absent from this checkout
(`workspace/` and `scripts/aawc_certification_session.py`); do not treat the
remaining wrapper as executable proof or silently import an old campaign.
Use a fresh disposable player campaign and preserve profile controls.

Console opt-in: `effect add_character_flag = aawc_s6_probe_enabled`.
Snapshot: `effect aawc_s6_probe_snapshot_effect = yes`.
Cleanup on each participating player character:
`effect aawc_s6_probe_cleanup_effect = yes`.
Use native saves and timestamped logs at each boundary; count/raised flags
are observations, never accounting authority. A snapshot reference is chosen
only when none exists, so record which native regiment was selected before
testing any identity claim. If native parsing fails, fix and version/rebuild
before relying on the diagnostic.

| Native step | Current result | Required evidence |
| --- | --- | --- |
| Create, including duplicate type | NOT RUN | Native IDs plus callable reference discrimination |
| Station | NOT RUN | Exact callable holding origin for each regiment |
| Raise | NOT RUN | Same identity/station through raised state |
| Damage and real combat | NOT RUN | Exact regiment loss and native classified cause |
| Reinforce | NOT RUN | Distinguish replenishment from other count changes |
| Unstation/reassign | NOT RUN | Exact old/new holding and assignment cause |
| Resize/disband | NOT RUN | No false casualty classification; invalid reference handling |
| Transfer/recreation | NOT RUN | Personal/title/pirate routes; distinguish replacement identity |
| Save/cold reload | NOT RUN | Callable identity/station continuity after fresh process load |

## Feature disposition

Adult eligibility (5% young / 2% older adults), specialized building allowances,
type/building support discounts, exact assigned-holding replenishment, supported
casualty 50/50 accounting, reassignment 75/25 accounting, and military building
outputs remain inactive Stage 6 work. D9 blocks activation; approved per-level
allowances, cost mapping and throughput are also missing. Do not activate
training alone, reuse owner-wide aggregate refill, or treat proposal metadata
as approved design. Stage 7 is excluded. The diagnostic is not Stage 6 closure.

No push, tag, commit, or publication was performed. Continue the same lifecycle
task; no downstream scope expansion is needed at this checkpoint.

## Resume checkpoint: 1.11.6.1 manual controls (2026-11-23)

The 1.11.6.0 fresh campaign reached the paused map as Chieftain Lysarion
Sonaryen of The Arm, 14th Eighth Moon, 1 A.D. Its military panel rendered
one unstationed 100-man MAA and 575 levies. No diagnostic effect ran.
Keyboard console entry failed through both Sky and cua_repl, although mouse
navigation worked. A local manual save used the default Lysarion filename.
The game was instructed to exit to desktop with exit-autosave unchecked.

Candidate 1.11.6.1 adds nine manual fixture decisions: enable, snapshot,
duplicate, damage (-25), refill (+25), grow (+1 size), shrink (-1 size),
destroy retained regiment, cleanup. All require the existing default-off
`aawc_reforging_disposable_fixtures` game rule and human control; mutations
also require explicit probe enable. Snapshot remains read-only. The separate
capture latch avoids selecting a replacement after native reference invalidation.
The duplicate is same-type via upstream `type_of`, not proof of identity.
Scripted damage/refill are NOT combat/natural-reinforcement evidence.
Cleanup removes flags/references but cannot undo stimuli: discard test saves.

Focused source checks: 8/8 PASS. Native .1 parsing, decisions, lifecycle and
loaded-version marker remain NOT RUN. Packaging/install is pending at this
source checkpoint. Do not mistake a requested save/exit for verified completion;
verify the file and process before the next install. Full native station,
raise, real combat, natural reinforcement, reassignment, ownership/title/pirate
recreation, and cold-reload checks remain required. No Stage 6 activation.

### Verified .1 install checkpoint

CK3 exited normally; both final desktop inventory and process check show no
running game. The .0 manual native save exists, is readable ZIP text, and contains
`meta_date=7899.8.14`, player character 34886, and an owner-34886 native regiment
entry 16786644 (`type=light_horsemen`, `size=100`). It contains zero
`aawc_s6_probe` state. These are serialized observations, not callable identity
or origin proof. Hash and closed log receipts are in
`AAWC_1.11.6.0_FRESH_CAMPAIGN_CHECKPOINT.json`; raw save/log copies remain ignored
under `playtest/stage6-native-20261123/`, outside release payloads.

The .1 package is `release/stage6-diagnostic/1.11.6.1/AGOT_Alternate_World_Compatch_1.11.6.1.zip`.
Archive SHA-256: `FC33A0647DE7B8BB90D0ED39F5EF8DD0F8CE27E26078B9C7B7A55C47DDD59854`.
Manifest SHA-256: `5145D9D04F766A209CC05312AEED75118304A8B68FED97D8D210AA2595211DCC`.
Controlled installation into the existing OneDrive Documents Test slot passes
**498 source / 498 archive / 498 manifest / 498 installed**, exact bytes, clean
CRC, matching versions. Selection/playset order was unchanged. Prior .0 and
.17 recovery material remains until the lifecycle gate is resolved.

Final focused checks pass **10/10**, including default-disabled fixture rule
and byte-identical preservation of every .17 gameplay file. `git diff --check`
passes. See `AAWC_1.11.6.1_FOCUSED_CHECKS.json` for per-test results and package/
install receipts for hashes. No commit, push, tag, publication or later-stage
work occurred. Native execution of all .1 controls is NOT RUN. The keyboard
request is obsolete: use the new manual decision route; no user console action
is required to resume the covered steps.

| Implemented diagnostic feature | Automated result | .1 native result |
| --- | --- | --- |
| Manual opt-in, snapshot, cleanup | PASS (guard/caller/state tests) | NOT RUN |
| Retained-reference capture latch | PASS (no implicit recapture) | NOT RUN |
| Same-type duplicate stimulus | PASS (manual/reference guard) | NOT RUN |
| Scripted damage/refill stimuli | PASS (manual/reference guard; no accounting) | NOT RUN |
| Resize/destruction stimuli | PASS (manual/reference guard; no accounting) | NOT RUN |
| Default-off localization and packaging | PASS (encoding/keys/parity) | NOT RUN |
| Ten zero training inputs and previous stage preservation | PASS | No activation claimed |

Next: launch exact .1 in debug mode using existing Test selection; enable
**AAWC Reforging disposable fixtures** in a new campaign before world generation.
Use TEST S6 01/02 to prove the loaded .1 marker and capture its native reference.
Save at each lifecycle boundary. Native UI performs station/unassign/reassign,
raise/disband and real combat; distinguish scripted damage/refill from actual
combat/natural reinforcement. The current nine controls do not yet supply an
ownership-transfer test stimulus; investigate the documented native route or
add a bounded fixture only after confirming syntax. Personal/title/pirate
recreation and cold reload remain required. Retain all NOT RUN rows until
observed, and never promote D9 from aggregate changes or native-save IDs alone.

COMPUTER_USE_PATTERN: {"goal":"Enter and save fresh CK3 Test campaign","preconditions":"Exact candidate installed; main menu visible","steps":["New Game","Play as Any Ruler","Random Character","Start","Military","System menu","Save Game locally","Exit Game","Exit to Desktop with autosave unchecked"],"verification":"Fresh paused ruler, distinct native save and closed process"}
COMPUTER_USE_TRACE: {"candidate":"1.11.6.0","ruler":"Lysarion of The Arm","date":"7899.8.14","military":"One unstationed 100-man regiment","result":"Fresh campaign/save verified; scripted probe NOT RUN","keyboard":"Console shortcuts ineffective through both supported input surfaces","mouse":"Save and clean exit successful"}

## .1 live-launch continuation: user dismissal required

Real CK3 1.19.0.6 was launched with debug mode and reached the main menu as
PID 41856. Exact resumed parity is PASS 498/498/498/498; focused tests PASS
10/10. The Account Linking modal asks to overwrite an existing Steam link.
No authentication action was automated; user dismissal with No is required by
Computer Use guidance. Preserve the running session. Fresh-campaign entry,
fixture enablement, runtime version marker and every .1 lifecycle row remain
NOT RUN. This is a UI authentication boundary, not evidence against native
regiment feasibility. Zero Stage 6-specific startup error lines were found.

See AAWC_1.11.6.1_STARTUP_CHECKPOINT.json (live log snapshot hashes) and
AAWC_1.11.6.1_RESUMED_PARITY.json. The original lifecycle acceptance remains
required; there is no new downstream objective. No install/source payload was
changed and no release was published. Resume at New Game / Game Rules once
the user dismisses the modal; do not duplicate the running process.

## Current continuation review (2026-11-23)

The same CK3 PID **41856** is still at the Account Linking prompt, directly
observed twice in this continuation. No desktop input or account action was
sent. The user was asked to dismiss with **No**; the running session remains
preserved. This is a user/UI prerequisite, not a failed native regiment test.
All .1 live lifecycle rows and the runtime version marker remain **NOT RUN**.

Fresh read-only verification passes **10/10** focused tests and exact
**498/498/498/498** source/archive/manifest/install parity, clean CRC and no
missing/extra/changed entries. The archive hash remains `FC33A0647DE7B8BB90D0ED39F5EF8DD0F8CE27E26078B9C7B7A55C47DDD59854`.
No payload changed, so no version increment, rebuild or reinstall was warranted.
Both dirty checkouts were preserved (the older AAWC has 12 tracked dirty paths).

Source review re-established two precise limits. AGOT
`common/on_action/agot_on_actions/agot_death.txt:651-710` creates same-type
regiments and destroys originals during pirate succession through a dummy owner
and successor. Personal inheritance, administrative-title ownership, and actual
pirate recreation therefore require separate live evidence. CK3
`common/on_action/combat_on_actions.txt:1-15` documents Combat/Combat-side and
army/wipe contexts, without establishing the required exact regiment-to-origin
and loss-cause bridge. `stationed_holding` search matches are game-concept
aliases. These are bounded source findings, **not proof of engine impossibility**.
Source hashes/excerpts and fresh verification outcomes are retained in
`AAWC_1.11.6.1_CONTINUATION_REVIEW.json`.

### Stage 6 feature allocation and acceptance

| Feature | Prerequisite / required acceptance | Current disposition |
| --- | --- | --- |
| Native lifecycle diagnostic | Fresh .1 fixture-enabled campaign; callable reference discriminates duplicates and survives appropriate lifecycle/reload; exact station/cause data, no inferred substitute | Nine controls implemented; automated PASS; live NOT RUN |
| Adult training eligibility | 5% young / 2% older; children/elderly excluded; approved throughput and integrated D9 lifecycle | Inactive; throughput and D9 unresolved |
| Specialized building allowances | Approved per-level mapping; specialized holdings can exceed 50% young / 30% older; parent-cohort bounds | Inactive; mapping and integrated lifecycle missing |
| Building/type support discounts | Approved type/building mapping from 6 toward approximately 2 support population per MAA; exact unit costs | Inactive; mapping and D9 missing |
| Assigned-holding replenishment | Exact callable holding origin and stable reference through raise, replenish, ownership and reload; exact cohort conservation | Inactive; D9 unproven |
| Casualty accounting | Classified native regiment loss cause excluding resize, disband, transfer and recreation; approved 50/50 rule applied exactly once | Inactive; D9 unproven |
| Unstation/reassignment accounting | Exact old/new holding, assignment lifecycle and stable identity; 75/25 accounting without double debit | Inactive; D9 unproven |
| Military building outputs | Approved output/military mappings plus above prerequisites; scope excludes later-stage general outputs | Inactive; prerequisites unresolved |

No independent production feature is authorized by the source evidence alone.
Keep all ten training inputs zero; do not repurpose proposal metadata, count
deltas, native save IDs, or owner-wide pools as the missing authority. Resume
New Game / Game Rules after user dismissal, then execute every lifecycle row
above. Do not use the old .0 save as .1 fresh-campaign evidence.
