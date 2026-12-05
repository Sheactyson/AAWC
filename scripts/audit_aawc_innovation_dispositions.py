"""Maintained innovation eligibility and construction dispositions.

Eligibility follows effective potential/region definitions, not the presence of
an era flag alone. Regional research is attainable but never universal.
"""
import argparse
import json
import re
from pathlib import Path
from aawc_innovation_gates import ASSIGNMENTS, policy
from validate_aawc_reforging_stage1_cohort_engine import definition_body

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / 'catalogue/stage6/innovation_dispositions.json'
NO_GATE = {
 'innovation_agot_anti_dragon_fighting': 'Retain native scorpion defenses and workshop bonuses; anti-dragon specialization must not gate workshops used for ordinary bow production.',
 'innovation_agot_gavelkind': 'Succession-law discovery; inheritance does not enable a construction technique.',
 'innovation_agot_heraldry': 'Single-heir succession and courtly identity; no universal construction prerequisite.',
 'innovation_agot_sword_bound': 'Master-at-arms appointment and knightly students remain character/training unlocks; basic drill facilities must precede them.',
 'innovation_bannus': 'March/castellan contracts and levy reinforcement remain realm obligations, not construction techniques.',
 'innovation_casus_belli': 'De-jure war claims do not enable settlement construction.',
 'innovation_ermine_cloaks': 'Vassal-limit expansion concerns realm organization rather than local works.',
 'innovation_mangonel': 'Unlocks siege regiments; workshops can manufacture multiple siege types and need not be rebuilt for each troop unlock.',
 'innovation_noblesse_oblige': 'Vassal opinion and accolade glory are social benefits, not construction prerequisites.',
 'innovation_plenary_assemblies': 'Native tribe_02 unlock is the reachable Bronze-Age upgrade gate for the retained tribal main-holding line.',
 'innovation_sappers': 'Siege-phase speed is an operational battlefield technique, not a settlement construction license.',
 'innovation_scutage': 'Tax/service contracts remain a realm decision; local tax buildings need not require that contract.',
 'innovation_trebuchet': 'Unlocks siege regiments; existing workshops remain usable for different engines.',
 'innovation_rightful_ownership': 'Title creation and claims do not enable a local construction technique.',
}

def inventory():
    source = json.loads((ROOT / 'catalogue/stage6/innovation_source_inventory.json').read_text())['innovations']
    runtime = json.loads((ROOT / 'catalogue/stage3/runtime_metadata.json').read_text())['levels']
    result = {}
    for name, row in source.items():
        definition = row['definition']
        region = re.search(r'\bregion\s*=\s*(\w+)', definition)
        try:
            potential = definition_body(definition, 'potential')
        except ValueError:
            potential = ''
        cultural = bool(re.search(r'has_cultural_pillar|this\s*=\s*culture:', potential))
        if re.search(r'always\s*=\s*no', potential):
            eligibility = 'disabled'
            reason = 'Effective potential is always=no; patron display entry is not researchable.'
        elif re.search(r'has_innovation\s*=\s*' + re.escape(name) + r'\b', potential):
            eligibility = 'event_or_grant_only'
            reason = 'Potential requires already owning this innovation; not an ordinary research prerequisite.'
        elif name in {'innovation_desert_tactics', 'innovation_legionnaires', 'innovation_men_at_arms'}:
            eligibility = 'inert_legacy'
            reason = 'Empty legacy military definition: zero fascination weight and no unlock, parameter or modifier.'
        else:
            eligibility = 'regional_research' if region else 'culture_restricted_research' if cultural else 'ordinary_research'
            reason = ('Research region: ' + region.group(1) if region else 'Culture/heritage potential: ' + ' '.join(potential.split()) if cultural else 'No regional or self-ownership potential restriction in effective definition.')
        scheduled = sorted(c for c in ASSIGNMENTS if name in policy(c, 8)['innovations'])
        effective = sorted(r['id'] for r in runtime if re.search(r'has_innovation\s*=\s*' + re.escape(name) + r'\b', '\n'.join(r['gates'].values())))
        if scheduled:
            disposition = 'authored_gate'
            rationale = 'Thematic construction schedules: ' + ', '.join(scheduled)
        elif eligibility in {'disabled', 'event_or_grant_only', 'inert_legacy'}:
            disposition = 'no_gate'
            rationale = reason
        elif name in NO_GATE:
            disposition = 'native_unlock' if name == 'innovation_plenary_assemblies' else 'no_gate'
            rationale = NO_GATE[name]
        elif region or cultural:
            disposition = 'retained_regional_route' if effective else 'no_universal_gate'
            rationale = ('Retain local cultural/terrain alternatives and native bonuses; ' if effective else 'Retain native regional unit unlocks, parameters and modifiers; ') + 'requiring this region-specific knowledge for a universal building would exclude other cultures. Source definition records the exact benefits.'
        else:
            raise ValueError('Innovation lacks an authored disposition: ' + name)
        result[name] = dict(era=row['era'], eligibility=eligibility, eligibility_evidence=reason,
                            disposition=disposition, rationale=rationale, scheduled_chains=scheduled,
                            effective_catalogue_references=effective, source=row['source'],
                            source_sha256=row['source_sha256'])
    return {'schema_version': 1, 'scope': 'All effective innovations; native main-holding reachability is reconciled in the effective gate matrix.', 'innovations': result}

if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--check', action='store_true'); args = p.parse_args()
    data = inventory(); payload = (json.dumps(data, indent=2, sort_keys=True) + '\n').encode()
    if args.check:
        assert OUTPUT.read_bytes() == payload, 'stale innovation dispositions'
    else:
        OUTPUT.write_bytes(payload)
    from collections import Counter
    print(len(data['innovations']), 'dispositions;', dict(Counter(r['eligibility'] for r in data['innovations'].values())))
