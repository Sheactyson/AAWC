"""Targeted construction-path proofs and adversarial prerequisite fixtures."""
import hashlib
import json
import unittest
import z3
import generate_aawc_stage3_buildings as g
import audit_aawc_building_prerequisites as a
from aawc_innovation_gates import policy


class Prerequisites(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        data = g.load_source(g.SOURCE)
        cls.chains = {c['id']: c for c in data['chains']}
        cls.artifacts = g.compile_buildings(data, g.load_source(g.CONSTRUCTION))
        cls.metadata = json.loads(cls.artifacts[g.METADATA])['levels']
        cls.matrix = json.loads(a.OUTPUT.read_text())
        cls.castle = a.Model(cls.metadata, cls.chains, 'castle_holding')
        cls.city = a.Model(cls.metadata, cls.chains, 'city_holding')
        cls.tribal = a.Model(cls.metadata, cls.chains, 'tribal_holding')

    def test_complete_rationale_and_source_bound_matrix(self):
        self.assertEqual(len(self.matrix['levels']), 771)
        self.assertEqual(self.matrix['source_sha256'], hashlib.sha256(self.artifacts[g.BUILDINGS]).hexdigest())
        self.assertEqual(set(a.INDEPENDENT) | set(g.PREREQUISITE_PROGRESSIONS), {c[5:] for c in self.chains})
        self.assertFalse(set(a.INDEPENDENT) & set(g.PREREQUISITE_PROGRESSIONS))
        for bid, row in self.matrix['levels'].items():
            self.assertTrue(row['rationale'], bid)
            self.assertTrue(row['holding_paths'], bid)

    def test_graph_and_rejection_of_cycle_and_self_dependency(self):
        a.assert_acyclic(self.matrix['positive_graph'])
        for graph in ({'a': ['a']}, {'a': ['b'], 'b': ['a']}):
            with self.assertRaisesRegex(AssertionError, 'cycle/self'):
                a.assert_acyclic(graph)

    def test_basic_crafts_do_not_require_advanced_bowmaking(self):
        model = self.castle
        model.solver.push()
        model.solver.add(z3.Not(model.atom('culture', 'has_innovation', 'innovation_advanced_bowmaking')))
        for chain in ('shipwrights', 'leatherworkers', 'river_docks', 'monument_works'):
            for tier in (1, 2):
                self.assertIsNotNone(model.witness(f'aawc_{chain}_{tier:02}', 0), chain)
        self.assertIsNone(model.witness('aawc_workshops_01', 0))
        model.solver.pop()

    def test_portable_foundation_defers_same_holding_dependency_until_tier_three(self):
        model = self.castle
        self.assertIsNotNone(model.witness('aawc_shipwrights_01'))
        model.solver.push()
        model.solver.add(model.levels['aawc_smiths'] == 0)
        self.assertIsNotNone(model.witness('aawc_shipwrights_01'))
        self.assertIsNotNone(model.witness('aawc_shipwrights_02'))
        self.assertIsNone(model.witness('aawc_shipwrights_03'))
        model.solver.pop()

    def test_city_has_portable_specialist_foundations_and_duchy_routes(self):
        self.assertIsNotNone(self.city.witness('aawc_archery_yards_01'))
        self.assertIsNotNone(self.city.witness('aawc_cavalry_courses_01'))
        self.assertIsNotNone(self.city.witness('aawc_archery_ranges_01'))
        self.assertIsNotNone(self.city.witness('aawc_jousting_lists_01'))

    def test_tribal_specialists_stop_after_portable_tier_two(self):
        for bid in ('aawc_archery_yards_01', 'aawc_cavalry_courses_01', 'aawc_barracks_01'):
            self.assertIsNotNone(self.tribal.witness(bid))
        for bid in ('aawc_archery_yards_03', 'aawc_cavalry_courses_03', 'aawc_barracks_03'):
            self.assertIsNone(self.tribal.witness(bid))
        self.assertIsNotNone(self.tribal.witness('aawc_war_camps_01'))

    def test_clinical_chain_requires_basic_care(self):
        model = self.castle
        model.solver.push()
        model.solver.add(model.levels['aawc_hospices'] == 0)
        self.assertIsNone(model.witness('aawc_infirmaries_01'))
        self.assertIsNone(model.witness('aawc_duchy_grand_hospital_01'))
        model.solver.pop()

    def test_progression_never_uses_a_second_duchy_slot(self):
        for row in self.matrix['levels'].values():
            for path in row['holding_paths'].values():
                self.assertLessEqual(sum(self.chains[c]['kind'] == 'duchy' for c in path['buildings']), 1)
                self.assertLessEqual(sum(self.chains[c]['kind'] == 'regular' for c in path['buildings']), 3)

    def test_ordinary_level_two_paths_remain_bronze_or_existing_late_entry(self):
        for bid, row in self.matrix['levels'].items():
            if row['tier'] != 2 or self.chains[row['chain']]['kind'] == 'duchy':
                continue
            if row['chain'] in ('aawc_caravanserai', 'aawc_workshops', 'aawc_watermills', 'aawc_windmills'):
                # Existing native Guilds/advanced bowmaking/mill licenses, not
                # introduced by a local prerequisite.
                continue
            self.assertIn('culture_era_tribal', {p['earliest_era'] for p in row['holding_paths'].values()}, bid)

    def test_intentional_wind_blocker_and_repaired_spice_site_are_distinct(self):
        for tier in range(1, 9):
            wind = f'aawc_wind_furnace_{tier:02}'
            spice = f'aawc_spice_plantation_{tier:02}'
            self.assertTrue(self.matrix['levels'][wind]['native_site_blocker'])
            self.assertIsNone(self.castle.witness(wind))
            self.assertIsNone(self.matrix['levels'][spice]['native_site_blocker'])
            self.assertIsNotNone(self.castle.witness(spice))

    def test_retained_annex_is_not_a_main_holding(self):
        self.assertIsNone(self.city.witness('aawc_tribe_01'))
        self.assertIsNotNone(self.tribal.witness('aawc_tribe_01'))
        self.castle.solver.push()
        self.castle.solver.add(self.castle.main['castle'] == 1)
        self.assertIsNone(self.castle.witness('aawc_sewers_01'))
        self.castle.solver.pop()


if __name__ == '__main__':
    unittest.main()
