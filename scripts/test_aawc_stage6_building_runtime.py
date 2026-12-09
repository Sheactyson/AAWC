from __future__ import annotations

import json
import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MOD = ROOT / "mod/AGOT_Alternate_World_Compatch"
POLICY = json.loads((ROOT / "catalogue/stage6/military_building_audit_policy.json").read_text(encoding="utf-8"))
INVENTORY = json.loads((ROOT / "catalogue/stage6/maa_specialist_inventory.json").read_text(encoding="utf-8"))
RUNTIME = (MOD / "common/scripted_effects/aawc_stage6_building_effects.txt").read_text(encoding="utf-8-sig")
SPECIALISTS = (MOD / "common/scripted_effects/aawc_stage6_maa_specialist_effects.txt").read_text(encoding="utf-8-sig")
PIPELINE = (MOD / "common/scripted_effects/aawc_stage6_military_pipeline_effects.txt").read_text(encoding="utf-8-sig")
LOCALIZATION = (MOD / "localization/english/aawc_stage3_buildings_l_english.yml").read_text(encoding="utf-8-sig")


class Stage6BuildingRuntimeTests(unittest.TestCase):
    def test_runtime_uses_first_class_personnel_fields_only(self):
        for token in (
            "aawc_s6_recruit_conversion_pct", "aawc_s6_reserve_conversion_pct", "aawc_s6_active_conversion_pct",
            "aawc_s6_recruit_cap_pct", "aawc_s6_reserve_cap_pct", "aawc_s6_active_cap_pct",
        ):
            self.assertIn(token, RUNTIME)
        self.assertNotIn("young_training", RUNTIME)
        self.assertNotIn("older_training", RUNTIME)
        self.assertNotIn("young_capacity", RUNTIME)
        self.assertNotIn("older_capacity", RUNTIME)

    def test_distinct_top_tier_tradeoffs_are_emitted(self):
        def tier_block(building: str) -> str:
            start = RUNTIME.index(f"has_building = {building}")
            return RUNTIME[start:RUNTIME.index("\n\t}", start)]
        reserve = tier_block("aawc_mustering_fields_05")
        self.assertIn("aawc_s6_reserve_cap_pct add = 20", reserve)
        self.assertIn("aawc_s6_reserve_conversion_pct add = 10", reserve)
        self.assertIn("aawc_s6_active_conversion_pct add = -10", reserve)
        neutral = tier_block("aawc_barracks_08")
        for field in ("recruit", "reserve", "active"):
            self.assertIn(f"aawc_s6_{field}_cap_pct add = 10", neutral)
        self.assertNotIn("conversion_pct", neutral)

    def test_every_inventory_id_occurs_once_in_specialist_dispatch(self):
        observed = re.findall(r"is_maa_type = ([A-Za-z0-9_]+)", SPECIALISTS)
        expected = [row["id"] for row in INVENTORY["roster"]]
        self.assertEqual(set(expected), set(observed))
        self.assertEqual(len(expected), len(observed))
        self.assertEqual(len(observed), len(set(observed)))

    def test_specialist_dispatch_is_exact_station_and_matching_only(self):
        self.assertIn("exists = regiment_station", SPECIALISTS)
        self.assertIn("regiment_station = {", SPECIALISTS)
        self.assertIn("aawc_s6_specialist_active_rate_pct", SPECIALISTS)
        self.assertIn("aawc_s6_specialist_staffing_discount_pct", SPECIALISTS)
        self.assertIn("aawc_s6_specialist_reserve_cap_pct", SPECIALISTS)
        for family, row in POLICY["specialist_contract"]["families"].items():
            self.assertIn(f"has_building = {row['chain']}_", SPECIALISTS, family)
        self.assertNotRegex(SPECIALISTS, r"is_maa_type\s*=\s*(?:dragon|wyvern)\b")

    def test_pipeline_consumes_matching_active_rate_only_for_current_regiment(self):
        self.assertIn("scope:aawc_s6_local_current = { aawc_s6_maa_specialist_probe_effect = yes }", PIPELINE)
        self.assertIn("add = var:aawc_s6_specialist_active_rate_pct", PIPELINE)
        probe = PIPELINE.index("aawc_s6_maa_specialist_probe_effect")
        credit = PIPELINE.index("aawc_s6_active_credit add", probe)
        self.assertLess(probe, credit)

    def test_specialist_variable_operations_are_station_scoped(self):
        # Walk generated brace scopes: a Regiment can test type/station, but
        # cannot own any variable operation (including a matching-tier write).
        stack = []
        for line in SPECIALISTS.splitlines():
            code = line.split("#", 1)[0]
            if re.search(r"(?:set|remove|change|has)_variable\s*=", code):
                self.assertIn("regiment_station", stack, line)
                self.assertNotIn("prev", stack, line)
            for token in re.finditer(r"([\w:]+)\s*=\s*\{|[{}]", code):
                if token.group(0) == "}":
                    stack.pop()
                else:
                    stack.append(token.group(1))
        self.assertEqual([], stack)
        self.assertNotRegex(PIPELINE, r"scope:aawc_s6_local_current(?:\.var:| = \{ has_variable)")

    def test_specialist_receipts_reset_before_each_probe(self):
        probe = PIPELINE.index("scope:aawc_s6_local_current = { aawc_s6_maa_specialist_probe_effect")
        refresh = PIPELINE.rindex("aawc_s6_building_refresh_channels_effect = yes", 0, probe)
        for field in ("active_rate", "staffing_discount", "reserve_cap"):
            self.assertIn(f"remove_variable = aawc_s6_specialist_{field}_pct", PIPELINE[refresh:probe])
        self.assertIn("limit = { has_variable = aawc_s6_specialist_active_rate_pct }", PIPELINE[probe:])

    def test_localization_is_concise_signed_and_age_neutral(self):
        military_lines = [line for line in LOCALIZATION.splitlines() if "aawc_stage3_aawc_" in line and "Military" not in line]
        relevant = "\n".join(military_lines)
        self.assertNotIn("percentage points", relevant.lower())
        self.assertNotIn("young-adult", relevant.lower())
        self.assertNotIn("older-adult", relevant.lower())
        for label in ("Recruit Rate: #", "Reserve Cap: #", "Active Rate: #", "Active Cap: #"):
            self.assertIn(label, LOCALIZATION)
        self.assertRegex(LOCALIZATION, r"Recruit Rate: #[PN] [+-]\d+%")
        self.assertRegex(LOCALIZATION, r"Active Cap: #[PN] [+-]\d+%")


if __name__ == "__main__":
    unittest.main(verbosity=2)
