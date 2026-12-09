import csv
import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CATALOGUE = json.loads((ROOT / "catalogue/stage3/catalogue.json").read_text(encoding="utf-8"))
POLICY = json.loads((ROOT / "catalogue/stage6/military_building_audit_policy.json").read_text(encoding="utf-8"))
INVENTORY = json.loads((ROOT / "catalogue/stage6/maa_specialist_inventory.json").read_text(encoding="utf-8"))
with (ROOT / "evidence/stage6/AAWC_STAGE6_BUILDING_MILITARY_AUDIT.csv").open(encoding="utf-8", newline="") as handle:
    ROWS = list(csv.DictReader(handle))


class Stage6BuildingAuditTests(unittest.TestCase):
    def test_exact_catalogue_and_disposition_coverage(self):
        expected = {level["id"] for chain in CATALOGUE["chains"] for level in chain["levels"]}
        self.assertEqual(771, len(expected))
        self.assertEqual(expected, {row["tier_id"] for row in ROWS})
        self.assertEqual(19, len(POLICY["assignments"]))
        for row in ROWS:
            self.assertTrue(row["rationale"].strip())
            self.assertEqual("current_tier_only", row["replacement_semantics"])

    def test_general_roles_have_explicit_signed_tradeoffs(self):
        by_id = {row["tier_id"]: row for row in ROWS}
        reserve = by_id["aawc_mustering_fields_05"]
        self.assertEqual("20", reserve["reserve_cap_pct"])
        self.assertEqual("10", reserve["reserve_rate_pct"])
        self.assertEqual("-10", reserve["active_rate_pct"])
        recruitment = by_id["aawc_military_camps_08"]
        self.assertEqual("15", recruitment["recruit_cap_pct"])
        self.assertEqual("20", recruitment["recruit_rate_pct"])
        self.assertEqual("-10", recruitment["reserve_rate_pct"])
        professional = by_id["aawc_regimental_grounds_08"]
        self.assertEqual("15", professional["active_cap_pct"])
        self.assertEqual("20", professional["active_rate_pct"])
        self.assertEqual("-5", professional["recruit_cap_pct"])

    def test_neutral_general_cap_ceiling_is_exactly_ten(self):
        rows = sorted((row for row in ROWS if row["chain_id"] == "aawc_barracks"), key=lambda row: int(row["tier"]))
        expected = [1, 2, 3, 4, 5, 6, 8, 10]
        for field in ("recruit_cap_pct", "reserve_cap_pct", "active_cap_pct"):
            self.assertEqual(expected, [int(row[field]) for row in rows])
        for field in ("recruit_rate_pct", "reserve_rate_pct", "active_rate_pct"):
            self.assertEqual({0}, {int(row[field]) for row in rows})

    def test_effect_ladders_are_monotonic_toward_authored_top(self):
        for chain_id in POLICY["assignments"]:
            rows = sorted((row for row in ROWS if row["chain_id"] == chain_id), key=lambda row: int(row["tier"]))
            for field in POLICY["effect_fields"]:
                values = [int(row[field]) for row in rows]
                if values[-1] >= 0:
                    self.assertEqual(values, sorted(values), (chain_id, field))
                else:
                    self.assertEqual(values, sorted(values, reverse=True), (chain_id, field))

    def test_every_audited_maa_has_exactly_one_specialist_family(self):
        roster = INVENTORY["roster"]
        self.assertEqual(288, INVENTORY["audited_count"])
        self.assertEqual(288, len(roster))
        self.assertEqual(288, len({row["id"] for row in roster}))
        families = POLICY["specialist_contract"]["families"]
        for row in roster:
            self.assertIn(row["family"], families)
            self.assertEqual(families[row["family"]]["chain"], row["chain"])
            self.assertGreaterEqual(row["population_cost"], 1)
            self.assertNotIn(row["engine_type"], POLICY["specialist_contract"]["excluded_engine_types"])
        self.assertEqual(set(families), {row["family"] for row in roster})

    def test_specialist_chain_contract_is_explicit(self):
        contract = POLICY["specialist_contract"]
        self.assertTrue(contract["matching_station_only"])
        self.assertEqual(20, contract["active_rate_bonus_pct_at_max"])
        self.assertEqual(20, contract["active_staffing_discount_pct_at_max"])
        self.assertEqual(-5, contract["reserve_cap_drawback_pct_at_max"])
        for family, row in contract["families"].items():
            assignment = POLICY["assignments"][row["chain"]]
            self.assertEqual(family, assignment["specialist_family"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
