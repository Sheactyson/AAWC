"""Targeted checks of authored and effective innovation-gate paths."""
import json
import unittest
from aawc_innovation_gates import ASSIGNMENTS, NATIVE_ALTERNATIVE_INNOVATIONS, policy, render
from audit_aawc_innovation_gates import MAIN_HOLDING_ROUTES, ROOT, matrix
from generate_aawc_stage3_buildings import validate_gate_syntax


class InnovationGateTests(unittest.TestCase):
    def test_current_catalogue_coverage(self):
        source = json.loads((ROOT / 'catalogue/stage3/catalogue.json').read_text())
        levels = {l['id'] for c in source['chains'] for l in c['levels']}
        self.assertEqual(levels, set(matrix()['levels']))
        self.assertEqual(set(ASSIGNMENTS), {c['id'][5:] for c in source['chains']})

    def test_direct_era_order_entry_and_bronze_second_tier(self):
        innovations = json.loads((ROOT / 'catalogue/stage6/innovation_source_inventory.json').read_text())['innovations']
        eras = ['culture_era_tribal', 'culture_era_early_medieval', 'culture_era_high_medieval', 'culture_era_late_medieval']
        for chain in ASSIGNMENTS:
            previous = set()
            for tier in range(1, 9):
                row = policy(chain, tier)
                ranks = [eras.index(innovations[i]['era']) for i in row['innovations']]
                self.assertEqual(ranks, sorted(ranks), (chain, tier))
                self.assertLessEqual(previous, set(row['innovations']))
                self.assertTrue(row['rationale'])
                if tier == 1 and not row['entry_exception']:
                    self.assertEqual([], ranks)
                    self.assertTrue(row['no_gate_reason'])
                if tier == 2 and not row['entry_exception']:
                    self.assertTrue(all(r == 0 for r in ranks), chain)
                validate_gate_syntax(render(row))
                previous = set(row['innovations'])

    def test_representative_thematic_boundaries(self):
        self.assertEqual(['innovation_crop_rotation'], policy('cereal_fields', 2)['innovations'])
        self.assertIn('innovation_manorialism', policy('cereal_fields', 3)['innovations'])
        self.assertNotIn('innovation_windmills', policy('pastures', 5)['innovations'])
        self.assertIn('innovation_land_grants', policy('pastures', 5)['innovations'])
        self.assertEqual(['innovation_ledger'], policy('stilted_granaries', 2)['innovations'])
        self.assertTrue(policy('watermills', 1)['entry_exception'])

    def test_all_direct_schedules_are_authored(self):
        for bid, row in matrix()['levels'].items():
            self.assertIsNotNone(row['authored_direct_policy'], bid)
            self.assertIn('reconciled', row['inherited_gate_review'])
            self.assertTrue(row['reachable'])
            self.assertEqual(set(row['indirect_trigger_references']), set(row['indirect_trigger_resolutions']))
        self.assertIsNone(policy('unknown_future_chain', 1))

    def test_new_thematic_boundaries(self):
        self.assertEqual(['innovation_barracks'], policy('barracks', 2)['innovations'])
        self.assertIn('innovation_agot_mail', policy('smiths', 3)['innovations'])
        self.assertIn('innovation_battlements', policy('curtain_walls', 3)['innovations'])
        self.assertIn('innovation_armilary_sphere', policy('shipwrights', 3)['innovations'])
        self.assertIn('innovation_guilds', policy('trade_guilds', 5)['innovations'])
        self.assertEqual(['innovation_city_planning', 'innovation_development_01'], policy('hospices', 2)['innovations'])
        self.assertEqual(['innovation_agot_siege_01'], policy('siege_works', 2)['innovations'])
        self.assertTrue(policy('jousting_lists', 1)['entry_exception'])
        self.assertEqual(['innovation_knighthood'], policy('jousting_lists', 1)['innovations'])

    def test_compiler_consumes_every_schedule(self):
        data = json.loads((ROOT / 'catalogue/stage3/runtime_metadata.json').read_text())
        for row in data['levels']:
            expected = render(policy(row['chain'], row['tier']))
            if expected:
                self.assertIn(expected, row['gates']['can_construct_showing_failures_only'], row['id'])

    def test_mill_cultural_routes_are_not_overridden(self):
        data = json.loads((ROOT / 'catalogue/stage3/runtime_metadata.json').read_text())
        for row in data['levels']:
            if row['chain'] not in {'aawc_watermills', 'aawc_windmills'}:
                continue
            # The original can_construct OR is the authority for entry.
            self.assertIn('has_cultural_parameter = next_level_w_mills', row['gates']['can_construct'])
            self.assertIn('has_innovation = innovation_manorialism', row['gates']['can_construct'])
            self.assertNotIn('has_innovation = innovation_windmills', row['gates']['can_construct_showing_failures_only'])
            if row['tier'] >= 3:
                self.assertIn('has_innovation = innovation_cranes', row['gates']['can_construct_showing_failures_only'])

    def test_all_inherited_cultural_alternatives_remain_effective(self):
        data = json.loads((ROOT / 'catalogue/stage3/runtime_metadata.json').read_text())
        for chain, alternatives in NATIVE_ALTERNATIVE_INNOVATIONS.items():
            rows = [r for r in data['levels'] if r['chain'] == 'aawc_' + chain]
            self.assertTrue(rows, chain)
            for row in rows:
                authored = set(policy(chain, row['tier'])['innovations'])
                rendered = render(policy(chain, row['tier']))
                for innovation in alternatives & authored:
                    self.assertNotIn('has_innovation = ' + innovation, rendered, (row['id'], innovation))

    def test_retained_main_holdings_are_reachable_and_era_ordered(self):
        rows = matrix()['retained_main_holdings']
        self.assertEqual(set(MAIN_HOLDING_ROUTES), set(rows))
        self.assertEqual(['innovation_plenary_assemblies'], rows['tribe_02']['effective_direct_innovations'])
        self.assertEqual([['innovation_manorialism'], ['innovation_city_planning']], rows['temple_citadel_02']['alternatives'])
        eras = ['starting', 'culture_era_tribal', 'culture_era_early_medieval', 'culture_era_high_medieval', 'culture_era_late_medieval']
        for prefix in ('castle_', 'city_', 'settlement_', 'temple_', 'tribe_'):
            if prefix == 'temple_':
                ordered = [rows[k] for k in sorted(rows) if k.startswith(prefix) and not k.startswith('temple_citadel_')]
            else:
                ordered = [rows[k] for k in sorted(rows) if k.startswith(prefix)]
            self.assertEqual([r['tier'] for r in ordered], list(range(1, len(ordered) + 1)))
            self.assertEqual([eras.index(r['earliest_era']) for r in ordered], sorted(eras.index(r['earliest_era']) for r in ordered))
            self.assertTrue(all(r['reachable'] for r in ordered))
        temple_citadel = [rows[k] for k in sorted(rows) if k.startswith('temple_citadel_')]
        self.assertEqual([r['tier'] for r in temple_citadel], [1, 2, 3, 4])
        self.assertEqual([eras.index(r['earliest_era']) for r in temple_citadel], sorted(eras.index(r['earliest_era']) for r in temple_citadel))


if __name__ == '__main__':
    unittest.main()
