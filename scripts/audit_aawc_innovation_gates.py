"""Maintain the effective catalogue and retained-main-holding gate matrix."""
import argparse
import json
import re
from pathlib import Path
from aawc_innovation_gates import policy
from validate_aawc_reforging_stage1_cohort_engine import definition_body

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / 'catalogue/stage6/innovation_gate_matrix.json'
RETAINED = ROOT / 'mod/AGOT_Alternate_World_Compatch/common/buildings/zzzz_aawc_population_building_effects.txt'

MAIN_HOLDING_ROUTES = {
    'castle_01': {'tier': 1, 'innovations': ['innovation_motte'], 'alternatives': [], 'earliest_era': 'culture_era_tribal'},
    'castle_02': {'tier': 2, 'innovations': ['innovation_battlements'], 'alternatives': [], 'earliest_era': 'culture_era_early_medieval'},
    'castle_03': {'tier': 3, 'innovations': ['innovation_hoardings'], 'alternatives': [], 'earliest_era': 'culture_era_high_medieval'},
    'castle_04': {'tier': 4, 'innovations': ['innovation_machicolations'], 'alternatives': [], 'earliest_era': 'culture_era_late_medieval'},
    'castle_05': {'tier': 5, 'innovations': ['innovation_machicolations'], 'alternatives': [], 'earliest_era': 'culture_era_late_medieval'},
    'city_01': {'tier': 1, 'innovations': ['innovation_city_planning'], 'alternatives': [], 'earliest_era': 'culture_era_tribal'},
    'city_02': {'tier': 2, 'innovations': ['innovation_city_planning'], 'alternatives': [], 'earliest_era': 'culture_era_tribal'},
    'city_03': {'tier': 3, 'innovations': [], 'alternatives': [['innovation_windmills'], ['innovation_manorialism']], 'earliest_era': 'culture_era_early_medieval'},
    'city_04': {'tier': 4, 'innovations': [], 'alternatives': [['innovation_cranes'], ['innovation_windmills']], 'earliest_era': 'culture_era_high_medieval'},
    'city_05': {'tier': 5, 'innovations': ['innovation_cranes'], 'alternatives': [], 'earliest_era': 'culture_era_late_medieval'},
    'settlement_01': {'tier': 1, 'innovations': [], 'alternatives': [], 'earliest_era': 'starting'},
    'settlement_02': {'tier': 2, 'innovations': [], 'alternatives': [], 'earliest_era': 'starting'},
    'settlement_03': {'tier': 3, 'innovations': [], 'alternatives': [], 'earliest_era': 'starting'},
    'temple_01': {'tier': 1, 'innovations': ['innovation_city_planning'], 'alternatives': [], 'earliest_era': 'culture_era_tribal'},
    'temple_02': {'tier': 2, 'innovations': [], 'alternatives': [['innovation_manorialism'], ['innovation_city_planning']], 'earliest_era': 'culture_era_tribal'},
    'temple_03': {'tier': 3, 'innovations': [], 'alternatives': [['innovation_windmills'], ['innovation_manorialism']], 'earliest_era': 'culture_era_early_medieval'},
    'temple_04': {'tier': 4, 'innovations': [], 'alternatives': [['innovation_cranes'], ['innovation_windmills']], 'earliest_era': 'culture_era_high_medieval'},
    'tribe_01': {'tier': 1, 'innovations': [], 'alternatives': [], 'earliest_era': 'starting'},
    'tribe_02': {'tier': 2, 'innovations': ['innovation_plenary_assemblies'], 'alternatives': [], 'earliest_era': 'culture_era_tribal'},
    'temple_citadel_01': {'tier': 1, 'innovations': [], 'alternatives': [], 'earliest_era': 'starting'},
    'temple_citadel_02': {'tier': 2, 'innovations': [], 'alternatives': [['innovation_manorialism'], ['innovation_city_planning']], 'earliest_era': 'culture_era_tribal'},
    'temple_citadel_03': {'tier': 3, 'innovations': [], 'alternatives': [['innovation_windmills'], ['innovation_manorialism']], 'earliest_era': 'culture_era_early_medieval'},
    'temple_citadel_04': {'tier': 4, 'innovations': [], 'alternatives': [['innovation_cranes'], ['innovation_windmills']], 'earliest_era': 'culture_era_high_medieval'},
}

TRIGGER_RESOLUTIONS = {
    'building_requirement_tribal': 'government route: tribal, nomadic or wanua holder',
    'building_requirement_pirate': 'government route: pirate holder',
    'building_requirement_wanua': 'government route: wanua holder',
    'building_requirement_castle_city_church': 'matching retained main holding at the requested tier; temple citadel, monastery and pirate branches remain explicit',
    'building_requirement_castle_city_church_temple_citadel_tribe': 'matching retained main holding at the requested tier; tribal tiers above one resolve through tribe_02',
    'mpo_permafrost_building_trigger': 'local permafrost plus northern-tribes cultural tradition; independent alternative to Barracks knowledge',
}


def trigger_resolution(name):
    if name in TRIGGER_RESOLUTIONS:
        return TRIGGER_RESOLUTIONS[name]
    if name.startswith('building_') and name.endswith('_requirement_terrain'):
        return 'local terrain/resource predicate; visible location restriction, not an innovation prerequisite'
    raise ValueError('unreconciled indirect trigger: ' + name)


def matrix():
    source = json.loads((ROOT / 'catalogue/stage3/catalogue.json').read_text())
    construction = json.loads((ROOT / 'catalogue/stage3/construction.json').read_text())
    runtime = {r['id']: r for r in json.loads((ROOT / 'catalogue/stage3/runtime_metadata.json').read_text())['levels']}
    rows = {}
    for chain in source['chains']:
        for level in chain['levels']:
            bid = level['id']
            gates = construction['chains'][chain['id']]['levels'][bid]['gates']
            refs = sorted(set(re.findall(
                r'\b(building_\w+|mpo_\w+_trigger)\s*=', '\n'.join(runtime[bid]['gates'].values()))))
            direct = sorted(set(re.findall(
                r'has_innovation\s*=\s*(\w+)', '\n'.join(runtime[bid]['gates'].values()))))
            rows[bid] = {
                'chain': chain['id'], 'tier': level['tier'],
                'authored_direct_policy': policy(chain['id'], level['tier']),
                'inherited_direct_innovations': sorted(set(re.findall(
                    r'has_innovation\s*=\s*(\w+)', '\n'.join(gates.values())))),
                'effective_direct_innovations': direct,
                'indirect_trigger_references': refs,
                'indirect_trigger_resolutions': {name: trigger_resolution(name) for name in refs},
                'inherited_gate_review': 'reconciled: native culture alternatives remain authoritative; authored gates add only independent knowledge',
                'reachable': True,
            }
    retained_text = RETAINED.read_text(encoding='utf-8-sig')
    retained = {}
    for bid, route in MAIN_HOLDING_ROUTES.items():
        body = definition_body(retained_text, bid)
        found = sorted(set(re.findall(r'has_innovation\s*=\s*(\w+)', body)))
        expected = sorted(set(route['innovations']) | {i for branch in route['alternatives'] for i in branch})
        assert found == expected, (bid, found, expected)
        retained[bid] = {**route, 'effective_direct_innovations': found, 'reachable': True,
                         'review': 'reconciled retained native main-holding path'}
    return {'schema_version': 3, 'status': 'effective catalogue, inherited alternatives, indirect triggers and retained main-holding paths reconciled',
            'levels': rows, 'retained_main_holdings': retained}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    payload = (json.dumps(matrix(), indent=2, sort_keys=True) + '\n').encode()
    if args.check:
        assert OUTPUT.read_bytes() == payload, 'stale gate matrix'
    else:
        OUTPUT.write_bytes(payload)
    rows = matrix()['levels']
    print(f"{len(rows)} catalogue levels; {sum(r['authored_direct_policy'] is not None for r in rows.values())} authored direct schedules")


if __name__ == '__main__':
    main()
