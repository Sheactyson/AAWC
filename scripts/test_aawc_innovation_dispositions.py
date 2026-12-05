"""Check complete eligibility review and reject inaccessible authored gates."""
import json
import unittest
from audit_aawc_innovation_dispositions import ROOT, inventory


class DispositionTests(unittest.TestCase):
    def test_complete_source_coverage_and_provenance(self):
        source = json.loads((ROOT / 'catalogue/stage6/innovation_source_inventory.json').read_text())['innovations']
        rows = inventory()['innovations']
        self.assertEqual(set(source), set(rows))
        for name, row in rows.items():
            self.assertEqual(source[name]['source_sha256'], row['source_sha256'])
            self.assertTrue(row['rationale'])
            self.assertTrue(row['eligibility_evidence'])

    def test_potential_not_flag_controls_eligibility(self):
        rows = inventory()['innovations']
        for name, expected in {
            'innovation_rightful_ownership': 'ordinary_research',
            'innovation_agot_anti_dragon_fighting': 'ordinary_research',
            'innovation_elephantry': 'culture_restricted_research',
            'innovation_champa_rice': 'regional_research',
            'fp3_innovation_fritware': 'event_or_grant_only',
            'amethyst_empress_patron_icon': 'disabled',
            'innovation_legionnaires': 'inert_legacy',
        }.items():
            self.assertEqual(expected, rows[name]['eligibility'])

    def test_no_unresearchable_scheduled_gate(self):
        for name, row in inventory()['innovations'].items():
            if row['scheduled_chains']:
                self.assertNotIn(row['eligibility'], {'disabled', 'event_or_grant_only', 'inert_legacy'}, name)
                if row['eligibility'] != 'ordinary_research':
                    self.assertEqual('innovation_dragon_kiln', name)
                    self.assertEqual(['dragon_kiln', 'powder_magazine'], row['scheduled_chains'])


if __name__ == '__main__':
    unittest.main()
