from __future__ import annotations

import json
import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
POLICY = json.loads((ROOT / "catalogue/stage6/military_building_audit_policy.json").read_text(encoding="utf-8"))
CATALOGUE = json.loads((ROOT / "catalogue/stage3/catalogue.json").read_text(encoding="utf-8"))
METADATA = json.loads((ROOT / "catalogue/stage3/runtime_metadata.json").read_text(encoding="utf-8-sig"))
MATRIX = json.loads((ROOT / "catalogue/stage6/building_prerequisite_matrix.json").read_text(encoding="utf-8"))
BUILDINGS = (ROOT / "mod/AGOT_Alternate_World_Compatch/common/buildings/zz_aawc_stage3_catalogue.txt").read_text(encoding="utf-8-sig")


class MilitaryBuildingProgressionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.chains = {chain["id"]: chain for chain in CATALOGUE["chains"]}
        cls.rows = {row["id"]: row for row in METADATA["levels"]}
        cls.supported = set(POLICY["progression_contract"]["supported_holdings"])
        cls.ceilings = POLICY["progression_contract"]["holding_tier_ceilings"]

    def test_portable_foundations_cover_every_supported_holding(self):
        for chain_id in POLICY["progression_contract"]["ordinary_military_chains"]:
            for tier in (1, 2):
                bid = f"{chain_id}_{tier:02}"
                if bid in self.rows:
                    self.assertEqual(self.supported, set(self.rows[bid]["visibility_holdings"]), bid)
                    self.assertEqual(self.supported, set(MATRIX["levels"][bid]["holding_paths"]), bid)

    def test_later_tiers_enforce_holding_ceiling_and_exclude_tribal(self):
        for chain_id in POLICY["progression_contract"]["ordinary_military_chains"]:
            for level in self.chains[chain_id]["levels"]:
                tier = level["tier"]
                if tier < 3:
                    continue
                expected = {holding for holding, ceiling in self.ceilings.items() if ceiling >= tier}
                self.assertEqual(expected, set(self.rows[level["id"]]["visibility_holdings"]), level["id"])
                self.assertNotIn("tribal_holding", expected)
                self.assertNotIn("settlement_holding", expected)

    def test_every_ordinary_military_level_three_has_technology(self):
        for chain_id in POLICY["progression_contract"]["ordinary_military_chains"]:
            bid = f"{chain_id}_03"
            if bid not in self.rows:
                continue
            gates = "\n".join(self.rows[bid]["gates"].values())
            self.assertRegex(gates, r"has_innovation\s*=\s*innovation_", bid)

    def test_long_chains_add_later_technology_gates(self):
        for chain_id in POLICY["progression_contract"]["ordinary_military_chains"]:
            levels = self.chains[chain_id]["levels"]
            for tier in (5, 7):
                bid = f"{chain_id}_{tier:02}"
                if tier <= len(levels):
                    gates = "\n".join(self.rows[bid]["gates"].values())
                    innovations = set(re.findall(r"has_innovation\s*=\s*(innovation_[A-Za-z0-9_]+)", gates))
                    self.assertTrue(innovations, bid)

    def test_upgrade_topology_is_immediate_and_closed(self):
        all_ids = {level["id"] for chain in CATALOGUE["chains"] for level in chain["levels"]}
        for chain_id in POLICY["progression_contract"]["ordinary_military_chains"]:
            levels = self.chains[chain_id]["levels"]
            for index, level in enumerate(levels):
                expected = levels[index + 1]["id"] if index + 1 < len(levels) else None
                self.assertEqual(expected, level["upgrades_to"], level["id"])
                if expected:
                    self.assertIn(expected, all_ids)
                    marker = f"{level['id']} = {{"
                    start = BUILDINGS.index(marker)
                    end = BUILDINGS.index("\n}", start)
                    self.assertIn(f"next_building = {expected}", BUILDINGS[start:end])

    def test_all_symbolic_routes_close_without_orphans(self):
        self.assertEqual(771, len(MATRIX["levels"]))
        self.assertEqual(set(self.rows), set(MATRIX["levels"]))
        for bid, row in MATRIX["levels"].items():
            self.assertTrue(row["holding_paths"], bid)
        graph = MATRIX["positive_graph"]
        self.assertEqual(set(self.chains), set(graph))
        for parents in graph.values():
            self.assertTrue(set(parents) <= set(graph))


if __name__ == "__main__":
    unittest.main(verbosity=2)
