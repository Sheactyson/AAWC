"""Holding-aware prerequisite proof over emitted gates (requires z3-solver==4.15.4.0).

This is a static construction-path model, not a simulation of CK3 or a map audit.
Local holding, terrain, government, innovations, exclusions, upgrade ancestors and
all prerequisite buildings share one solver state. Other location/identity/DLC
conditions are consistent symbolic inputs. County building counts are external
construction-time conditions, not requirements to already own the target building.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path
import z3
import generate_aawc_stage3_buildings as g
from test_aawc_cohort_bounded_arithmetic import parse
from audit_aawc_innovation_gates import MAIN_HOLDING_ROUTES

ROOT = g.ROOT
OUTPUT = ROOT / 'catalogue/stage6/building_prerequisite_matrix.json'
HOLDINGS = tuple(h for hs in g.HOLDING_TARGETS.values() for h in hs)
ERAS = ['culture_era_tribal', 'culture_era_early_medieval', 'culture_era_high_medieval', 'culture_era_late_medieval']


def positive_reads(nodes, negative=False):
    """Exclude anti-coexistence and county-count predicates from the local DAG."""
    found = set()
    for key, _, value in nodes:
        if key in ('NOT', 'NOR', 'NAND', 'limit', 'any_county_province'):
            continue
        if key in ('has_building', 'has_building_or_higher') and not negative:
            found.add(value)
        elif isinstance(value, list):
            found |= positive_reads(value, negative)
    return found


def assert_acyclic(graph):
    done, visiting = set(), set()
    def visit(node):
        if node in visiting:
            raise AssertionError('prerequisite cycle/self-dependency: ' + node)
        if node in done:
            return
        visiting.add(node)
        for child in graph.get(node, ()):
            visit(child)
        visiting.remove(node)
        done.add(node)
    for node in graph:
        visit(node)


class Model:
    def __init__(self, metadata, chains, holding, omit_authored=False, conditional_sites=False):
        self.holding, self.chains = holding, chains
        self.conditional_sites = conditional_sites
        self.solver = z3.Solver()
        self.era = z3.Int('era')
        self.terrain = z3.Int('terrain')
        self.terrain_ids = {}
        self.flags = {}
        self.levels = {c: z3.Int(c) for c in chains}
        self.refs = {}
        self.snap = json.loads((ROOT / 'catalogue/stage6/prerequisite_trigger_snapshot.json').read_text())
        inv = json.loads((ROOT / 'catalogue/stage6/innovation_source_inventory.json').read_text())['innovations']
        self.solver.add(self.era >= 0, self.era <= 3)
        for name, row in inv.items():
            atom = self.atom('culture', 'has_innovation', name)
            self.solver.add(z3.Implies(atom, self.era >= ERAS.index(row['era'])))
            if re.search(r'always\s*=\s*no', row['definition']):
                self.solver.add(z3.Not(atom))
        self.main = {}
        for bid, route in MAIN_HOLDING_ROUTES.items():
            prefix = bid.rsplit('_', 1)[0]
            self.main.setdefault(prefix, z3.Int('main_' + prefix))
            h = {'temple': 'church', 'tribe': 'tribal'}.get(prefix, prefix) + '_holding'
            self.solver.add(self.main[prefix] >= 0)
            if h != holding:
                self.solver.add(self.main[prefix] == 0)
            else:
                self.solver.add(self.main[prefix] >= 1)
            conditions = [self.atom('culture', 'has_innovation', i) for i in route['innovations']]
            if route['alternatives']:
                conditions.append(z3.Or(*[z3.And(*[self.atom('culture', 'has_innovation', i) for i in branch]) for branch in route['alternatives']]))
            self.solver.add(z3.Implies(self.main[prefix] >= route['tier'], z3.And(*conditions)))
        for prefix, var in self.main.items():
            self.solver.add(var <= max(r['tier'] for b, r in MAIN_HOLDING_ROUTES.items() if b.rsplit('_', 1)[0] == prefix))
        # AGOT monastery is retained upstream, not an AAWC custom annex.
        self.main['monastery'] = z3.Int('main_monastery')
        self.solver.add(self.main['monastery'] >= (1 if holding == 'monastery_holding' else 0),
                        self.main['monastery'] <= (4 if holding == 'monastery_holding' else 0))
        self.main['pirate_den'] = z3.Int('main_pirate_den')
        self.solver.add(self.main['pirate_den'] >= (1 if holding == 'pirate_den_holding' else 0), self.main['pirate_den'] <= (3 if holding == 'pirate_den_holding' else 0))
        for cid, chain in chains.items():
            self.solver.add(self.levels[cid] >= 0, self.levels[cid] <= len(chain['levels']))
            for level in chain['levels']:
                self.refs[level['id']] = (cid, level['tier'])
        # A duchy prerequisite cannot consume a second duchy slot.
        self.solver.add(z3.Sum(*[z3.If(self.levels[c] > 0, 1, 0) for c in chains if chains[c]['kind'] == 'duchy']) <= 1)
        # A compact settlement plan: at most three ordinary slots, plus its
        # one native duchy slot. Never certify a path requiring 27 coexisting chains.
        self.solver.add(z3.Sum(*[z3.If(self.levels[c] > 0, 1, 0) for c in chains if chains[c]['kind'] == 'regular']) <= 3)
        self.gates = {}
        for row in metadata:
            texts = dict(row['gates'])
            if omit_authored:
                for req in g.progression_requirements(row['chain'][5:], row['tier']):
                    texts['can_construct'] = texts['can_construct'].replace('\n' + req['text'], '')
            expr = z3.And(*[self.block(parse(text)) for text in texts.values()])
            self.gates[row['id']] = expr
            self.solver.add(z3.Implies(self.levels[row['chain']] >= row['tier'], expr))
        # Government identity flags are mutually exclusive; capability flags are not.
        ids = [v for (scope, key, value), v in self.flags.items() if key == 'government_has_flag' and value.startswith('government_is_')]
        if ids:
            self.solver.add(z3.PbLe([(v, 1) for v in ids], 1))

    def atom(self, scope, key, value):
        # Province culture and holder culture may differ in game. Using the same
        # culture is a stronger witness, not a fabricated cross-culture escape.
        if 'culture' in scope:
            scope = 'culture'
        if scope in ('scope:holder', 'county.holder'):
            scope = 'holder'
        token = (scope, key, str(value))
        return self.flags.setdefault(token, z3.Bool('|'.join(token)))

    def building(self, bid):
        if bid in self.refs:
            cid, tier = self.refs[bid]
            return self.levels[cid] >= tier
        match = re.fullmatch(r'(.+)_(\d+)', bid)
        if match and match[1] in self.main:
            return self.main[match[1]] >= int(match[2])
        # Suppressed legacy alternatives and unique site buildings cannot be used
        # as invented foundations for a freshly constructed ordinary settlement.
        return z3.BoolVal(False)

    def block(self, nodes, scope='province', mode='AND'):
        expressions, previous = [], z3.BoolVal(False)
        for key, op, value in nodes:
            if key in ('trigger_if', 'trigger_else_if'):
                limits = next(v for k, _, v in value if k == 'limit')
                cond = self.block(limits, scope)
                active = z3.And(z3.Not(previous), cond) if key == 'trigger_else_if' else cond
                expressions.append(z3.Implies(active, self.block([n for n in value if n[0] != 'limit'], scope)))
                previous = z3.Or(previous, cond) if key == 'trigger_else_if' else cond
            elif key == 'trigger_else':
                expressions.append(z3.Implies(z3.Not(previous), self.block(value, scope)))
            else:
                expressions.append(self.one(key, op, value, scope))
        if mode in ('OR', 'NOR'):
            result = z3.Or(*expressions)
        else:
            result = z3.And(*expressions)
        return z3.Not(result) if mode in ('NOT', 'NOR', 'NAND') else result

    def one(self, key, op, value, scope):
        if key in ('AND', 'OR', 'NOT', 'NOR', 'NAND'):
            return self.block(value, scope, key)
        if self.conditional_sites and key in NATIVE_SITE_BLOCKERS:
            return self.atom(scope, key, 'eligible_site')
        if key in self.snap:
            text = self.snap[key]['body']
            if isinstance(value, list):
                for param, _, arg in value:
                    text = text.replace('$' + param + '$', arg)
            result = self.block(parse(text), scope)
            return z3.Not(result) if value == 'no' else result
        if key in ('has_building', 'has_building_or_higher'):
            return self.building(value)
        if key == 'has_holding_type':
            return z3.BoolVal(self.holding == value)
        if key == 'always':
            return z3.BoolVal(value == 'yes')
        if key.isdigit():
            return z3.BoolVal({'=': int(key) == int(value), '>': int(key) > int(value)}[op])
        if key == 'terrain' or (key.startswith('agot_is_') and key.endswith('_terrain')):
            name = value if key == 'terrain' else key[8:-8]
            idx = self.terrain_ids.setdefault(name, len(self.terrain_ids))
            return self.terrain == idx
        if key in ('custom_tooltip', 'custom_description'):
            return self.block([n for n in value if n[0] not in ('text', 'subject', 'object')], scope)
        if key in ('any_county_province', 'county_has_province_with_terrain'):
            return self.atom(scope, 'county_count_condition', repr(value))
        if isinstance(value, list):
            assert key in ('culture', 'county', 'county.culture', 'county.faith', 'county.holder', 'county.holder.culture', 'scope:holder', 'scope:holder.culture', 'scope:holder.faith', 'scope:holder.liege', 'faith', 'capital_province'), key
            return self.block(value, key if key != 'faith' else scope + '.faith')
        if key == 'has_innovation':
            return self.atom('culture', key, value)
        if value in ('yes', 'no'):
            result = self.atom(scope, key, 'yes')
            return z3.Not(result) if value == 'no' else result
        return self.atom(scope, key if op in ('=', '?=') else key + op, value)

    def witness(self, bid, era=3):
        self.solver.push()
        cid, tier = self.refs[bid]
        self.solver.add(self.levels[cid] >= tier, self.era <= era)
        result = None
        if self.solver.check() == z3.sat:
            model = self.solver.model()
            result = {c: model.eval(v).as_long() for c, v in self.levels.items() if model.eval(v).as_long() > 0}
        self.solver.pop()
        return result


NATIVE_SITE_BLOCKERS = {
    'building_wind_furnace_requirement_terrain': 'AGOT 00_building_requirement_triggers.txt explicitly sets always = no, independently of prerequisites.',
}


def matrix():
    data = g.load_source(g.SOURCE)
    chains = {c['id']: c for c in data['chains']}
    artifacts = g.compile_buildings(data, g.load_source(g.CONSTRUCTION))
    metadata = json.loads(artifacts[g.METADATA])['levels']
    graph = {c: set() for c in chains}
    for row in metadata:
        for ref in positive_reads(parse('\n'.join(row['gates'].values()))):
            parent = ref.rsplit('_', 1)[0]
            if parent in graph:
                graph[row['chain']].add(parent)
    assert_acyclic(graph)
    rows = {r['id']: {'chain': r['chain'], 'tier': r['tier'], 'requirements': r['prerequisite_progression'],
                     'native_site_blocker': next((v for k,v in NATIVE_SITE_BLOCKERS.items() if k in '\n'.join(r['gates'].values())), None),
                     'rationale': rationale(r, chains[r['chain']]), 'holding_paths': {}} for r in metadata}
    for holding in HOLDINGS:
        model = Model(metadata, chains, holding, conditional_sites=True)
        print('Checking ' + holding, flush=True)
        for bid, row in rows.items():
            witness = model.witness(bid)
            if witness is not None:
                earliest = next(e for e in range(4) if model.witness(bid, e) is not None)
                row['holding_paths'][holding] = {'earliest_era': ERAS[earliest], 'buildings': witness}
    return {'schema_version': 1, 'model': 'Known native disabled-site predicates are conditional inputs, explicitly flagged per level. Same-holding symbolic construction with upgrade ancestors; external site/identity predicates are conditional inputs; no map or runtime certification',
            'source_sha256': hashlib.sha256(artifacts[g.BUILDINGS]).hexdigest(),
            'positive_graph': {k: sorted(v) for k, v in graph.items()}, 'levels': rows}


def rationale(row, chain):
    if row['prerequisite_progression']:
        return ' '.join(r['rationale'] for r in row['prerequisite_progression'])
    return (f"{chain['player']['name']} level {row['tier']} remains independent of added local chains: "
            + INDEPENDENT[row['chain'][5:]])


# Explicit review groups, expanded to one rationale for EVERY independent level.
INDEPENDENT = {}
def independent(names, reason):
    for name in names.split():
        assert name not in INDEPENDENT
        INDEPENDENT[name] = reason

independent('barracks military_camps war_camps outposts stables horse_pastures camel_farms elephant_pens',
            'Foundational troop organization, patrol or mount supply must be buildable before military specialization; retain native identity and land gates.')
independent('cereal_fields hill_farms paddy_fields terraced_farms steppe_farms pastures hillside_grazing orchards apiaries coastal_fisheries river_fisheries hunting_grounds saltworks',
            'Primary food and animal production starts from suitable land or water, not a processing building; improvements follow the retained innovation and holding schedule.')
independent('amber_collection gold_mines silver_mines iron_island_mines ironwood logging_camps peat_quarries quarries smiths',
            'Resource extraction or basic toolmaking is a supply foundation; deposits, terrain and identity remain the access authority.')
independent('waterworks qanats hospices public_squares monastic_schools scriptorium capital_bureau common_tradeport market_villages',
            'Basic civic, care, teaching, administrative, water or trade institution supplies downstream specializations; retain its native cultural/holding access.')
independent('village_cottages tribe temple_citadel longhouses',
            'Basic shelter or a main-holding annex must not depend on a specialist; it still requires its compatible retained holding.')
independent('building_moat curtain_walls city_walls hill_forts ramparts palisades',
            'Primary defenses are an independent settlement choice; native mutually exclusive fortification routes remain intact.')
independent('godswood megalith burial_site charnel_grounds tower_of_silence oath_faithful_building oath_poor_building oath_warriors_building citadel_shrine sacred_pool vihara_halls',
            'Faith and identity define this institution; requiring an unrelated local profession would impose an arbitrary additional gate.')
independent('pirate_control pirate_economic pirate_fortification pirate_military pirate_supply pirate_troop idjang_forts kora_kora_yards stilted_granaries wantilan water_temples slave_camps',
            'Retain a self-starting government-specific foundation rather than requiring institutions excluded by that government or holding.')
independent('watermills windmills',
            'Inherited cultural, forestry or hill-farm alternatives already supply meaningful entry paths; an unconditional prerequisite would invalidate those alternatives.')
independent('trade_guilds',
            'Preserve city OR developed Market Villages entry; Market Villages cannot be mandatory in a city.')
independent('vineyard',
            'Terrain and regional estate innovations define this specialist crop; requiring a different crop would arbitrarily restrict its suitable land.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    result = matrix()
    payload = (json.dumps(result, indent=2, sort_keys=True) + '\n').encode()
    if args.check:
        assert OUTPUT.read_bytes() == payload, 'stale prerequisite matrix'
    else:
        OUTPUT.write_bytes(payload)
    blocked = [bid for bid, row in result['levels'].items() if not row['holding_paths']]
    assert not blocked, 'unreachable prerequisite routes: ' + repr(blocked)
    print(f"{len(result['levels'])} levels; {len(result['positive_graph'])} acyclic chains; no-path levels: {blocked}")


if __name__ == '__main__':
    main()
