AAWC Reforged Stage 6 follow-up: fix live Men-at-Arms replenishment, show military population, and review building progression.

Work in the MiniPC AAWC-dev checkout. Read docs/AGOT_Alternate_World_Compatch_Documentation_Master.md, especially the Stage 6 active-building and accounting/lifecycle contracts and the latest live evidence. Use the AAWC Reforged discussion where accessible. Confirm the exact build Shea tested and the loaded mod/playset if you can; do not assume the latest checkout and the player’s installed build are identical. Preserve unrelated local changes. Do not publish or push.

1. Fix the gameplay blocker first. Shea stationed a Men-at-Arms regiment in a holding and saw no men arrive, so could not establish a regiment or test the rest of the lifecycle. Reproduce through standard CK3 controls in a fresh campaign on the player-facing build, not merely a test-rule adapter, scripted refill, or diagnostic. Begin with a normally obtainable regiment and an eligible holding. Trace the real stationing and recruit/replenishment path, including local adult availability, military capacity, construction prerequisites, cadence and rounding, and whether the native regiment’s actual current troop count changes. Determine whether the root cause is code, an unreachable prerequisite, the loaded build, or something else. Repair what is broken. If it is an intended shortfall, make the reason and remedy visible. Do not call this fixed on the strength of the prior fixtures or casualty test.

Expected behavior: initial recruiting and subsequent refill draw from the exact station holding’s eligible young and older adult cohorts and show actual troop gains on the normal recruitment cadence. No borrowing from other holdings, unstationed refill, free vanilla refill, or double charging. Preserve the documented military accounting, regiment-type costs, reassignment and loss/refund behavior. Building effects keep training rate (multiplier) separate from each cohort’s military capacity (percentage). One in eight and ten percent were illustrative, not new defaults.

2. Add a Military row or slot to the existing Population tab. Show the actual military population contributed by the selected holding, including a meaningful zero state. In the tooltip, distinguish current numbers and standing share by cohort from the applicable cap, training modifiers, replenishment, and what is blocking recruitment when that is known. Clarify that military population and native MAA troop strength are not necessarily one-for-one. Use the authoritative holding ledger and make values update with gameplay. Keep the current icons and the detailed building descriptions/tooltips; final copy tuning can wait.

3. Do a focused prerequisite audit across active building chains. Check Barracks first: establish whether the Tribal restriction is intentional, whether a tribal equivalent exists, and whether a Tribal player has a practical route to basic military recruitment. Generally make essential functions reachable at low tiers in Tribal holdings, while limiting higher tiers. Preserve distinctive chains and meaningful government or regional restrictions. Expand purposeful innovation gates where sensible; Manorialism is a good example. Use relevant innovations to gate advanced tiers and more specialized buildings or MAA support, without blocking the core military loop. Review all six population dimensions for sensible, achievable prerequisites using existing CK3 systems where they fit. Avoid circular prerequisites, technology gates that the intended player cannot reach, arbitrary blockers, and wholesale rebalancing. Record the meaningful changes and rationale, with clear player-facing unlock conditions.

Return the exact candidate/build and loaded playset, live before/after troop and local population counts, and short retest steps Shea can follow from a fresh save. Prove one normal initial recruit/refill flow and one negative control (unstationed or depleted local capacity); verify the Military row against the same holding and one Tribal entry plus one innovation-gated upgrade. Separate what you tested from what remains open. Shea will retest the other MAA behaviors after replenishment works.

## 2026-11-30 Rosby fresh-start diagnostic

The MiniPC Test playset loaded CK3 `1.19.0.6 (Scribe)`, AGOT `0.5.2.1`,
AAWC `1.11.6.46`, and Dependencies `1.1.2`, ordered AGOT, AAWC, then
Dependencies. A fresh Century of Blood lobby was changed explicitly to Age of
Silence, Lost Faith & Culture Disabled, AAWC Baronies Default, Diagnostic
Logging Summary, and Disposable Test Fixtures Disabled. The generated map was
all ruin/wilderness and the only selectable normal-play entrant was the custom
landless adventurer.

The entrant died on day zero before Rosby could be settled. CK3 displayed
`Game Over`, `died in his sleep`, and `Played: 7899-7899 (0 days)`. The runtime
error stack attributed the disappearance to
`aawc_1101_final_generated_ruler_equalization_effect`, specifically its final
unlanded-character cleanup. That cleanup's indirect `any_player` comparison did
not exclude the newly created landless player, so the first actual blocker in
the requested Rosby flow was startup cleanup, before colonization or Stage 6
monthly processing.

Local candidate `1.11.6.47` added `is_ai = yes` to that cleanup, but its fresh
live replay still ended at `Game Over` on day zero. At this after-lobby instant
the selected custom adventurer still satisfies `is_ai = yes`; the assumption
that the AI trigger distinguished the eventual player was false. Candidate
`1.11.6.48` therefore preserves the stable normal-play entrant class with
`NOT = { government_has_flag = government_is_landless_adventurer }` in this
final cleanup. The preselection cleanup remains unchanged and still removes
the old world's landless clutter. The focused suite asserts both the AI gate
and the adventurer exclusion. Positive `.48` live entry and the subsequent
Rosby recruitment controls remain pending and must not be inferred from this
diagnostic.

Fresh normal-play replay on installed `.48` again ended at `Game Over` on day
zero. The runtime scope identified `rosby Ivaniro` as holder of native title
`x_d_laamp_282`, and the lobby rendered an `Adventurer Realm`; nevertheless,
the government-flag exclusion did not match during the final cleanup. Local
candidate `1.11.6.49` therefore defines that terminal cleanup by its actual
purpose: remove unlanded AI non-rulers only (`is_ruler = no`). This preserves
all title-holding adventurer entrants without relying on player assignment or
government initialization timing. Positive `.49` entry and Rosby controls are
still required.

Fresh normal-play replay on installed `.49` again ended at `Game Over` on day
zero. The affected `rosby Stewarr` held native landless title
`x_d_laamp_282`; the runtime stack ended at line 998 of the final unlanded
purge. At this after-lobby instant CK3 therefore still reports the selected
title holder as both AI and not a ruler. Candidate `1.11.6.50` replaces the
unreliable `is_ruler = no` test with the stable title fact:
`NOT = { any_held_title = { is_landless_type_title = yes } }`. The purge still
removes ordinary unlanded AI characters but cannot consume a native landless
title holder. Positive `.50` entry and all Rosby recruitment controls remain
required; no colonization or Stage 6 MAA claim is inferred from this startup
repair.

Fresh normal-play replay on installed `.50` reached the paused campaign map,
but advancing time immediately produced `Game Over` for `rosby50 Pendric`,
native holder of `x_d_laamp_282`, with `Played: 7899-7899 (0 days)`. The
runtime stack again ended at line 998 of the final unlanded purge. This proves
that `any_held_title` is not a stable proxy during the after-lobby cleanup even
though the error scope already names the landless title. Candidate
`1.11.6.51` instead excludes the native character class directly with
`is_landless_adventurer = no`, matching the AAWC startup and colonization
triggers already evaluated on that scope. Positive `.51` entry and the Rosby
controls remain required; no MAA conclusion is inferred from this startup
diagnostic.

Fresh normal-play replay on installed `.51` again ended at `Game Over` before
one playable day. `rosby51 Egelstson`, native holder of `x_d_laamp_282`, died
in sleep on 7899.8.14 with `Played: 7899-7899 (0 days)`, and the runtime stack
again reached line 998 of the final unlanded purge. The direct
`is_landless_adventurer` trigger is therefore also false during this specific
after-lobby lifecycle point. Candidate `1.11.6.52` instead requires
`NOT = { exists = primary_title }` before the purge can remove a character.
This matches the cleanup's actual purpose (untitled AI cleanup) and preserves
the concrete title existence already visible in the failing runtime scope,
without relying on player, ruler, government, or landless-class timing.
Positive `.52` entry and all Rosby recruitment controls remain required; no
colonization or MAA conclusion is inferred from this startup repair.

Fresh normal-play replay on installed `.52` again ended at `Game Over` on the
opening date. `rosby52 Tydwell`, native holder of `x_d_laamp_282`, died in
sleep with `Played: 7899-7899 (0 days)`. The runtime stack again ended at line
998 of the terminal unlanded purge, proving that `primary_title` is also unset
for this character during the same after-lobby lifecycle point even though the
runtime scope names the native title. Candidate `1.11.6.53` removes this
redundant terminal purge. The preselection reset and narrower lineage cleanup
passes already remove the old-world setup population; retaining another broad
death sweep after player creation has no safe player/title/government
discriminator and is not required for the empty-world contract. All landed
reset, colonization, population, Stage 6 MAA, UI, and building rules remain
unchanged. Positive `.53` entry and every Rosby recruitment control remain
required; no colonization or MAA conclusion is inferred yet.

Fresh normal-play replay on installed `.53` still ended at `Game Over` on the
opening date. `rosby53 Merchin`, native holder of `x_d_laamp_282` (internal
character 35201), died in sleep with `Played: 7899-7899 (0 days)`. The
multiplayer log assigned that character to the local machine at 20:15:14 and
the after-lobby flow began at 20:15:17, but the later Age of Silence player
setup message never appeared. Source order places the final generated-ruler
cleanup between the working `every_player` landless setup hook and the player
relocation hook. Its four remaining destructive candidate sweeps still rely
on the same transient `any_player` comparison and can classify a native
landless-title holder as landed during this lifecycle.

Candidate `1.11.6.54` therefore records a dedicated protection flag while
`every_player` and `is_landless_adventurer` are valid in the immediately prior
lineage-safe setup hook. All four destructive branches in the final cleanup
exclude that flag, as do the two invoked return helpers. This does not retain
the removed blanket unlanded purge or alter landed reset, colonization,
population, Stage 6 MAA, UI, or building rules. Positive `.54` live entry and
all Rosby recruitment controls remain required; no MAA result is inferred
from the source repair.

Fresh normal-play replay on installed `.54` still ended at `Game Over` on the
opening date. `rosby54 Eudane`, native holder of `x_d_laamp_282` (internal
character 35189), died in sleep at age 25 with `Played: 7899-7899 (0 days)`.
The `.54` source contained both the durable mark and all four cleanup guards,
but the after-lobby on-action list actually invoked the destructive final
cleanup before the lineage-safe player-mark hook. The earlier “immediately
prior” description was therefore an ordering assumption, not the execution
order, and the flag did not exist when cleanup evaluated the player.

Candidate `1.11.6.55` moves `aawc_1104_lineage_safe_landless_setup`
immediately before `aawc_1101_final_generated_ruler_equalization` in the
after-lobby list. The focused regression now asserts that ordering as well as
the mark and four guards. No cleanup selection criteria, colonization,
population, Stage 6 MAA, UI, or building rule changed. Positive `.55` live
entry and the Rosby recruitment controls remain required; no MAA result is
inferred from this startup-order repair.

Fresh normal-play replay on installed `.55` still ended at `Game Over` on the
opening date. `rosby555 Tydwell`, native holder of `x_d_laamp_282` (internal
character 35141), died in sleep at age 25 with `Played: 7899-7899 (0 days)`.
The reordered hook did run before cleanup, but its success message was absent:
the protection mark was still nested under `is_landless_adventurer`, which is
false at this transient lifecycle instant even though CK3 subsequently renders
the native landless title. Candidate `1.11.6.56` marks every selected player
unconditionally inside the pre-cleanup hook, using the stable `every_player`
identity. Landless-only camp-follower suppression remains under the original
predicate. Positive `.56` live entry and all Rosby controls remain required;
no colonization or MAA conclusion is inferred yet.

Fresh normal-play replay on installed `.56` again ended at `Game Over` on the
opening date. `r56 Dedwyck`, native holder of `x_d_laamp_282` (internal
character 35308), died in sleep at age 25 with `Played: 7899-7899 (0 days)`.
The runtime stack identified a different and earlier death source:
`agot_house_customizer.0024`, called by AGOT's own after-lobby effect before
the AAWC protection hook. That event kills all characters in AGOT's global
`hc_dummies` list, and Ruler Designer had reused one of those placeholder
identities as the selected custom adventurer.

Candidate `1.11.6.57` runs the lineage-safe player hook before
`agot_on_game_start_after_lobby` itself and removes each selected player from
`hc_dummies` before AGOT purges the remaining placeholders. It retains the
durable AAWC cleanup flag and leaves every unselected dummy eligible for AGOT's
normal cleanup. The focused regression asserts the exact ordering and list
removal. Positive `.57` live entry and all Rosby recruitment controls remain
required; this startup repair does not establish any colonization or MAA
result by itself.

Fresh normal-play replay on installed `.57` still ended at `Game Over` on the
opening date. `r57 Crooke`, native holder of `x_d_laamp_282` (internal
character 35253), died in sleep at age 25 with `Played: 7899-7899 (0 days)`.
The early AAWC hook demonstrably ran at 21:16:27, but AGOT's unfiltered
`agot_house_customizer.0024` purge still killed the selected identity at
21:16:30. Removing the current player scope from `hc_dummies` therefore did
not detach the stored transitional placeholder reference.

Candidate `1.11.6.58` performs the Age-of-Silence cleanup directly at AGOT's
original purge boundary. It iterates the same `hc_dummies` list, skips only
the selected character carrying the durable AAWC protection flag, and kills
every other live placeholder normally. Non-AAWC and non-Age-of-Silence starts
still call AGOT's original event. The focused regression asserts the rule
gate, list, live-placeholder filter, and player-protection exclusion. Positive
`.58` live entry and all Rosby recruitment controls remain required; no
colonization or MAA result is inferred yet.

Fresh normal-play replay on installed `.58` still ended at `Game Over` on the
opening date. `r58 Sunderchane`, native holder of `x_d_laamp_282` (internal
character 35158), died in sleep at age 25 with `Played: 7899-7899 (0 days)`.
The runtime log proves the `.58` branch executed at 21:31:17, but the selected
identity was nevertheless purged. The stored `hc_dummies` element is a weak
transitional character scope; testing a durable character flag on that stored
scope did not reliably identify the live selected player.

Candidate `1.11.6.59` keeps the same narrowly gated inline cleanup but replaces
the unreliable stored-flag predicate with `is_ai = yes`. All extinct-house
placeholders not controlled by a human remain AI and are cleaned with AGOT's
original `death_vanished` and lowborn effects; every human player is excluded.
Non-AAWC and non-Age-of-Silence starts still call AGOT's original event.
Positive `.59` live entry and all Rosby recruitment controls remain required;
no colonization or MAA result is inferred yet.

Fresh normal-play replay on installed `.59` still ended at `Game Over` on the
opening date. `r59 Bradgood`, native holder of `x_d_laamp_282` (internal
character 35244), died in sleep at age 25 with `Played: 7899-7899 (0 days)`.
The `.59` inline branch ran at 21:43:08, but `is_ai` also reflected the stored
placeholder's transitional state rather than the selected human controller.
AGOT's source gives the stable distinction at creation: extinct-house dummies
are ordinary generated characters, while the reused selected identity retains
`is_from_ruler_designer = yes`.

Candidate `1.11.6.60` keeps the same narrowly gated inline cleanup and excludes
only Ruler Designer identities. It purges live `hc_dummies` members for which
`is_from_ruler_designer = no`, preserving the selected normal-play entrant
without relying on transient flags or controller state. Non-AAWC and
non-Age-of-Silence starts still call AGOT's original event. Positive `.60`
live entry and all Rosby recruitment controls remain required; no colonization
or MAA result is inferred yet.

## 2026-12-01 Rosby normal-play result on 1.11.6.60

The hash-pinned Test playset loaded CK3 `1.19.0.6 (Scribe)`, AGOT Open Beta
`0.5.2.1`, AAWC `1.11.6.60`, and Dependencies `1.1.2`, ordered AGOT, AAWC,
then Dependencies. Source, archive, installed payload, and manifest matched at
`507/507/507/507`. No commit, push, tag, or publication occurred.

The fresh normal path used First Ranger Voris -> Create Adventurer, then a
normal Ruler Designer character, Jaimena Tascer, age 25, Crownlander. Candidate
`.60` survived the opening cleanup, and Jaimena settled Rosby normally on 19th
of Eighth Moon, 2 A.D. Rosby was a player-owned Tribe, not a colony. Its
population and monthly processing initialized at 100 total, with underlying
young/older adults `40/25`; the Population tab showed civilian `40/25` and
Military `0/0`.

The unstationed control remained Military `0/0`. This is the documented
active-only condition: baseline training rate and capacity make a holding
eligible to support an active stationed regiment; they do not create an
unstationed reserve.

An ordinary Light Footmen regiment was bought through the Military panel and
stationed in Rosby itself. Native starting strength was suppressed to `0/100`.
Across 11th of Ninth Moon -> 4th of Tenth Moon, 2 A.D., it advanced to `1/100`.
Realm soldiers changed `627 -> 628`; levies stayed `625`. Rosby's total
population stayed 100, while the UI changed to Military `6/0` and civilian
young/older adults `34/25`. The underlying young-adult cohort remained 40.
This is the expected exact-local six-adult first-support packet, with no
cross-holding borrowing, free vanilla refill, double charge, or population
creation.

The special AAWC War Camps I chain was then constructed through normal Tribal
holding controls and completed on 15th of Fourth Moon, 9 A.D. With total
population 133, the underlying young/older cohorts were `64/26`; the UI showed
civilian `58/26` plus Military `6/0`. The building exposed the configured
young/older training multipliers `1.10/1.06` and caps `11%/5%`. Whole-adult
rounding produced `floor(64*0.11) + floor(26*0.05) = 7 + 1 = 8` supported
adults. Six were already allocated, and the next Light Footman packet costs
six, so the regiment correctly remained at one: `6 + 6 > 8`. War Camps
improved both independent channels, but neither capacity nor the faster rate
overrides the indivisible packet or creates a reserve.

The first actual blocker in the strict `.46` fresh reproduction was therefore
pre-colonization startup cleanup, not Rosby monthly processing: AGOT's stored
`hc_dummies` entry killed the reused Ruler Designer adventurer. Candidate `.60`
is the smallest stable correction found at that boundary. After it, the
reported stationary zero did not reproduce: exact stationing produced the
first troop and matching local debit. A small valid holding is not left at zero
indefinitely.

The Population-tab Military row, icons, meaningful zero state, and detailed
rate/cap/blocking tooltips were visibly exercised against the same holding.
Barracks I was not offered to the Tribal Rosby holding; the intended entry-tier
AAWC equivalent, War Camps I, was offered and constructible. Archer Training
Grounds I and Warrior Lodges I remained purposefully unavailable with
`Requires Barracks 1` rather than silently bypassing their chain.

A later second-regiment station displaced Light Footmen from Rosby. Noncombat
attrition then correctly failed closed and did not count as casualty/refill
proof. Once Light Footmen were restored as the exact Rosby station, they
advanced `0/100 -> 2/100` by 13th of Sixth Moon, 17 A.D. This confirms exact
restation recruitment and rejects free unstationed refill. It is not claimed
as a fresh Rosby battle-replenishment receipt. A normal neighboring-adventurer
raid was explored, but declaring it required 450 prestige; no debug resource,
troop, or population injection was substituted. The accepted `.45` Greygates
battle receipt remains a control only.

Retest from a fresh save: select Age of Silence in the Test playset, create the
only adventurer entrant, settle Rosby, and confirm Military `0/0` while no
regiment is stationed. Buy ordinary Light Footmen, station them in Rosby, and
advance across a monthly production window; the first troop should consume six
local young adults while total population and levies stay unchanged. Build the
special AAWC War Camps I chain and inspect the Population tooltip for the
`1.10/1.06` rate multipliers and `11%/5%` caps. At roughly this campaign's
cohort size, one existing six-adult packet plus another will exceed the rounded
cap; grow the eligible cohorts enough to fit the next complete packet before
expecting troop two.

Full machine-readable evidence is in
`evidence/stage6/AAWC_1.11.6.60_ROSBY_NORMAL_PLAY_20261201.json`. CK3 was closed
to desktop without an exit autosave after the live test.

### Rosby battle-loss requirement closed (2026-12-03)

The previously missing real-battle replenishment evidence is now complete on
unchanged local `.60`. The user explicitly authorized temporary ordinary
Switch Character controls. Belaria was developed through normal gold gifting,
Bowmen purchase, provisions-funded refill, and camp travel; declining ordinary
imprisonment after her expulsion deadline started a native war. No console,
save edits, or injected resources, troops, or population were used.

Returned to Jaimena and restored the same Light Footmen to Rosby before the
measured baseline. Native Battle of Redpeak Field data, 7926.1.5-1.11, records
one Light Footman reduced to zero against 99 Bowmen. Regiment 16786629 remained
stationed at Rosby 4197, distinct from battle location 4199. The existing
bounded casualty estimate committed one receipt: three local civilian returns
and three adult deaths, releasing six military adults.

At native 7926.2.9 the regiment remained `0/100`, Rosby Military `0/0`, and
civilian young/older adults `176/40`. By the next support pulse it recovered;
the 7926.2.15 checkpoint records `1/100`, Military `6/0`, civilian `170/41`,
and total population `358 -> 359` solely from one normal birth. Older-cohort
aging accounts for the additional older adult. Cumulative charged soldiers
rose by one and classified adults by six, with no new casualty/lifecycle
receipt. Native refill stayed disabled; the battle-location holding has no
population ledger and supplied nothing. No replenishment defect or code repair
was needed.

Retest quickly from `Chieftess_Jaimena_of_Rosby_7926_02_09.ck3` in Test: keep the
Light Footmen unraised and stationed in Rosby, then advance to 15th Second Moon,
28 A.D. Expect the values above. All four checkpoint hashes, raw native combat
and population values, 17 passing accounting checks, and the full ordinary-play
provenance are retained in
`evidence/stage6/AAWC_1.11.6.60_ROSBY_BATTLE_REPLENISHMENT_20261203.json` and the
master's matching acceptance section. Focused tests passed 23/23 and 27/27;
the 506 installed inner files remain exact. The only raw package-parity
difference is the launcher-normalized outer descriptor. No new endpoint
Population-tab render is claimed; native saves supply the recovery cohort
comparison, while earlier accepted UI controls remain reused.

The pending Switch Character permission question and missing battle-loss task
are resolved. No required follow-on or blocked design decision remains for
this objective. `.60` remains locally installed and unpublished. CK3 was closed
after testing; no shipping files or display settings changed.
