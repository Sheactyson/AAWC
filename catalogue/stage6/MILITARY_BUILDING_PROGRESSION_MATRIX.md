# AAWC military-building progression implementation matrix

Status: design authority for the next implementation candidate. This matrix was
audited on 2026-12-08 against the authoritative checkout at
`C:\Users\sheac\OneDrive\Desktop\AAWC-dev`. The stale sibling checkout
`C:\Users\sheac\OneDrive\Desktop\AAWC` was not inspected or changed.

## Scope and current-state findings

The active Stage 3 catalogue has 131 chains and 771 levels. This matrix covers
all 45 chains whose current catalogue family or CK3 role is military,
fortification, military craft, mounted support, watch, raiding, or a military
duchy institution. The portability rules below are also the military slice of
the user's broader requirement that every ordinary chain receive a useful
tribal foundation and a staged non-tribal continuation.

Current gameplay output is narrower than the catalogue suggests:

- Generated catalogue levels carry only a zero native county modifier so their
  custom description renders. Their proposed native combat/stationing effects
  remain deferred.
- Only 14 chains feed the Stage 6 personnel adapter. The adapter collapses two
  legacy channels into three stages: young rate modifies Recruit and Active
  conversion, older rate modifies Reserve conversion, young capacity modifies
  Recruit and Active caps, and older capacity modifies Reserve cap.
- Barracks and Military Camps are currently unavailable in tribal holdings;
  War Camps are tribal-only and stop at tier 2. They are parallel chains, not a
  portable tribal-to-feudal path.
- The exact-slot population authority supports only `light_footmen`. The
  audited population-cost table contains 288 named MAA definitions, but the
  remaining 287 cannot yet receive Active personnel or a specialist-building
  benefit. Dragons and wyverns are intentionally excluded pseudo-regiments.
- Several existing specialist identities have no Stage 6 personnel modifier at
  all: mounted chains, smith/workshop chains, siege/firecraft chains, defensive
  chains, and most pirate chains.

### Current Stage 6 personnel modifiers at each chain's maximum tier

These are cumulative current-tier values; replaced lower tiers do not stack.
`YR/OR` are the legacy young/older rate multipliers and `YC/OC` are legacy cap
percentage-point additions. All military-relevant chains not listed here have
no Stage 6 personnel modifier.

| Chain | Max | Current channel | YR | OR | YC | OC |
|---|---:|---|---:|---:|---:|---:|
| Barracks | 8 | rate and capacity | +40% | +24% | +18 | +10 |
| Military Camps | 8 | rate and capacity | +40% | +24% | +18 | +10 |
| War Camps | 2 | rate and capacity | +20% | +12% | +12 | +6 |
| Oath Warriors | 4 | rate | +40% | +24% | 0 | 0 |
| Regimental Grounds | 8 | rate | +40% | +24% | 0 | 0 |
| Warrior Lodges | 8 | rate | +40% | +24% | 0 | 0 |
| Archery Yards | 8 | rate | +40% | +24% | 0 | 0 |
| Pirate Troop | 6 | rate | +42% | +24% | 0 | 0 |
| Pirate Military | 6 | capacity | 0 | 0 | +18 | +12 |
| Archery Ranges | 3 | rate | +45% | +30% | 0 | 0 |
| Jousting Lists | 3 | rate | +45% | +30% | 0 | 0 |
| Military Academy | 3 | rate and capacity | +60% | +45% | +15 | +12 |
| Military College | 3 | rate and capacity | +60% | +45% | +15 | +12 |
| Slave Martial | 3 | capacity | 0 | 0 | +15 | +12 |

This legacy shape must be replaced, not relabeled. In particular, Barracks and
Military Camps are duplicates, general cap bonuses exceed the requested ceiling,
and the adapter currently makes Active capacity follow the young channel.

### Current holding, innovation, terrain, and prerequisite inventory

Current holding abbreviations are `NS` = castle/city/church/temple-citadel/
monastery/pirate-den, `C` = castle, `T` = tribal, `P` = pirate-den, `A` = all
eight supported slot holdings, and `D` = duchy-capital classification with the
listed effective holding visibility. Repeated innovation entries mean the gate
is retained cumulatively at both tiers. Empty schedules have only inherited
native gates today; that is not acceptable for target tier 3.

| Existing chain(s) | Current holding/max | Current direct innovation schedule | Current terrain/site and dependency |
|---|---|---|---|
| Barracks, Military Camps | NS/8 | 3-4 House Soldiers; 5-6 Plate Armor; 7-8 Standing Armies | inherited all-terrain trigger; non-tribal/castle-city-church trigger |
| Mustering Fields | C/5 | 2 Barracks; 3-4 House Soldiers; 5 Plate Armor | excludes mountains/desert mountains/glacier; Barracks 1/2/3 |
| War Camps | T/2 | 2 Barracks | no terrain or local-chain dependency |
| Archery Yards | C/8 | 2 Mustering Grounds; 3-4 House Soldiers; 5-6 Advanced Bowmaking; 7-8 Royal Armory | no terrain; Barracks 1/2/3/4 |
| Oath Warriors | A/4 | 2 Barracks; 3-4 House Soldiers | inherited oath faith/culture/site route |
| Regimental Grounds | NS/8 | 2 Barracks; 3-4 House Soldiers; 5-6 Plate Armor; 7-8 Standing Armies | floodplains/farmlands/urban; Barracks 1/2/3/4 |
| Warrior Lodges | NS/8 | 2 Barracks; 3-4 House Soldiers; 5-6 Plate Armor; 7-8 Standing Armies | rough terrain or culture override; Barracks 1/2/3/4 |
| Cavalry Courses | C/7 | 2 Mustering Grounds; 3-4 Horseshoes; 5-6 Arched Saddle; 7 Professional Lances | requires Stables/Horse Pastures/Camel Farms/Elephant Pens and Barracks 1/2/3/4 |
| Camel Farms, Elephant Pens, Stables | NS/8 | 2 Mustering Grounds; 3-4 Horseshoes; 5-6 Arched Saddle; 7-8 Professional Lances | camel ARID/region; elephant JUNGLE/region/culture; stables all terrain |
| Horse Pastures | A at 1-2, NS at 3-8 | 2 Crop Rotation; 3-4 Manorialism; 5-6 Land Grants; 7-8 Cranes | STEPPE or culture override |
| Smiths | NS/8 | 2 Quilted Armor; 3-4 AGOT Mail; 5-8 Plate Armor | all terrain |
| Wind Furnace | NS/8 | 2 Quilted Armor; 3-4 AGOT Mail; 5-6 Plate Armor; 7-8 Royal Armory | native site is `always = no`; Smiths 1/2/3/4 |
| Workshops | NS/8 | 1-4 Advanced Bowmaking; 5-8 Royal Armory | all terrain; Smiths 1/2/3/4 |
| Leatherworkers | NS/6 | 2 Ledger; 3-4 Currency II; 5-6 Guilds | hide/trade supply; Smiths 1/2/3 |
| Shipwrights | NS/4 | 2 Ledger; 3-4 Armillary Sphere | WATER; Smiths 1/2 |
| Archery Ranges | D(NS)/3 | 1 Burhs; 2 Plate Armor; 3 Royal Armory | Archery Yards or Barracks 3/5/7 |
| Blacksmiths | D(NS)/3 | 1 Burhs; 2 Plate Armor; 3 Royal Armory | Smiths 3/5/7 |
| Military College | D(NS)/3 | 1 Burhs; 2 Plate Armor; 3 Royal Armory | Barracks 3/5/7 |
| Jousting Lists | D(NS)/3 | 1 Knighthood; 2 Plate Armor; 3 Professional Lances | Cavalry Courses or Stables 2/4/6 |
| March | D(NS)/3 | 1 Burhs; 2 Plate Armor; 3 Royal Armory | Ramparts 3/5/7 |
| Military Academy | D(NS)/3 | 1 Burhs; 2 Plate Armor; 3 Royal Armory | Regimental Grounds 3/5/7 |
| Royal Armory | D(NS)/3 | 1 Burhs; 2 Plate Armor; 3 Royal Armory | Smiths 4/6/8 |
| Siege Works | D(NS)/3 | 2 AGOT Siege I; 3 Catapult | Quarries and Smiths 3/5/7 |
| Slave Martial | D(NS)/3 | 2 Barracks; 3 House Soldiers | inherited slave law/culture; Slave Camps 3/5/7 |
| Dragon Kiln | D(NS)/3 | 1-2 Dragon Kiln; 3 AGOT Mail | hills/mountains/desert mountains plus culture; Smiths 3/5/7 |
| Powder Magazine | NS/8 | 1-2 Dragon Kiln; 3-4 AGOT Mail; 5-6 Guilds; 7-8 Cranes | inherited firecraft culture; Smiths 2/3/4/5 |
| Kora Kora Yards | T/4 | 2 Ledger; 3-4 Armillary Sphere | WATER |
| Pirate Control | P/6 | 2 Ledger; 3-4 Bailiffs; 5-6 Divine Right | inherited pirate eligibility |
| Pirate Economic | P/6 | 2 Currency I; 3-4 Currency II; 5-6 Guilds | inherited pirate eligibility |
| Pirate Fortification | P/6 | 2 Motte; 3-4 Battlements; 5-6 Hoardings | inherited pirate eligibility |
| Pirate Military, Pirate Troop | P/6 | 2 Barracks; 3-4 House Soldiers; 5-6 Plate Armor | inherited pirate eligibility |
| Pirate Supply | P/6 | 2 Ledger; 3-4 Armillary Sphere; 5-6 Guilds | inherited pirate eligibility |
| Building Moat | NS/8 | 2 Motte; 3-4 Battlements; 5-6 Hoardings; 7-8 Machicolations | plains/farmlands/wetlands/floodplains/steppe/urban |
| Curtain Walls | NS/8 | inherited only | plains/farmlands/wetlands/floodplains/steppe/urban/frozen flats |
| Hill Forts | NS/8 | inherited only | hills/highlands/mountains/desert mountains/terraced hills/glacier |
| Ramparts | NS/8 | inherited only | forest/taiga/jungle/cloudforest/bogs |
| City Walls | city/4 | inherited only | city and non-tribal |
| Palisades | tribal/pirate-den/2 | 2 Motte | no additional terrain gate |
| Idjang Forts | T/4 | 2 Motte; 3-4 Battlements | inherited regional/cultural route |
| Outposts | NS/8 | 2 Motte; 3-4 Battlements; 5-6 Hoardings; 7-8 Machicolations | broad frontier terrain list |
| Watchtowers | NS/8 | inherited only | desert/drylands/oasis; Outposts 1/2/3/4 |

## Target progression contract

### Holding portability and sequential progression

`U2` is the common ordinary-chain foundation. Tiers 1 and 2 use the same IDs in
castle, tribal, city, church, temple-citadel, monastery, pirate-den, and
settlement holdings, subject only to an intentional terrain/culture/faith/site
gate. Converting a tribal holding therefore preserves the built tier and exposes
the same chain's non-tribal continuation. Nomad and herder holdings remain out of
scope because their effective definitions expose no ordinary building slots.

Every level must retain `next_building` to its immediate successor. A level may
also require the dependency shown below, but no later level can be directly
constructed without its preceding tier.

The default non-duchy ceiling is:

| Holding | Maximum ordinary military tier |
|---|---:|
| Tribal, settlement | 2 |
| City, pirate den | 4 |
| Church, temple citadel, monastery | 6 |
| Castle | 8 |

Shorter source chains keep their authored ceiling. A chain with a terrain,
culture, faith, or regional identity keeps that restriction at every tier; the
restriction is rendered as an unmet requirement rather than hidden after the
holding domain has been satisfied. Duchy institutions remain three-tier
duchy-capital capstones and require a portable ordinary foundation rather than
pretending to be ordinary tribal buildings.

### Technology schedule

Every ordinary tier 3 has a direct, attainable innovation gate. Tier 5 and tier
7 add later gates when the chain reaches those levels. Tier 2 may keep an early
gate where the inherited route already requires one, but a tier-2 gate never
substitutes for the mandatory tier-3 gate.

| Gate code | Tier 3 | Tier 5 | Tier 7 |
|---|---|---|---|
| G-ORG | `innovation_house_soldiers` | `innovation_plate_armor` | `innovation_standing_armies` |
| G-BOW | `innovation_advanced_bowmaking` | `innovation_royal_armory` | `innovation_standing_armies` |
| G-LIGHT-MOUNT | `innovation_horseshoes` | `innovation_arched_saddle` | `innovation_agot_professional_lances` |
| G-HEAVY-MOUNT | `innovation_arched_saddle` | `innovation_plate_armor` | `innovation_agot_professional_lances` |
| G-CRAFT | `innovation_agot_mail` | `innovation_plate_armor` | `innovation_royal_armory` |
| G-SIEGE | `innovation_agot_siege_01` | `innovation_catapult` | `innovation_cranes` |
| G-FORT | `innovation_battlements` | `innovation_hoardings` | `innovation_machicolations` |
| G-SEA | `innovation_armilary_sphere` | `innovation_guilds` | `innovation_cranes` |
| G-FIRE | `innovation_dragon_kiln` | `innovation_guilds` | `innovation_cranes` |

All listed innovations exist in the maintained effective innovation inventory.
Native conditional alternatives remain alternatives; the compiler must not copy
an innovation outside an inherited `OR` and accidentally narrow the route.

### Personnel effect language and arithmetic

The replacement policy has first-class Recruit, Reserve, and Active fields. It
does not expose young/older adapter labels. Localization uses concise signed
forms such as `Recruit Rate: +5%`, `Reserve Cap: +8%`, and
`Active Staffing: -10%`. The hover explanation, not the building description,
owns age eligibility.

Caps are percentage additions to the appropriate population base. Rates are
percentages of the resulting stage cap per monthly pulse and use persistent
fractional carry. Specialist staffing discounts multiply the audited
Active-per-soldier cost, preserve a minimum cost of one Active adult, and retain
the fractional remainder so discounts cannot create free troops.

The neutral general-cap ladder is `+1/+2/+3/+4/+5/+6/+8/+10%` to Recruit,
Reserve, and Active caps at tiers 1-8, with no drawback and no conversion-rate
bonus. This is the only broad no-drawback option and tops out at +10% across the
board.

## General and support-chain implementation matrix

Terrain codes: `ALL` all terrain; `OPEN` plains/farmlands/floodplains/drylands;
`ROUGH` hills/highlands/mountains/desert mountains/canyon/glacier;
`FOREST` forest/taiga/jungle/cloudforest/bogs; `ARID` desert/drylands/oasis/canyon;
`STEPPE` steppe or the inherited cultural override; `JUNGLE` jungle plus the
inherited elephant regional/cultural route; `WATER` coastal or riverside.

| Existing chain | Current max/domain | Target role and maximum-tier tradeoff | Target tier/gates | Terrain/site | Dependency |
|---|---|---|---|---|---|
| Barracks | 8; non-tribal settled | Neutral readiness: Recruit/Reserve/Active Cap +10%; no negative | U2, 8, G-ORG | ALL | independent foundation |
| Military Camps | 8; non-tribal settled | Recruitment focus: Recruit Cap +15%, Recruit Rate +20%; Reserve Rate -10% | U2, 8, G-ORG | ALL | Barracks 1/2/3/4 at tiers 1/3/5/7 |
| Mustering Fields | 5; castle only | Reserve focus: Reserve Cap +20%, Reserve Rate +10%; Active Rate -10% | U2, 5, G-ORG through tier 5 | OPEN | Barracks 1/2/3 at tiers 1/3/5 |
| War Camps | 2; tribal only | Rapid mobilization: Recruit Rate +25%, Active Rate +15%; Reserve Cap -10% | U2, expand to 8, G-ORG | ALL | Military Camps 1/2/3/4 at tiers 1/3/5/7 |
| Regimental Grounds | 8; non-tribal settled | Professional corps: Active Cap +15%, Active Rate +20%; Recruit Cap -5% | U2, 8, G-ORG | current floodplains/farmlands/urban | Barracks 1/2/3/4 |
| Warrior Lodges | 8; non-tribal settled | Veteran cadre: Reserve Rate +15%, Active Rate +15%; Recruit Rate -10% | U2, 8, G-ORG | ROUGH or inherited culture override | Barracks 1/2/3/4 |
| Oath Warriors | 4; all supported holdings | Faith cadre: Active Rate +20%, matching staffing -10%; Reserve Cap -5% | U2, 4, G-ORG at tier 3 | inherited faith/culture/site | Barracks 1/2 |
| Pirate Military | 6; pirate den | Raider reserve: Reserve Cap +18%, matching staffing -10%; Active Rate -8% | U2, 6; G-ORG at 3/5 | WATER plus inherited pirate eligibility | Barracks 1/2/3 |
| Pirate Troop | 6; pirate den | Raider conversion: Active Rate +20%, matching staffing -15%; Reserve Cap -8% | U2, 6; G-SEA at 3/5 | WATER plus inherited pirate eligibility | Pirate Military 1/2/3 |
| Military Academy | 3; duchy capstone | Command focus: all three rates +10%; no cap increase | duchy 3, G-ORG equivalents at 1/2/3 | ALL | Regimental Grounds 3/5/7 |
| Military College | 3; duchy capstone | Logistics focus: all three caps +5%, all three rates +5%; no negative | duchy 3, G-ORG equivalents at 1/2/3 | ALL | Barracks 3/5/7 |
| Slave Martial | 3; duchy capstone | Coercive reserve: Reserve Cap +20%, Active Rate +10%; Recruit Rate -15%, retain native social downsides | duchy 3, G-ORG equivalents at 1/2/3 | inherited legal/culture route | Slave Camps 3/5/7 |

The percentage targets above are maximum-tier totals. Downstream implementation
must use monotonic per-tier ladders and clamp the combined effective cap/rate to
the existing safe range. Negative effects are explicit and may not be silently
discarded by the generator or UI.

## MAA specialist coverage matrix

The audited cost table is the named-regiment roster authority: all 288 IDs in
`zzzz_aawc_population_maa_cost_effects.txt` must be assigned to exactly one
human specialist family by a generated load-order inventory. The engine-family
matrix below covers every type visible in the checkout plus the separately
audited siege IDs. Individual cultural/regional names inherit their engine
family; they do not need one building chain apiece.

Every ordinary specialist uses U2. At its maximum tier it grants the matching
family `Active Staffing: -20%` and `Active Rate: +20%`, with `Reserve Cap: -5%`.
The effect applies only when a matching regiment is exactly stationed in the
holding. Nonmatching regiments receive no benefit and no penalty. This makes
mixed building sets useful without turning one specialist into a global best
choice.

| MAA family/type | Chain authority | Target max | Gates | Terrain/site | Current coverage |
|---|---|---:|---|---|---|
| `skirmishers` / light foot | Warrior Lodges | 8 | G-ORG | ROUGH or culture override | only `light_footmen` is staffed; no specialist effect |
| `spearmen` and `pikemen` | Regimental Grounds | 8 | G-ORG | ALL | missing |
| `heavy_infantry` | Military Camps | 8 | G-ORG | ALL | missing |
| `archers` and crossbow variants | Archery Yards | 8 | G-BOW | ALL | missing |
| `light_cavalry` | Stables | 8 | G-LIGHT-MOUNT | ALL | missing |
| `heavy_cavalry` and lancers/chariots | Cavalry Courses | 8 | G-HEAVY-MOUNT | OPEN | missing |
| `archer_cavalry` / horse archers | Horse Pastures | 8 | G-LIGHT-MOUNT | STEPPE | missing |
| camel-mounted variants | Camel Farms | 8 | G-LIGHT-MOUNT | ARID plus inherited region | missing |
| `elephant_cavalry` and staffed war beasts | Elephant Pens | 8 | G-HEAVY-MOUNT | JUNGLE plus inherited region/culture | missing |
| siege engines (`battering_ram`, `onager`, `mangonel`, `trebuchet`, `scorpions`, `ballistrai`, and audited variants) | Siege Works | 3 duchy capstone over Workshops | G-SIEGE | ALL | missing |
| maritime/raider roster (underlying human engine types) | Pirate Troop | 6 | G-SEA | WATER plus pirate eligibility | missing |
| `dragon`, wyvern, and other non-human pseudo-regiments | Dragon Kiln for combat/firecraft only | 3 duchy capstone | G-FIRE | hills/mountains/desert mountains plus culture | intentionally excluded from population staffing |

The specialist implementation is incomplete unless a validator proves:

1. every one of the 288 audited named MAA IDs is classified exactly once;
2. every classified human ID reaches the matching specialist branch;
3. no dragon/wyvern pseudo-regiment reaches population staffing;
4. the current `light_footmen` exact-slot behavior remains correct; and
5. adding a new effective-stack MAA definition fails the inventory check until
   it receives an explicit disposition.

## Equipment, fortification, and regional military inventory

These chains remain strategically military but do not change population caps or
general conversion rates. They retain or gain only matching equipment, combat,
fortification, supply, raid, or stationing effects.

| Chains | Current max/domain | Target role | Target progression |
|---|---|---|---|
| Smiths | 8; non-tribal settled | ordinary arms craft; prerequisite for armor specialists | U2, 8, G-CRAFT, ALL |
| Wind Furnace | 8; currently disabled native site | advanced armor craft | keep visibly disabled until an authoritative AGOT site exists; never treat as a reachable prerequisite |
| Workshops | 8; non-tribal settled; advanced bowmaking at entry | bow/siege craft | U2, 8, G-BOW; Smiths 1/2/3/4 |
| Leatherworkers | 6; non-tribal settled | light troop/mount equipment | U2, 6, G-CRAFT; Smiths 1/2/3 plus hide supply |
| Shipwrights | 4; non-tribal settled | maritime troop/raid support | U2, 4, G-SEA, WATER; Smiths 1/2 |
| Camel Farms | 8; non-tribal settled | camel specialist | U2, 8, G-LIGHT-MOUNT, ARID/region |
| Elephant Pens | 8; non-tribal settled | elephant specialist | U2, 8, G-HEAVY-MOUNT, JUNGLE/region/culture |
| Horse Pastures | 8; tier 1 already portable | horse-archer specialist | U2, 8, G-LIGHT-MOUNT, STEPPE/culture |
| Stables | 8; non-tribal settled | light-cavalry specialist | U2, 8, G-LIGHT-MOUNT, ALL |
| Cavalry Courses | 7; castle only | heavy-cavalry specialist | U2, expand to 8, G-HEAVY-MOUNT, OPEN; Barracks 1/2/3/4 |
| Archery Yards | 8; castle only | archer specialist | U2, 8, G-BOW, ALL; Barracks 1/2/3/4 |
| Archery Ranges | 3; duchy capstone | regional archer command | duchy 3; Archery Yards or Barracks 3/5/7 |
| Jousting Lists | 3; duchy capstone | heavy-cavalry command | duchy 3; Cavalry Courses or Stables 2/4/6 |
| Blacksmiths | 3; duchy capstone | regional equipment command | duchy 3; Smiths 3/5/7 |
| Royal Armory | 3; duchy capstone | elite mixed equipment | duchy 3; Smiths 4/6/8 |
| Siege Works | 3; duchy capstone | siege specialist | duchy 3, G-SIEGE; Quarries and Smiths 3/5/7 |
| March | 3; duchy capstone | frontier defense/supply | duchy 3, G-FORT; Ramparts 3/5/7 |
| Dragon Kiln | 3; duchy capstone | non-human/firecraft combat support only | duchy 3, G-FIRE; Smiths 3/5/7; inherited culture/terrain |
| Powder Magazine | 8; non-tribal settled | fire/siege equipment, with health/safety tradeoff | U2, 8, G-FIRE; Smiths 2/3/4/5 |
| Kora Kora Yards | 4; tribal only | regional warboat/raider support | U2, 4, G-SEA, WATER |
| Pirate Control/Economic/Fortification/Supply | 6; pirate den only | retain governance/economy/fort/supply identities; no personnel bonus | U2; cap at 4 in pirate den unless promoted to a non-pirate holding path; use G-SEA or G-FORT by role |
| Building Moat/Curtain Walls | 8; non-tribal settled | lowland fortification | U2, 8 castle/6 sacred/4 city, G-FORT; plains/farmlands/wetlands/floodplains/steppe/urban |
| Hill Forts | 8; non-tribal settled | rough-terrain fortification | U2, 8 castle/6 sacred/4 city, G-FORT; hills/highlands/mountains/desert mountains/terraced hills/glacier |
| Ramparts | 8; non-tribal settled | forest fortification | U2, 8 castle/6 sacred/4 city, G-FORT; forest/taiga/jungle/cloudforest/bogs |
| City Walls | 4; city only | urban specialization | U2 portable foundation; tiers 3-4 city only, mandatory tier-3 `innovation_battlements` |
| Palisades | 2; tribal/pirate | portable wooden foundation | keep at 2; may upgrade into the chosen terrain-appropriate fortification tier 3 after conversion |
| Idjang Forts | 4; tribal only | regional wooden/earthwork defense | U2; tiers 3-4 non-tribal where inherited regional/cultural gate holds; G-FORT at 3 |
| Outposts | 8; non-tribal settled | broad frontier watch | U2, 8 castle/6 sacred/4 city, G-FORT; inherited broad frontier terrains |
| Watchtowers | 8; non-tribal settled | arid watch specialization | U2, 8 castle/6 sacred/4 city, G-FORT; ARID; Outposts 1/2/3/4 |

## Required implementation locations

The downstream implementation must update the authorities, not hand-edit only
generated output.

- Catalogue identities/levels: `catalogue/stage3/catalogue.json` and, if new
  specialist IDs are unavoidable, the Stage 3 imported chain/level authorities.
- Holding domains, sequential upgrades, prerequisites, terrain/site gates, and
  descriptions: `scripts/generate_aawc_stage3_buildings.py`, regenerated
  `catalogue/stage3/construction.json`, `catalogue/stage3/runtime_metadata.json`,
  `catalogue/stage6/building_prerequisite_matrix.json`, and
  `mod/AGOT_Alternate_World_Compatch/common/buildings/zz_aawc_stage3_catalogue.txt`.
- Innovation schedules: `scripts/aawc_innovation_gates.py`, regenerated
  `catalogue/stage6/innovation_gate_matrix.json`, and the generated building file.
- Personnel modifier schema/ladders: replace the legacy two-channel shape in
  `catalogue/stage6/military_building_audit_policy.json`; regenerate
  `evidence/stage6/AAWC_STAGE6_BUILDING_MILITARY_AUDIT.csv` and
  `mod/AGOT_Alternate_World_Compatch/common/scripted_effects/aawc_stage6_building_effects.txt`
  through `scripts/generate_aawc_stage6_building_runtime.py`.
- Cap-based conversion and fractional carry:
  `mod/AGOT_Alternate_World_Compatch/common/scripted_effects/aawc_stage6_military_pipeline_effects.txt`.
- Specialist exact-slot routing and staffing discounts:
  `mod/AGOT_Alternate_World_Compatch/common/scripted_effects/aawc_stage6_local_maa_effects.txt`,
  casualty/allocation companions, and
  `zzzz_aawc_population_maa_cost_effects.txt`. Restore or replace the missing
  named-MAA inventory generator so the 288-ID coverage check is reproducible.
- Generated building localization:
  `mod/AGOT_Alternate_World_Compatch/localization/english/aawc_stage3_buildings_l_english.yml`.
  Military hover/MAA wording:
  `localization/replace/english/zzzz_aawc_population_maa_replenishment_l_english.yml`
  and the established population localization asset used by the military UI.
- Master record: `docs/AGOT_Alternate_World_Compatch_Documentation_Master.md`.

## Focused validation contract

Static/model checks must be extended rather than replaced:

- `test_aawc_stage3_buildings.py`: all ordinary military tiers 1-2 include every
  supported holding; tier 3 excludes tribal and has a direct innovation; holding
  ceilings and immediate `next_building` links are exact.
- `test_aawc_building_prerequisites.py` plus
  `audit_aawc_building_prerequisites.py --check`: no cycles, every dependency is
  satisfiable in the same holding/slot budget, and terrain/holding/innovation
  witnesses coexist.
- `test_aawc_innovation_gates.py`: every military tier 3 is gated; later gates
  are cumulative, attainable, era ordered, and do not narrow inherited `OR` routes.
- `test_aawc_stage6_building_audit.py` and
  `test_aawc_stage6_building_runtime.py`: first-class Recruit/Reserve/Active
  fields, signed tradeoffs, +10% neutral ceiling, matching-only specialist effects,
  and generated source parity.
- `test_aawc_stage6_military_pipeline.py`: each monthly rate is based on its
  stage cap, fractional carry survives low values, and caps use the intended
  population bases.
- `test_aawc_stage6_local_maa.py`, allocation-aging, casualty, and maintenance
  suites: 288-ID disposition closure, every human family reaches exact-slot
  staffing, discounts preserve integer/fractional accounting, and pseudo-regiments
  remain excluded.
- `test_aawc_stage3_presentation.py`: concise `Label: +/-X%` wording, no
  `percentage points`, and no young/older wording in building effects.

Live CK3 acceptance is mandatory after packaging: inspect one tribal tier-2 chain
before and after conversion to a castle; inspect a city ceiling and a castle tier-8
path; verify one terrain failure remains visible; verify a missing tier-3 innovation;
compare low-cap monthly fractional conversion across at least four pulses; station
one matching and one nonmatching MAA family and compare Active cost/conversion;
run one casualty/refill boundary; inspect concise building tooltips; review the
closed focused error log; then exit CK3 and confirm no `ck3.exe` remains.
