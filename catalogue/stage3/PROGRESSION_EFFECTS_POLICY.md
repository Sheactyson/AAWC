# Building prerequisite progression and effects policy - 1.11.6.71

The compiler applies 56 positive prerequisite requirements to 55 specialized chains.
`catalogue/stage6/building_prerequisite_matrix.json` records all 131 chains / 771
levels, including explicit independent-chain rationales, resolved holding paths and
minimum innovation eras. The generator table is the editable dependency authority;
the matrix is generated from emitted predicates, not an assumed reachable flag.

## Positive prerequisite graph

Each schedule is target tier -> minimum source tier. Slash alternatives are OR;
separate rows are cumulative AND. `has_building_or_higher` preserves upgrades.
All source tiers exist, schedules are monotonic, and every duchy source is regular.
Basic resources, housing, defensive roots and civic/identity institutions remain
independent for the explicit reasons recorded on every level in the matrix.

| Chain | Foundation alternatives | Schedule | Rationale |
| --- | --- | --- | --- |
| archery_yards | barracks | 1 -> 1, 3 -> 2, 5 -> 3, 7 -> 4 | Professional archery training requires an established barracks system. |
| cavalry_courses | barracks | 1 -> 1, 3 -> 2, 5 -> 3, 7 -> 4 | Mounted specialization requires professional troop organization in addition to an eligible mount supply. |
| mustering_fields | barracks | 1 -> 1, 3 -> 2, 5 -> 3 | Large civilian musters require an established military administration. |
| regimental_grounds | barracks | 1 -> 1, 3 -> 2, 5 -> 3, 7 -> 4 | Regimental drill expands from the barracks hierarchy. |
| warrior_lodges | barracks | 1 -> 1, 3 -> 2, 5 -> 3, 7 -> 4 | Permanent martial societies require a supporting barracks system. |
| workshops | smiths | 1 -> 1, 3 -> 2, 5 -> 3, 7 -> 4 | Advanced bowmaking workshops require tools from an ordinary smith; basic crafts never require advanced bowmaking. |
| infirmaries | hospices | 1 -> 1, 3 -> 2, 5 -> 3 | Professional clinical care develops from basic hospice care. |
| watchtowers | outposts | 1 -> 1, 3 -> 2, 5 -> 3, 7 -> 4 | Permanent watchtowers extend an established local patrol network. |
| breweries | cereal_fields | 1 -> 1, 3 -> 2, 5 -> 3, 7 -> 4 | Brewing capacity follows the local grain supply. |
| farm_estates | cereal_fields / paddy_fields / pastures | 1 -> 1, 3 -> 2, 5 -> 3, 7 -> 4 | Manorial estates retain grain, rice and pastoral routes instead of forcing cereal terrain onto every estate. |
| plantations | pastures / cereal_fields | 1 -> 1, 3 -> 2, 5 -> 3, 7 -> 4 | Dryland plantation estates require local farming or pastoral land management, not wet/arable-only manors. |
| spice_plantation | farm_estates / cereal_fields / paddy_fields | 1 -> 1, 3 -> 2, 5 -> 3, 7 -> 4 | Spice estates require farming on their own fertile terrain; desert plantations are not a compatible foundation. |
| urban_farms | waterworks | 1 -> 1, 3 -> 2, 5 -> 3, 7 -> 4 | Dense urban cultivation depends on progressively stronger water infrastructure. |
| murex_farm | coastal_fisheries | 1 -> 1, 3 -> 2, 5 -> 3, 7 -> 4 | Murex cultivation requires an established coastal harvesting base. |
| wind_furnace | smiths | 1 -> 1, 3 -> 2, 5 -> 3, 7 -> 4 | Advanced furnace engineering requires mature smithing workshops. |
| powder_magazine | smiths | 1 -> 2, 3 -> 3, 5 -> 4, 7 -> 5 | Powder manufacture and storage require progressively stronger metalworking support. |
| leatherworkers | smiths | 1 -> 1, 3 -> 2, 5 -> 3 | Specialist hide processing requires basic toolmaking as well as a hide supply. |
| shipwrights | smiths | 1 -> 1, 3 -> 2 | Shipbuilding yards require an basic toolmaking base. |
| guild_halls | smiths | 1 -> 1, 3 -> 2, 5 -> 3, 7 -> 4 | Guild halls require a progressively developed toolmaking base. |
| caravanserai | smiths | 1 -> 1, 3 -> 2, 5 -> 3, 7 -> 4 | Long-distance caravan services require a local toolmaking and repair base. |
| river_docks | smiths | 1 -> 1, 3 -> 2, 5 -> 3 | River commerce docks require a supporting toolmaking base. |
| monument_works | smiths | 1 -> 1, 3 -> 2, 5 -> 3 | Monumental construction requires organized local toolmaking. |
| urban_tenements | public_squares | 1 -> 1, 3 -> 2, 5 -> 3 | Dense housing follows the staged development of an urban public realm. |
| sewers | waterworks | 1 -> 1, 3 -> 2, 5 -> 3 | Engineered sewerage requires progressively developed water infrastructure. |
| irrigation_estates | waterworks / qanats | 1 -> 1, 3 -> 2, 5 -> 3, 7 -> 4 | Agricultural irrigation may advance through either public waterworks or qanat engineering. |
| public_baths | waterworks / qanats | 1 -> 1, 3 -> 2, 5 -> 3 | Bathhouse scale follows the available fresh-water infrastructure. |
| scholars_quarters | monastic_schools / scriptorium | 1 -> 1, 3 -> 2, 5 -> 3 | Lay scholarly communities require a progressively developed teaching or manuscript institution. |
| duchy_agricultural_estates | cereal_fields / farm_estates | 1 -> 3, 2 -> 5, 3 -> 7 | Regional estates require high-tier local agricultural infrastructure. |
| duchy_civic_court | capital_bureau / hospices | 1 -> 3, 2 -> 5, 3 -> 7 | Duchy courts grow from civil administration or a permanent public-service institution, without requiring administrative government. |
| duchy_grand_harbor | common_tradeport | 1 -> 3, 2 -> 5, 3 -> 7 | A grand harbor authority requires a high-tier local port. |
| duchy_grand_hospital | infirmaries | 1 -> 3, 2 -> 4, 3 -> 6 | A regional hospital requires progressively advanced clinical infrastructure. |
| duchy_military_college | barracks | 1 -> 3, 2 -> 5, 3 -> 7 | A military college requires a mature professional barracks system. |
| duchy_royal_theatre | public_squares | 1 -> 3, 2 -> 4, 3 -> 5 | A royal theatre requires a mature public cultural realm. |
| archery_ranges | archery_yards / barracks | 1 -> 3, 2 -> 5, 3 -> 7 | Regional ranges require high-tier local archery training grounds. |
| blacksmiths | smiths | 1 -> 3, 2 -> 5, 3 -> 7 | Duchy blacksmithing requires high-tier local smiths. |
| jousting_lists | cavalry_courses / stables | 1 -> 2, 2 -> 4, 3 -> 6 | Jousting institutions require developed mounted training. |
| military_academy | regimental_grounds | 1 -> 3, 2 -> 5, 3 -> 7 | A military academy requires mature regimental drill grounds. |
| royal_armory | smiths | 1 -> 4, 2 -> 6, 3 -> 8 | A royal armory requires the highest tiers of local metalworking. |
| siege_works | quarries | 1 -> 3, 2 -> 5, 3 -> 7 | Permanent siege works require high-tier stone supply. |
| siege_works | smiths | 1 -> 3, 2 -> 5, 3 -> 7 | Permanent siege works require high-tier metalworking. |
| march | ramparts | 1 -> 3, 2 -> 5, 3 -> 7 | A marcher command requires mature local fortifications. |
| scholastic_guilds | scholars_quarters | 1 -> 2, 2 -> 4, 3 -> 6 | Duchy scholastic guilds require a mature lay scholarly community. |
| examination_hall | capital_bureau / monastic_schools | 1 -> 3, 2 -> 5, 3 -> 7 | Examinations draw on civil administration or institutional schooling, retaining non-administrative merit governments. |
| tax_assessor | capital_bureau / hospices | 1 -> 3, 2 -> 5, 3 -> 7 | Assessment requires civil administration or established public-service records rather than one government type. |
| lighthouse | common_tradeport | 1 -> 3, 2 -> 5, 3 -> 7 | A regional lighthouse authority requires a high-tier port. |
| royal_garden | public_squares / orchards | 1 -> 3, 2 -> 4, 3 -> 5 | Royal gardens require a mature public amenities base. |
| leisure_palace | public_squares / orchards | 1 -> 3, 2 -> 4, 3 -> 5 | A leisure palace requires a mature public amenities base. |
| royal_forest | hunting_grounds | 1 -> 3, 2 -> 5, 3 -> 7 | A royal preserve requires mature local game management. |
| dragon_kiln | smiths | 1 -> 3, 2 -> 5, 3 -> 7 | Dragon kiln engineering requires high-tier metalworking. |
| glass_gardens | waterworks | 1 -> 3, 2 -> 5, 3 -> 7 | Large glass gardens require high-tier water infrastructure. |
| great_megalith | megalith | 1 -> 3, 2 -> 6 | A great megalith requires an established local megalithic tradition. |
| slave_diplomacy | slave_camps | 1 -> 3, 2 -> 5, 3 -> 7 | Coercive diplomatic administration requires a mature forced-labor apparatus. |
| slave_intrigue | slave_camps | 1 -> 3, 2 -> 5, 3 -> 7 | Coercive intelligence administration requires a mature forced-labor apparatus. |
| slave_learning | slave_camps | 1 -> 3, 2 -> 5, 3 -> 7 | Coercive learning administration requires a mature forced-labor apparatus. |
| slave_martial | slave_camps | 1 -> 3, 2 -> 5, 3 -> 7 | Coercive military administration requires a mature forced-labor apparatus. |
| slave_stewardship | slave_camps | 1 -> 3, 2 -> 5, 3 -> 7 | Coercive stewardship administration requires a mature forced-labor apparatus. |

## Reachability boundary

The solver (`z3-solver==4.15.4.0`) checks all eight supported construction holdings,
all lower upgrade levels, shared local prerequisites, native exclusions, terrain,
government identity and innovation era constraints. Retained main holdings stay
separate from their AAWC annexes. The 23 reconciled main-holding routes are imported
unchanged; upstream monastery/pirate main levels are modeled separately.
Native cultural OR alternatives remain intact. Regional/cultural/faith/DLC/count
conditions are conditional symbolic inputs, not claims about a specific map site,
faith combination or save. Cash, construction time and ordinary slot acquisition
are not simulated. Each witness fits at most three ordinary slots and one duchy
slot; the player must still unlock those ordinary slots in the actual holding. Terrain aliases
use a single canonical terrain; special modifier terrain substitutes are not a
claim of coverage. Tests distinguish government restrictions from holding type.

**Separate inherited blockers:** AGOT's Wind Furnace terrain trigger is `always = no`;
Spice Plantation's region clause is an empty `OR`. Their 16 levels are flagged in
the matrix. Their dependency paths are proved conditional on a valid site rule;
actual construction remains blocked even with prerequisites satisfied. Do not
silently broaden those regional designs here. A follow-up must reconcile those
two native site gates. This is not a prerequisite cycle or a technology change.

Construction-list visibility and live integrated verification remain downstream.
The matrix's holding paths include prerequisite compatibility: e.g. Barracks-based
specialists do not gain tribal access merely because their own base gate allows
tribal holdings. The visibility task must account for these dependency domains.

## Effects inventory and authority

| Inventory key | Status | Precise policy |
| --- | --- | --- |
| `structural_conditions` | `implemented` | The six cumulative dimensions—Sustenance, Habitation, Opportunity, Health, Security, and Amenities—are functional holding inputs through the Stage 2 contribution adapter. Their compact building text describes that live structural input. |
| `settlement_space` | `implemented` | The authored space percentage is a functional holding-capacity input through the Stage 2 settlement-space adapter. It is distinct from the obsolete fixed “Building Capacity” display. |
| `construction_unlocks` | `implemented` | Holding, terrain, culture/innovation, faith/doctrine, title, government, resource, and prerequisite predicates are real Stage 3 construction gates. |
| `custom_holding_modifiers` | `deferred_population_scaling` | New “This Holding” tax, income, levy, garrison, supply, development, control, and analogous native modifiers are not emitted. Their magnitude must come from the Stage 7 population/output model, not fixed per-building placeholders. |
| `custom_county_modifiers` | `deferred_population_scaling` | New “This County” economic, control, development, opinion, supply, and analogous outputs are not emitted until the Stage 7 scaling contract defines their semantics. |
| `custom_holder_modifiers` | `deferred_population_scaling` | New holder/owner skill, opinion, prestige, piety, lifestyle, and similar outputs are not emitted until Stage 7 defines population-scaled or institution-scaled semantics. |
| `custom_military_modifiers` | `implemented_holding_local_rate_and_capacity` | The Stage 6 exact-holding adapter implements Recruit/Reserve/Active rates and caps. Other proposed native effects remain outside that adapter. |
| `neutral_effect_desc_bridge` | `implemented_non_gameplay` | Each custom definition retains exactly `county_modifier = { development_growth_factor = 0 }` only because CK3 otherwise hides `effect_desc`. It has no numeric gameplay output and is never described as one. |
| `retained_main_line_native_modifiers` | `implemented_preserved` | Castle, city, settlement, temple, temple-citadel, and tribe main-line definitions keep their effective CK3/AGOT modifier blocks. Those retained upstream semantics remain functional until a separately authorized main-line scaling replacement exists. |
| `retained_old_growth_capacity_effect_desc` | `removed` | The 23 retained main-line levels no longer reference AAWC’s obsolete Growth Rating, fixed Building Capacity, or Migration Rating effect descriptions. The underlying Stage 2 population/conditions system remains authoritative. Ruin lifecycle roots had no matching obsolete overlay entries to remove. |

No native-role proposal is represented as functional. The generated runtime metadata embeds this inventory beside every level, and the focused validator rejects any custom `province_modifier`, `character_modifier`, or `holding_modifier`; it also permits only the exact zero-value presentation bridge in `county_modifier`.

## Validation boundary

Run:

```powershell
python -X utf8 -B scripts/generate_aawc_stage3_buildings.py --check
python -X utf8 -B -m unittest discover -s scripts -p 'test_aawc_stage3_progression_effects.py'
python -X utf8 -B -m unittest discover -s scripts -p 'test_aawc_stage3_buildings.py'
```

The focused progression suite proves graph closure, monotonicity, source-tier bounds, acyclicity, regular-foundation termination, duchy-slot reachability, per-level emission, effects-inventory coverage, absence of falsely functional custom outputs, and removal of obsolete retained-main-line effect references. These are source and deterministic-generation claims; direct rendered construction-menu and AI confirmation remain part of the integrated review candidate.
