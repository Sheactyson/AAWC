from __future__ import annotations

import csv
import json
import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MOD = ROOT / "mod" / "AGOT_Alternate_World_Compatch"
POLICY_PATH = ROOT / "catalogue" / "stage6" / "military_building_audit_policy.json"
AUDIT_PATH = ROOT / "evidence" / "stage6" / "AAWC_STAGE6_BUILDING_MILITARY_AUDIT.csv"
RUNTIME_PATH = MOD / "common" / "scripted_effects" / "aawc_stage6_building_effects.txt"
LOCAL_PATH = MOD / "common" / "scripted_effects" / "aawc_stage6_local_maa_effects.txt"
FIXTURE_PATH = MOD / "common" / "scripted_effects" / "aawc_stage6_local_fixture_effects.txt"
LOC_PATH = MOD / "localization" / "english" / "aawc_stage3_buildings_l_english.yml"
FIXTURE_LOC_PATH = MOD / "localization" / "english" / "aawc_stage6_local_fixture_l_english.yml"


class Stage6BuildingRuntimeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.policy = json.loads(POLICY_PATH.read_text(encoding="utf-8"))
        with AUDIT_PATH.open(encoding="utf-8", newline="") as handle:
            cls.rows = list(csv.DictReader(handle))
        cls.runtime = RUNTIME_PATH.read_text(encoding="utf-8-sig")
        cls.local = LOCAL_PATH.read_text(encoding="utf-8-sig")
        cls.fixture = FIXTURE_PATH.read_text(encoding="utf-8-sig")
        cls.loc = LOC_PATH.read_text(encoding="utf-8-sig")
        cls.fixture_loc = FIXTURE_LOC_PATH.read_text(encoding="utf-8-sig")

    def test_generated_runtime_has_exact_relevant_tier_coverage(self) -> None:
        relevant = [row for row in self.rows if row["disposition"] != "excluded"]
        observed = re.findall(r"has_building = (aawc_[a-z0-9_]+_\d\d)", self.runtime)
        self.assertEqual({row["tier_id"] for row in relevant}, set(observed))
        self.assertEqual(len(relevant), len(observed))

    def test_every_tier_uses_its_audited_cumulative_values(self) -> None:
        for chain_id, assignment in self.policy["assignments"].items():
            ladder = self.policy["ladders"][assignment["ladder"]]
            for tier in range(1, len(ladder["young_rate_bonus_pct"]) + 1):
                marker = f"has_building = {chain_id}_{tier:02}"
                start = self.runtime.index(marker)
                end = self.runtime.index("\n\t}", start)
                tier_block = self.runtime[start:end]
                expected = {
                    "aawc_s6_young_training_rate_x100": ladder["young_rate_bonus_pct"][tier - 1],
                    "aawc_s6_older_training_rate_x100": ladder["older_rate_bonus_pct"][tier - 1],
                    "aawc_s6_young_capacity_pct": ladder["young_capacity_pp"][tier - 1],
                    "aawc_s6_older_capacity_pct": ladder["older_capacity_pp"][tier - 1],
                }
                for variable, value in expected.items():
                    token = f"name = {variable} add = {value}"
                    if value:
                        self.assertIn(token, tier_block, marker)
                    else:
                        self.assertNotRegex(tier_block, rf"name = {variable} add =", marker)

    def test_rate_and_capacity_channels_are_not_cross_derived(self) -> None:
        self.assertNotRegex(self.runtime, r"training_rate[^\n]+capacity")
        self.assertNotRegex(self.runtime, r"capacity_pct[^\n]+training")
        self.assertIn("aawc_s6_young_training_rate_x100", self.local)
        self.assertIn("aawc_s6_older_training_rate_x100", self.local)
        self.assertIn("aawc_s6_young_capacity_pct", self.local)
        self.assertIn("aawc_s6_older_capacity_pct", self.local)
        self.assertIn("aawc_s6_local_training_rate_copy_x100 multiply = 0.01", self.local)
        self.assertIn("add = var:aawc_s6_local_training_rate_copy_x100", self.local)
        self.assertNotIn(
            "add = { value = var:aawc_s6_local_training_rate_copy_x100 multiply = 0.01 }",
            self.local,
        )

    def test_rate_only_and_capacity_only_fixture_values_are_orthogonal(self) -> None:
        self.assertIn("add_building = aawc_regimental_grounds_08", self.fixture)
        self.assertIn("RATE ONLY B: YOUNG 140 OLDER 124; CAP 5 2", self.fixture)
        self.assertIn("add_building = aawc_pirate_military_06", self.fixture)
        self.assertIn("CAPACITY ONLY B: RATE 100 100; CAP 23 14", self.fixture)

    def test_military_center_fixture_is_test_rule_only_and_does_not_place_illegal_building(self) -> None:
        start = self.fixture.index("aawc_s6_local_fixture_military_center_effect")
        end = self.fixture.index("\n}\n", start)
        center = self.fixture[start:end]
        self.assertIn("var:aawc_s6_fixture_province_a", center)
        self.assertNotIn("var:aawc_s6_fixture_province_b", center)
        self.assertIn("has_game_rule = aawc_reforging_disposable_fixtures", center)
        self.assertIn("aawc_s6_fixture_military_center_override", center)
        self.assertNotIn("add_building = aawc_military_academy_03", center)
        self.assertIn("MILITARY CENTER A ADAPTER", center)

    def test_military_center_changes_both_channels(self) -> None:
        self.assertIn("MILITARY CENTER A ADAPTER: RATE 160 145; CAP 20 14", self.fixture)
        self.assertIn("has_building = aawc_military_academy_03", self.runtime)
        self.assertIn("has_game_rule = aawc_reforging_disposable_fixtures", self.runtime)
        self.assertIn("has_variable = aawc_s6_fixture_military_center_override", self.runtime)

    def test_player_tooltips_name_cohorts_channels_and_ineligible_ages(self) -> None:
        for chain_id, assignment in self.policy["assignments"].items():
            ladder = self.policy["ladders"][assignment["ladder"]]
            for tier in range(1, len(ladder["young_rate_bonus_pct"]) + 1):
                key = f"aawc_stage3_{chain_id}_{tier:02}_effects:0"
                line = next(line for line in self.loc.splitlines() if key in line)
                self.assertIn("Young-adult", line)
                self.assertIn("Older-adult", line)
                self.assertIn("Training Rate", line)
                self.assertIn("Standing Capacity", line)
                self.assertIn("Children and elderly adults are not eligible recruits", line)
                disposition = next(row["disposition"] for row in self.rows if row["tier_id"] == f"{chain_id}_{tier:02}")
                if disposition == "rate_only":
                    self.assertNotIn("Standing Capacity: #P", line)
                elif disposition == "capacity_only":
                    self.assertNotIn("Training Rate: #P", line)
        self.assertIn("throughput without changing standing capacity", self.fixture_loc)
        self.assertIn("standing capacity without changing training/refill speed", self.fixture_loc)


if __name__ == "__main__":
    unittest.main(verbosity=2)
