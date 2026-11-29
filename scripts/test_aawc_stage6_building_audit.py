import csv
import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CATALOGUE_PATH = ROOT / "catalogue" / "stage3" / "catalogue.json"
POLICY_PATH = ROOT / "catalogue" / "stage6" / "military_building_audit_policy.json"
AUDIT_PATH = ROOT / "evidence" / "stage6" / "AAWC_STAGE6_BUILDING_MILITARY_AUDIT.csv"
MASTER_PATH = ROOT / "docs" / "AGOT_Alternate_World_Compatch_Documentation_Master.md"


class Stage6BuildingAuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalogue = json.loads(CATALOGUE_PATH.read_text(encoding="utf-8"))
        cls.policy = json.loads(POLICY_PATH.read_text(encoding="utf-8"))
        with AUDIT_PATH.open(encoding="utf-8", newline="") as handle:
            cls.rows = list(csv.DictReader(handle))
        cls.master = MASTER_PATH.read_text(encoding="utf-8")

    def test_exact_active_catalogue_coverage(self):
        expected = {
            level["id"]
            for chain in self.catalogue["chains"]
            for level in chain["levels"]
        }
        observed = {row["tier_id"] for row in self.rows}
        self.assertEqual(131, len(self.catalogue["chains"]))
        self.assertEqual(771, len(expected))
        self.assertEqual(expected, observed)
        self.assertEqual(771, len(self.rows))

    def test_every_chain_has_one_explicit_disposition(self):
        expected = {chain["id"] for chain in self.catalogue["chains"]}
        observed = {row["chain_id"] for row in self.rows}
        relevant = set(self.policy["assignments"])
        self.assertEqual(expected, observed)
        self.assertEqual(14, len(relevant))
        self.assertEqual(relevant, {row["chain_id"] for row in self.rows if row["disposition"] != "excluded"})
        for row in self.rows:
            self.assertTrue(row["rationale"].strip())

    def test_replaced_tiers_are_current_only_and_monotonic(self):
        by_chain = {}
        for row in self.rows:
            self.assertEqual("current_tier_only", row["replacement_semantics"])
            by_chain.setdefault(row["chain_id"], []).append(row)
        for chain_rows in by_chain.values():
            chain_rows.sort(key=lambda row: int(row["tier"]))
            self.assertEqual(list(range(1, len(chain_rows) + 1)), [int(row["tier"]) for row in chain_rows])
            for field in ("young_rate_bonus_pct", "older_rate_bonus_pct", "young_capacity_pp", "older_capacity_pp"):
                values = [int(row[field]) for row in chain_rows]
                self.assertEqual(values, sorted(values))

    def test_rate_and_capacity_channels_are_independent(self):
        for row in self.rows:
            rates = int(row["young_rate_bonus_pct"]) + int(row["older_rate_bonus_pct"])
            caps = int(row["young_capacity_pp"]) + int(row["older_capacity_pp"])
            if row["disposition"] == "rate_only":
                self.assertGreater(rates, 0)
                self.assertEqual(0, caps)
            elif row["disposition"] == "capacity_only":
                self.assertEqual(0, rates)
                self.assertGreater(caps, 0)
            elif row["disposition"] == "rate_and_capacity":
                self.assertGreater(rates, 0)
                self.assertGreater(caps, 0)
            else:
                self.assertEqual(0, rates + caps)

    def test_cohort_contract_and_military_centers(self):
        contract = self.policy["catalogue_contract"]
        self.assertEqual(5, contract["young_adult_base_capacity_pp"])
        self.assertEqual(2, contract["older_adult_base_capacity_pp"])
        self.assertEqual(1.0, contract["base_training_rate_multiplier"])
        self.assertFalse(contract["children_eligible"])
        self.assertFalse(contract["elderly_eligible"])
        by_id = {row["tier_id"]: row for row in self.rows}
        for chain in ("aawc_military_academy", "aawc_duchy_military_college"):
            top = by_id[f"{chain}_03"]
            self.assertGreater(int(top["young_rate_bonus_pct"]), 0)
            self.assertGreater(int(top["older_rate_bonus_pct"]), 0)
            self.assertGreater(int(top["young_capacity_pp"]), 0)
            self.assertGreater(int(top["older_capacity_pp"]), 0)

    def test_master_records_contract_and_every_relevant_chain(self):
        start = self.master.index("## Stage 6 active-building military audit contract")
        end = self.master.index("\n## 1.11.6.2 full building-icon redraw", start)
        section = self.master[start:end]
        self.assertIn("131 active chains / 771 active levels", section)
        self.assertIn("5%", section)
        self.assertIn("2%", section)
        self.assertIn("1.00x", section)
        self.assertIn("current building tier", section)
        self.assertIn("Children and elderly adults are ineligible", section)
        for chain_id in self.policy["assignments"]:
            self.assertIn(f"`{chain_id}`", section)

    def test_specialized_holding_can_exceed_documented_caps(self):
        by_id = {row["tier_id"]: row for row in self.rows}
        selected = [
            by_id["aawc_barracks_08"],
            by_id["aawc_military_camps_08"],
            by_id["aawc_duchy_military_college_03"],
        ]
        young_cap = self.policy["catalogue_contract"]["young_adult_base_capacity_pp"] + sum(int(row["young_capacity_pp"]) for row in selected)
        older_cap = self.policy["catalogue_contract"]["older_adult_base_capacity_pp"] + sum(int(row["older_capacity_pp"]) for row in selected)
        young_rate = 1.0 + sum(int(row["young_rate_bonus_pct"]) / 100 for row in selected)
        older_rate = 1.0 + sum(int(row["older_rate_bonus_pct"]) / 100 for row in selected)
        self.assertGreater(young_cap, 50)
        self.assertGreater(older_cap, 30)
        self.assertGreater(young_rate, 1.0)
        self.assertGreater(older_rate, 1.0)


if __name__ == "__main__":
    unittest.main()
