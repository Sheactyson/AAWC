"""Authored innovation schedules, consumed by the construction compiler.

Schedules are cumulative and explicitly cover every current catalogue chain.
Native cultural alternatives remain authoritative for the knowledge they are
designed to replace; authored gates add only independent thematic knowledge.
"""
from __future__ import annotations

AGRICULTURE = {
    'cereal_fields': 'Crop rotation improves staple fields; estate organization and milling support larger harvests.',
    'hill_farms': 'Rotation and estate coordination support progressively larger hillside agriculture.',
    'paddy_fields': 'Rotation and organized estates improve wet-field agriculture without imposing another region\'s rice innovation.',
    'terraced_farms': 'Rotation and coordinated estate works support increasingly engineered terraces.',
    'farm_estates': 'Basic farms precede formal manorial organization; later estates use mechanized processing.',
    'plantations': 'Plantation scale depends on crop management, estate organization and processing infrastructure.',
    'spice_plantation': 'Specialist spice cultivation scales through crop management and organized estate production.',
    'steppe_farms': 'Basic steppe cultivation precedes managed rotation and estate-scale production.',
    'urban_farms': 'Urban food production scales through crop management and coordinated agricultural estates.',
    'orchards': 'Managed crop cycles and estate organization support progressively larger fruit production.',
    'apiaries': 'Crop management supports forage; estate organization coordinates larger apiary operations.',
    'breweries': 'Crop management supplies grain; estate organization and milling support larger brewing operations.',
}

SCHEDULES = {
    'agriculture': [(2, 'innovation_crop_rotation'), (3, 'innovation_manorialism'),
                    (5, 'innovation_windmills'), (7, 'innovation_cranes')],
    'pastoral': [(2, 'innovation_crop_rotation'), (3, 'innovation_manorialism'),
                 (5, 'innovation_land_grants'), (7, 'innovation_cranes')],
    'storage': [(2, 'innovation_ledger'), (3, 'innovation_manorialism'),
                (5, 'innovation_guilds'), (7, 'innovation_cranes')],
    'mill': [(1, 'innovation_windmills'), (3, 'innovation_cranes')],
}

ASSIGNMENTS = {k: ('agriculture', v) for k, v in AGRICULTURE.items()}
ASSIGNMENTS.update({
    'pastures': ('pastoral', 'Managed fodder, estate organization and land grants support expanding grazing estates.'),
    'hillside_grazing': ('pastoral', 'Managed fodder, estate organization and land grants support expanding hill grazing.'),
    'stilted_granaries': ('storage', 'Stock records, estate collection and guild distribution enable progressively larger granaries.'),
    'watermills': ('mill', 'The effective innovation explicitly unlocks watermills; crane engineering enables larger mill works.'),
    'windmills': ('mill', 'Windmills explicitly enable this chain; crane engineering enables larger mill works.'),
})


# Ordinary schedules place the first organizational improvement in Bronze Age.
# Long chains then layer early/high/late knowledge at tiers 3/5/7. Short
# chains deliberately stop earlier; level count alone is not an era unlock.
SCHEDULES.update({
    'infantry': [(2, 'innovation_barracks'), (3, 'innovation_house_soldiers'), (5, 'innovation_plate_armor'), (7, 'innovation_standing_armies')],
    'archery': [(2, 'innovation_mustering_grounds'), (3, 'innovation_advanced_bowmaking'), (5, 'innovation_royal_armory'), (7, 'innovation_standing_armies')],
    'cavalry': [(2, 'innovation_mustering_grounds'), (3, 'innovation_horseshoes'), (5, 'innovation_arched_saddle'), (7, 'innovation_agot_professional_lances')],
    'heavy_cavalry': [(2, 'innovation_mustering_grounds'), (3, 'innovation_arched_saddle'), (5, 'innovation_plate_armor'), (7, 'innovation_agot_professional_lances')],
    'armor': [(2, 'innovation_quilted_armor'), (3, 'innovation_agot_mail'), (5, 'innovation_plate_armor'), (7, 'innovation_royal_armory')],
    'fortification': [(2, 'innovation_motte'), (3, 'innovation_battlements'), (5, 'innovation_hoardings'), (7, 'innovation_machicolations')],
    'commerce': [(2, 'innovation_currency_01'), (3, 'innovation_currency_02'), (5, 'innovation_currency_03'), (5, 'innovation_guilds'), (7, 'innovation_currency_04')],
    'extraction': [(2, 'innovation_ledger'), (3, 'innovation_manorialism'), (5, 'innovation_windmills'), (7, 'innovation_cranes')],
    'crafts': [(2, 'innovation_ledger'), (3, 'innovation_currency_02'), (5, 'innovation_guilds'), (7, 'innovation_cranes')],
    'civic': [(2, 'innovation_city_planning'), (2, 'innovation_development_01'), (3, 'innovation_development_02'), (5, 'innovation_development_03'), (7, 'innovation_development_04')],
    'administration': [(2, 'innovation_ledger'), (3, 'innovation_baliffs'), (5, 'innovation_divine_right'), (7, 'innovation_court_officials')],
    'learning': [(2, 'innovation_ledger'), (3, 'innovation_chronicle_writing'), (5, 'innovation_guilds'), (7, 'innovation_court_officials')],
    'religious': [(2, 'innovation_city_planning'), (3, 'innovation_chronicle_writing'), (5, 'innovation_divine_right'), (7, 'innovation_cranes')],
    'maritime': [(2, 'innovation_ledger'), (3, 'innovation_armilary_sphere'), (5, 'innovation_guilds'), (7, 'innovation_cranes')],
    'siege': [(2, 'innovation_agot_siege_01'), (3, 'innovation_catapult')],
    'duchy_military': [(1, 'innovation_burhs'), (2, 'innovation_plate_armor'), (3, 'innovation_royal_armory')],
    'duchy_civic': [(1, 'innovation_manorialism'), (2, 'innovation_guilds'), (3, 'innovation_cranes')],
    'duchy_court': [(1, 'innovation_royal_prerogative'), (2, 'innovation_divine_right'), (3, 'innovation_court_officials')],
    'duchy_cavalry': [(1, 'innovation_knighthood'), (2, 'innovation_plate_armor'), (3, 'innovation_agot_professional_lances')],
    'crossbow_workshop': [(1, 'innovation_advanced_bowmaking'), (5, 'innovation_royal_armory')],
    'firecraft': [(1, 'innovation_dragon_kiln'), (3, 'innovation_agot_mail'), (5, 'innovation_guilds'), (7, 'innovation_cranes')],
})

# Explicit membership prevents a new catalogue chain silently receiving an
# arbitrary fallback. Each rationale describes the technology's construction role.
GROUPS = {
    'infantry': ('barracks military_camps mustering_fields regimental_grounds war_camps warrior_lodges pirate_military pirate_troop oath_warriors_building slave_martial', 'Drill organization, household service, protective equipment and permanent armies support increasingly specialized troop facilities.'),
    'archery': ('archery_yards', 'Mustering and household organization precede advanced bow production and centralized armories.'),
    'cavalry': ('stables camel_farms horse_pastures', 'Organized mustering precedes improved hoof care, saddle equipment and professional mounted service; animal availability remains a separate local condition.'),
    'heavy_cavalry': ('cavalry_courses elephant_pens', 'Heavy mounted formations require advanced saddles, plate protection and professional mounted service; animal availability remains a separate local condition.'),
    'armor': ('smiths wind_furnace', 'Armor production advances from quilted equipment through mail and plate to centralized armory supply.'),
    'fortification': ('building_moat city_walls curtain_walls hill_forts idjang_forts outposts palisades pirate_fortification ramparts watchtowers', 'Earthwork fortification precedes battlements, timber defenses and advanced defensive masonry.'),
    'commerce': ('common_tradeport market_villages trade_guilds guild_halls caravanserai pirate_economic tax_assessor', 'Coinage supports basic exchange; improved money and guild organization sustain larger commercial institutions.'),
    'extraction': ('amber_collection gold_mines iron_island_mines ironwood logging_camps peat_quarries quarries silver_mines saltworks', 'Recorded output and estate management precede powered processing and heavy lifting for large extraction sites.'),
    'crafts': ('leatherworkers murex_farm', 'Stock accounting, monetized exchange, guild specialization and larger works scale craft production.'),
    'civic': ('hospices infirmaries public_baths public_squares sewers urban_tenements village_cottages longhouses tribe irrigation_estates qanats waterworks sacred_pool water_temples', 'Planned settlement and successive urban-development methods support larger housing, health and water infrastructure; basic local facilities need no innovation.'),
    'administration': ('capital_bureau pirate_control slave_camps slave_diplomacy slave_intrigue slave_stewardship', 'Record keeping and local officers precede centralized legal authority and professional court administration.'),
    'learning': ('monastic_schools scholars_quarters scriptorium examination_hall slave_learning', 'Written records and chronicles precede organized scholarly guilds and professional institutional administration.'),
    'religious': ('citadel_shrine godswood megalith great_megalith oath_faithful_building oath_poor_building temple_citadel tower_of_silence vihara_halls wantilan monument_works', 'Planning and written religious traditions support larger sacred institutions; advanced works add legal patronage and lifting engineering.'),
    'maritime': ('coastal_fisheries river_fisheries river_docks shipwrights kora_kora_yards lighthouse pirate_supply', 'Catch and cargo records precede celestial navigation, organized maritime trades and large dockside lifting works.'),
    'pastoral': ('hunting_grounds royal_forest', 'Managed land and estate organization sustain game reserves; land grants organize larger hunting domains.'),
    'agriculture': ('vineyard royal_garden glass_gardens', 'Crop management and estate organization sustain specialized cultivation; larger installations add processing and construction engineering.'),
    'siege': ('siege_works', 'Basic siege workshops precede organized siege equipment manufacture and catapult engineering.'),
    'duchy_military': ('archery_ranges blacksmiths military_academy duchy_military_college royal_armory march', 'Regional military institutions begin with fortified military organization, then add advanced armor supply and royal armory coordination.'),
    'duchy_civic': ('burial_site charnel_grounds duchy_agricultural_estates duchy_grand_harbor duchy_grand_hospital scholastic_guilds', 'These regional institutions begin at organized estate scale; guild coordination and crane engineering support later expansion.'),
    'duchy_court': ('duchy_civic_court duchy_royal_theatre leisure_palace', 'Royal authority enables regional court institutions; divine-right legitimacy and court officials support expansion.'),
    'duchy_cavalry': ('jousting_lists', 'Knightly tournament institutions require knighthood itself, then advanced protective armor and professional mounted service.'),
    'crossbow_workshop': ('workshops', 'This is the specialized advanced-bow workshop chain, not a generic artisan shop; bowmaking enables entry and royal supply enables later expansion.'),
    'firecraft': ('dragon_kiln powder_magazine', 'Regional dragon-kiln firecraft enables the specialist chain; metalworking, guild organization and cranes support larger installations.'),
}
for _schedule, (_members, _reason) in GROUPS.items():
    for _chain in _members.split():
        assert _chain not in ASSIGNMENTS, _chain
        ASSIGNMENTS[_chain] = (_schedule, _reason)
ENTRY_EXCEPTIONS = {'mill', 'duchy_military', 'duchy_civic', 'duchy_court', 'duchy_cavalry', 'crossbow_workshop', 'firecraft'}

# These innovations already sit inside an inherited culture-parameter route.
# Re-emitting them as an unconditional authored gate would make the alternative
# branch cosmetic: the player would still need the knowledge it was meant to
# replace.  Keep independent additions (for example House Soldiers or Plate
# Armor) while letting the inherited route own the listed knowledge.
NATIVE_ALTERNATIVE_INNOVATIONS = {
    'barracks': {'innovation_barracks', 'innovation_castle_baileys'},
    'military_camps': {'innovation_barracks', 'innovation_castle_baileys'},
    'smiths': {'innovation_royal_armory'},
    'city_walls': {'innovation_motte', 'innovation_battlements'},
    'curtain_walls': {'innovation_motte', 'innovation_battlements', 'innovation_hoardings', 'innovation_machicolations'},
    'hill_forts': {'innovation_motte', 'innovation_battlements', 'innovation_hoardings', 'innovation_machicolations'},
    'ramparts': {'innovation_motte', 'innovation_battlements', 'innovation_hoardings', 'innovation_machicolations'},
    'watchtowers': {'innovation_motte', 'innovation_battlements', 'innovation_hoardings', 'innovation_machicolations'},
    'common_tradeport': {'innovation_guilds'},
    'guild_halls': {'innovation_guilds'},
    'sacred_pool': {'innovation_city_planning'},
    'cereal_fields': {'innovation_crop_rotation', 'innovation_manorialism', 'innovation_windmills', 'innovation_cranes'},
    'paddy_fields': {'innovation_manorialism', 'innovation_cranes'},
    'watermills': {'innovation_windmills'},
    'windmills': {'innovation_windmills'},
}


def policy(chain, tier):
    short = chain.removeprefix('aawc_')
    if short not in ASSIGNMENTS:
        return None
    schedule, reason = ASSIGNMENTS[short]
    innovations = [innovation for first, innovation in SCHEDULES[schedule] if first <= tier]
    return {'innovations': innovations, 'rationale': reason,
            'inherited_alternative_innovations': sorted(NATIVE_ALTERNATIVE_INNOVATIONS.get(short, set()) & set(innovations)),
            'native_alternative': 'mpo_permafrost_building_trigger = yes' if short == 'war_camps' and tier >= 2 else '',
            'entry_exception': schedule in ENTRY_EXCEPTIONS,
            'no_gate_reason': '' if innovations else 'Basic local facilities predate the specialized organizational or engineering improvements required for expansion.'}


def emitted_innovations(row):
    """Return only authored knowledge that is not owned by a native alternative."""
    return [i for i in row['innovations'] if i not in row['inherited_alternative_innovations']]


def render(row):
    # Knowledge already governed by an inherited alternative must not also be
    # emitted unconditionally, or that alternative becomes unreachable.
    innovations = emitted_innovations(row)
    if not innovations:
        return ''
    gate = 'culture = { ' + ' '.join('has_innovation = ' + i for i in innovations) + ' }'
    if row['native_alternative']:
        return 'OR = { ' + row['native_alternative'] + ' ' + gate + ' }'
    return gate
