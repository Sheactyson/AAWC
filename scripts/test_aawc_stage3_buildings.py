"""Focused construction compiler and native-predicate fixture checks, not CK3 certification."""
import copy
import json
import re
import unittest
from collections import Counter

import generate_aawc_stage3_buildings as g
from generate_aawc_stage3_catalogue import ContractError
from test_aawc_cohort_bounded_arithmetic import parse
from validate_aawc_release import structural_error, top_level_definitions


def evaluate(nodes, fixture):
    """Only new-chain native subset; unknown operations fail, never default true."""
    def one(k,op,v):
        if k in ('AND','OR','NOT'):
            values=[one(*n) for n in v]
            return {'AND':all(values),'OR':any(values),'NOT':not all(values)}[k]
        if k in ('culture','county','county.holder','scope:holder.culture'): return evaluate(v,fixture)
        if k=='has_holding_type': return fixture['holding']==v
        if k=='building_requirement_castle_city_church':
            return fixture['holding'] in {'castle_holding','city_holding','church_holding'}
        if k=='building_requirement_tribal':
            tribal=fixture['holding']=='tribal_holding'
            return tribal if v=='yes' else not tribal
        if k=='has_building_or_higher': return v in fixture['buildings']
        if k=='has_innovation': return v in fixture['innovations']
        if k=='has_title': return fixture['duchy_owner']
        if k=='development_level':
            assert op=='>='
            return fixture['development']>=int(v)
        if k.startswith('agot_is_') and k.endswith('_terrain'): return fixture['terrain']==k[8:-8]
        if k=='is_coastal': return fixture['coast']==(v=='yes')
        if k=='is_riverside_province': return fixture['river']==(v=='yes')
        raise AssertionError(('unsupported fixture predicate',k,op,v))
    return all(one(*node) for node in nodes)


class Buildings(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=g.load_source(g.SOURCE);cls.contract=g.load_source(g.CONSTRUCTION)
        cls.artifacts=g.compile_buildings(cls.data,cls.contract)
        cls.script=cls.artifacts[g.BUILDINGS].decode('utf-8-sig')
        cls.parsed=parse(cls.script)
        cls.definitions={k:{key:val for key,_,val in body} for k,_,body in cls.parsed}
        cls.levels={l['id']:(c,l) for c in cls.data['chains'] for l in c['levels']}
        cls.metadata=json.loads(cls.artifacts[g.METADATA])['levels']
        cls.visibility=g.visibility_domains(cls.data)

    def test_all_definitions_unique_and_no_protected_ids(self):
        self.assertEqual(len(self.parsed),771)
        self.assertEqual(set(self.definitions),set(self.levels))
        counts=Counter(k for k,_,_ in self.parsed)
        self.assertEqual(set(counts.values()),{1})
        global_defs=top_level_definitions(g.MOD/'common/buildings')
        self.assertTrue(all(len(global_defs[bid])==1 for bid in self.levels))
        self.assertIsNone(structural_error(g.BUILDINGS))

    def test_all_costs_times_types_and_upgrade_topology(self):
        for bid,(chain,level) in self.levels.items():
            with self.subTest(bid=bid):
                actual=self.definitions[bid]
                self.assertEqual(float(actual['construction_time']),level['construction_days'])
                self.assertEqual({k:float(v) for k,_,v in actual['cost']},level['costs'])
                self.assertEqual(actual.get('next_building'),level['upgrades_to'])
                if chain['kind']=='duchy':
                    self.assertEqual(actual['type'],'duchy_capital')
                else:
                    self.assertNotIn('type',actual)
        self.assertNotIn('type = regular',self.script)

    def test_localization_and_signed_effects_cover_every_level(self):
        raw=self.artifacts[g.LOC].decode('utf-8-sig')
        keys=re.findall(r'^ (\w+):0 ',raw,re.M)
        self.assertEqual(len(keys),len(set(keys)))
        localized={m[0]:json.loads(m[1]) for m in re.findall(r'^ (\w+):0 (.*)$',raw,re.M)}
        self.assertEqual(len(keys),771*3+131*2+1)
        for bid,(chain,level) in self.levels.items():
            for field in ('name_key','description_key','effect_description_key'):
                self.assertTrue(localized[level['player'][field]])
            effect=localized[level['player']['effect_description_key']]
            for dimension,value in level['conditions'].items():
                if value:
                    icon,label=g.DIMENSION_PRESENTATION[dimension]
                    self.assertIn(f'{icon} {g.signed_value(value)} {label}',effect)
            self.assertIn(
                f'{g.DIMENSION_PRESENTATION["space_percent"][0]} '
                f'{g.signed_value(level["capacity"]["space_percent"], "%")} Settlement Space',
                effect,
            )
            self.assertEqual(self.definitions[bid]['effect_desc'],level['player']['effect_description_key'])
            self.assertEqual(
                self.definitions[bid]['county_modifier'],
                [('development_growth_factor','=','0')],
            )

    def test_godswood_doctrine_requirement_has_a_generated_name(self):
        raw = self.artifacts[g.LOC].decode('utf-8-sig')
        self.assertEqual(raw.count(' can_build_weirwood_groves_name:0 '), 1)
        self.assertIn(
            ' can_build_weirwood_groves_name:0 "Permission to Build Weirwood Groves"',
            raw,
        )
        for tier in range(1, 9):
            definition = self.definitions[f'aawc_godswood_{tier:02}']
            self.assertIn(
                ('faith', '=', [('has_doctrine_parameter', '=', 'can_build_weirwood_groves')]),
                definition['can_construct'],
            )

    def test_native_roles_and_ai_all_levels_no_stage6_or_stage7_outputs(self):
        allowed={'construction_time','cost','type','type_icon','show_disabled',*g.GATE_KEYS,'next_building','county_modifier','effect_desc','ai_value'}
        self.assertEqual({r['id'] for r in self.metadata},set(self.levels))
        for r in self.metadata:
            actual=self.definitions[r['id']]
            self.assertLessEqual(set(actual),allowed)
            self.assertEqual(r['native_role'],self.levels[r['id']][1]['native_role'])
            self.assertEqual(r['native_role']['status'],'deferred')
            self.assertGreater(r['ai_value'],0)
            self.assertEqual(actual['ai_value'],[('base','=',str(r['ai_value']))])

    def test_all_direct_references_close_and_era_schedule_applies(self):
        symbols=self.contract['symbols']
        for r in self.metadata:
            text='\n'.join(r['gates'].values())
            self.assertFalse(g.gate_keys(text)-g.NATIVE_GATE_KEYS-set(symbols['scripted_triggers']))
            self.assertFalse(set(re.findall(r'has_building(?:_or_higher)?\s*=\s*(\w+)',text))-set(symbols['buildings'])-set(self.levels))
            if r['era_innovation']:self.assertIn('has_innovation = '+r['era_innovation'],text)

    def test_construction_potential_is_only_the_reviewed_holding_domain(self):
        self.assertNotIn('aawc_population_valid_settlement_for_cohort_trigger',self.script)
        for bid in self.levels:
            potential=self.definitions[bid]['can_construct_potential']
            text=' '.join(str(part) for part in potential)
            for holding in g.SUPPORTED_HOLDINGS:
                with self.subTest(bid=bid,holding=holding):
                    self.assertEqual(holding in text,holding in self.visibility[bid])
            self.assertNotIn('nomad_holding',text)
            self.assertNotIn('herder_holding',text)
            if len(self.visibility[bid]) > 1:
                self.assertEqual([node[0] for node in potential],['OR'])
                self.assertEqual({node[0] for node in potential[0][2]},{'has_holding_type'})
            else:
                self.assertEqual([node[0] for node in potential],['has_holding_type'])

    def test_only_regular_roots_are_registered_for_ordinary_building_slots(self):
        regular_roots=sorted(c['levels'][0]['id'] for c in self.data['chains'] if c['kind']=='regular')
        duchy_roots=sorted(c['levels'][0]['id'] for c in self.data['chains'] if c['kind']=='duchy')
        self.assertEqual(len(regular_roots),99)
        self.assertEqual(len(duchy_roots),32)
        nonroots={level['id'] for c in self.data['chains'] for level in c['levels'][1:]}
        for path,holdings in g.HOLDING_TARGETS.items():
            emitted=self.artifacts[path].decode('utf-8-sig')
            self.assertEqual(emitted.count(g.HOLDING_MARKER_START),len(holdings))
            self.assertEqual(emitted.count(g.HOLDING_MARKER_END),len(holdings))
            for holding in holdings:
                registered,_=g.holding_buildings(emitted,holding)
                with self.subTest(path=path.name,holding=holding):
                    expected={root for root in regular_roots if holding in self.visibility[root]}
                    self.assertTrue(expected<=set(registered))
                    self.assertFalse((set(regular_roots)-expected) & set(registered))
                    self.assertFalse(set(duchy_roots) & set(registered))
                    self.assertFalse(nonroots & set(registered))
                    for root in expected:self.assertEqual(registered.count(root),1)
        self.assertNotIn('palisades_01',g.holding_buildings(self.artifacts[g.STANDARD_HOLDINGS].decode('utf-8-sig'),'tribal_holding')[0])
        self.assertNotIn('agot_pirate_control_01',g.holding_buildings(self.artifacts[g.REGIONAL_HOLDINGS].decode('utf-8-sig'),'pirate_den_holding')[0])

    def test_duchy_chains_retain_native_special_slot_type_and_ownership_gates(self):
        duchy_chains=[c for c in self.data['chains'] if c['kind']=='duchy']
        self.assertEqual(len(duchy_chains),32)
        for chain in duchy_chains:
            for level in chain['levels']:
                definition=self.definitions[level['id']]
                with self.subTest(bid=level['id']):
                    self.assertEqual(definition['type'],'duchy_capital')
                    ownership=('county.holder','=',[('has_title','=','prev.duchy')])
                    self.assertIn(ownership,definition['can_construct'])
                    self.assertIn(ownership,definition['is_enabled'])

    def test_no_aawc_special_or_duchy_definition_is_in_an_ordinary_allow_list(self):
        special_types={}
        for path in (g.MOD/'common/buildings').glob('*.txt'):
            text=path.read_text(encoding='utf-8-sig')
            for match in re.finditer(r'(?m)^(\w+)\s*=\s*\{',text):
                opening=text.find('{',match.start())
                body=text[opening+1:g.matching_brace(text,opening)]
                building_type=re.search(r'(?m)^\s*type\s*=\s*(duchy_capital|special)\s*$',body)
                if building_type:
                    special_types[match.group(1)]=building_type.group(1)
        self.assertTrue(special_types)
        self.assertIn('duchy_capital',set(special_types.values()))
        self.assertIn('special',set(special_types.values()))
        for path,holdings in g.HOLDING_TARGETS.items():
            emitted=self.artifacts[path].decode('utf-8-sig')
            for holding in holdings:
                registered,_=g.holding_buildings(emitted,holding)
                with self.subTest(path=path.name,holding=holding):
                    self.assertFalse(set(special_types) & set(registered))

    def test_new_chain_positive_and_negative_holding_fixtures_every_tier(self):
        seen=set()
        for c in self.data['chains']:
            if c['lineage']['status']!='new':continue
            name=c['id'].removeprefix('aawc_');seen.add(name)
            fixture={'holding':'castle_holding','development':20,'terrain':'plains','coast':True,'river':True,'duchy_owner':True,
                     'buildings':set(self.levels)|{'city_02','castle_02'},'innovations':set(self.contract['symbols']['culture/innovations'])}
            if name in ('irrigation_estates','saltworks'):fixture['terrain']='drylands'
            if name=='terraced_farms':fixture['terrain']='hills'
            if name in ('trade_guilds','urban_tenements'):fixture['holding']='city_holding'
            for level in c['levels']:
                fixture['holding']=self.visibility[level['id']][0]
                gates=self.definitions[level['id']]
                with self.subTest(bid=level['id']):
                    for key in g.GATE_KEYS:
                        if key in gates:self.assertTrue(evaluate(gates[key],fixture),(name,key))
                    bad={**fixture,'holding':'ruins_holding'}
                    self.assertFalse(evaluate(gates['can_construct_potential'],bad))
        self.assertEqual(seen,set(g.NEW))

    def test_specific_ecology_institutions_and_ownership_reject_invalid_fixtures(self):
        fixture={'holding':'castle_holding','development':20,'terrain':'plains','coast':True,'river':True,'duchy_owner':True,
                 'buildings':set(self.levels)|{'castle_02'},'innovations':set(self.contract['symbols']['culture/innovations'])}
        cases=[('coastal_fisheries','can_construct_showing_failures_only',{'coast':False}),
               ('river_docks','can_construct_showing_failures_only',{'river':False}),
               ('river_fisheries','can_construct_showing_failures_only',{'river':False}),
               ('shipwrights','can_construct_showing_failures_only',{'river':False,'coast':False}),
               ('sewers','can_construct',{'development':9}),
               ('sewers','can_construct',{'buildings':set()}),
               ('public_baths','can_construct',{'river':False,'buildings':set()}),
               ('cavalry_courses','can_construct',{'buildings':set()}),
               ('scholars_quarters','can_construct',{'buildings':set()}),
               ('duchy_grand_hospital','can_construct',{'buildings':set()}),
               ('duchy_civic_court','can_construct',{'duchy_owner':False}),
               ('mustering_fields','can_construct',{'terrain':'mountains'}),
               ('terraced_farms','can_construct_showing_failures_only',{'terrain':'desert'})]
        for name,key,delta in cases:
            with self.subTest(name=name,delta=delta):
                self.assertFalse(evaluate(self.definitions['aawc_'+name+'_01'][key],{**fixture,**delta}))

    def test_heritage_restrictions_and_exceptions_remain_explicit(self):
        for name,token in [('gold_mines','agot_province_gold_veins'),('amber_collection','agot_province_amber_deposits'),
                           ('godswood','can_build_weirwood_groves'),('dragon_kiln','unlock_dragon_kiln_buildings'),
                           ('tribe','tribal_holding'),('temple_citadel','government_is_mandala'),('pirate_control','pirate_den_01')]:
            for r in self.metadata:
                if r['chain']=='aawc_'+name:self.assertIn(token,'\n'.join(r['gates'].values()))

    def test_powder_magazine_permits_firecraft_cultures_and_rejects_others(self):
        powder = [r for r in self.metadata if r['chain']=='aawc_powder_magazine']
        self.assertEqual(len(powder), 8)
        fixture={'holding':'castle_holding','development':20,'terrain':'plains','coast':True,'river':True,'duchy_owner':True,
                 'buildings':set(self.levels)|{'castle_02'},'innovations':set(self.contract['symbols']['culture/innovations'])}
        self.assertIn('innovation_dragon_kiln',fixture['innovations'])
        for row in powder:
            gates = '\n'.join(row['gates'].values())
            visible_failures=self.definitions[row['id']]['can_construct_showing_failures_only']
            with self.subTest(bid=row['id']):
                self.assertNotIn('unlock_powder_magazines', gates)
                self.assertIn('has_innovation = innovation_dragon_kiln', gates)
                self.assertIn('building_requirement_castle_city_church', gates)
                self.assertTrue(evaluate(visible_failures,fixture))
                self.assertFalse(evaluate(visible_failures,{**fixture,'innovations':fixture['innovations']-{'innovation_dragon_kiln'}}))
                if row['era_innovation'] is not None:
                    self.assertIn('has_innovation = '+row['era_innovation'], gates)

    def test_tribal_war_camps_preserve_reachable_native_upgrade_gate(self):
        rows = {row['id']: row for row in self.metadata}
        entry = rows['aawc_war_camps_01']['gates']
        upgrade = rows['aawc_war_camps_02']['gates']
        self.assertNotIn('has_innovation', '\n'.join(entry.values()))
        self.assertIn('has_building_or_higher = tribe_01', entry['can_construct_showing_failures_only'])
        self.assertEqual(entry['is_enabled'], 'building_requirement_tribal = yes')
        self.assertEqual(rows['aawc_war_camps_02']['era_innovation'], 'innovation_barracks')
        self.assertTrue(upgrade['can_construct_showing_failures_only'].endswith(
            'OR = { mpo_permafrost_building_trigger = yes culture = { has_innovation = innovation_barracks } }'))
        self.assertNotIn('innovation_manorialism', '\n'.join(upgrade.values()))
        self.assertIn('innovation_barracks', upgrade['can_construct_showing_failures_only'])
        self.assertIn('mpo_permafrost_building_trigger', upgrade['can_construct_showing_failures_only'])
        self.assertIn('building_requirement_tribal = no', rows['aawc_barracks_01']['gates']['can_construct_showing_failures_only'])
        self.assertIsNone(rows['aawc_barracks_02']['era_innovation'])
        barracks_upgrade = rows['aawc_barracks_02']['gates']['can_construct_showing_failures_only']
        self.assertIn('has_cultural_parameter = next_level_barracks', barracks_upgrade)
        self.assertIn('has_innovation = innovation_barracks', barracks_upgrade)

    def test_visibility_distinguishes_holding_identity_from_visible_local_failures(self):
        rows={row['id']:row for row in self.metadata}
        representative={
            'aawc_barracks_01': {'castle_holding','church_holding','city_holding','monastery_holding','pirate_den_holding','temple_citadel_holding'},
            'aawc_war_camps_01': {'tribal_holding'},
            'aawc_city_walls_01': {'city_holding'},
            'aawc_pirate_control_01': {'pirate_den_holding'},
            'aawc_tribe_01': {'tribal_holding'},
        }
        for bid,expected in representative.items():
            with self.subTest(bid=bid):
                self.assertEqual(set(rows[bid]['visibility_holdings']),expected)

        terrain=self.definitions['aawc_terraced_farms_01']
        self.assertNotIn('terrain',str(terrain['can_construct_potential']))
        self.assertIn('agot_is_hills_terrain',str(terrain['can_construct_showing_failures_only']))

        innovation=self.definitions['aawc_wind_furnace_02']
        self.assertNotIn('innovation',str(innovation['can_construct_potential']))
        self.assertIn('innovation_quilted_armor',str(innovation['can_construct_showing_failures_only']))
        self.assertIn('aawc_smiths_01',str(innovation['can_construct']))

    def test_wind_furnace_and_spice_plantation_site_gates_are_audited(self):
        for tier in range(1,9):
            wind=self.definitions[f'aawc_wind_furnace_{tier:02}']
            spice=self.definitions[f'aawc_spice_plantation_{tier:02}']
            with self.subTest(chain='wind_furnace',tier=tier):
                self.assertNotIn('building_wind_furnace_requirement_terrain',str(wind['can_construct_potential']))
                self.assertIn('building_wind_furnace_requirement_terrain',str(wind['can_construct_showing_failures_only']))
            with self.subTest(chain='spice_plantation',tier=tier):
                failures=str(spice['can_construct_showing_failures_only'])
                self.assertNotIn('building_spice_plantation_requirement_terrain',failures)
                self.assertIn('is_county_capital',failures)
                self.assertIn('agot_is_jungle_terrain',failures)
                self.assertIn('agot_is_farmlands_terrain',failures)
                self.assertIn('agot_is_plains_terrain',failures)
                self.assertIn('terraced_hills',failures)

    def test_deterministic_pure_generation_and_committed_artifact_parity(self):
        before=copy.deepcopy(self.contract)
        self.assertEqual(self.artifacts,g.compile_buildings(self.data,self.contract))
        self.assertEqual(before,self.contract)
        self.assertTrue(self.artifacts[g.BUILDINGS].startswith(b'\xef\xbb\xbf'))
        for path,payload in self.artifacts.items():self.assertEqual(path.read_bytes(),payload)

    def test_fail_closed_missing_extra_malformed_or_unknown_gates(self):
        bid='aawc_amber_collection_01';cid='aawc_amber_collection'
        mutations=[lambda c:c['chains'].pop(cid),
                   lambda c:c['chains'][cid]['levels'].pop(bid),
                   lambda c:c['chains'][cid]['levels'][bid]['gates'].update(can_construct='always = no'),
                   lambda c:c['chains'][cid]['levels'][bid]['gates'].update(can_construct='unknown_trigger = yes'),
                   lambda c:c['chains'][cid]['levels'][bid]['gates'].update(can_construct='has_building = nonexistent_building'),
                   lambda c:c['chains'][cid]['levels'][bid]['gates'].update(can_construct='culture = { has_innovation = nonexistent_innovation }'),
                   lambda c:c['chains'][cid]['levels'][bid]['gates'].update(can_construct='{'),
                   lambda c:c['chains'][cid]['levels'][bid]['provenance'].update(sha256='invalid'),
                   lambda c:c['chains'][cid].update(catalogue_geography='silently changed')]
        for mutate in mutations:
            contract=copy.deepcopy(self.contract);mutate(contract)
            with self.assertRaises(ContractError):g.compile_buildings(self.data,contract)

if __name__=='__main__':unittest.main()
