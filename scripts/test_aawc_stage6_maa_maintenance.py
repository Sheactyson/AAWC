from __future__ import annotations

import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MOD = ROOT / "mod" / "AGOT_Alternate_World_Compatch"
DEFINES = MOD / "common/defines/00_defines.txt"
GOVERNMENTS = MOD / "common/governments/00_government_types.txt"
AGOT_GOVERNMENTS = MOD / "common/governments/00_agot_government_types.txt"
LV_GOVERNMENTS = MOD / "common/governments/lv_government_types.txt"
GUI = MOD / "gui/window_military.gui"
LOCALIZATION = MOD / "localization/english/aawc_population_l_english.yml"
LOCAL_MAA = MOD / "common/scripted_effects/aawc_stage6_local_maa_effects.txt"
PIPELINE = MOD / "common/scripted_effects/aawc_stage6_military_pipeline_effects.txt"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig")


def block(text: str, name: str) -> str:
    start = text.index(name + " = {")
    depth = 0
    opened = False
    for index in range(start, len(text)):
        if text[index] == "{":
            depth += 1
            opened = True
        elif text[index] == "}":
            depth -= 1
            if opened and depth == 0:
                return text[start : index + 1]
    raise AssertionError(f"unterminated block {name}")


class Stage6MaaMaintenanceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.defines = read(DEFINES)
        cls.governments = read(GOVERNMENTS)
        cls.government_sources = (
            cls.governments,
            read(AGOT_GOVERNMENTS),
            read(LV_GOVERNMENTS),
        )
        cls.gui = read(GUI)
        cls.localization = read(LOCALIZATION)
        cls.local_maa = read(LOCAL_MAA)
        cls.pipeline = read(PIPELINE)

    def test_native_reinforcement_define_is_supported(self) -> None:
        self.assertIn("REGIMENT_MONTHLY_MAA_REINFORCE_SPEED = 0.1", self.defines)
        self.assertNotIn("REGIMENT_MONTHLY_MAA_REINFORCE_SPEED = 0.0", self.defines)

    def test_population_governments_use_supported_conditional_refill(self) -> None:
        self.assertEqual(
            sum(source.count("conditional_maa_refill = yes") for source in self.government_sources),
            17,
        )

    def test_playtested_tribal_government_uses_conditional_refill(self) -> None:
        tribal = block(self.governments, "tribal_government")
        rules = block(tribal, "government_rules")
        self.assertIn("conditional_maa_refill = yes", rules)

    def test_both_military_footers_hide_the_native_toggle(self) -> None:
        hidden_toggle = (
            "visible = \"[And( Not( GetPlayer.GetGovernment.HasRule( "
            "'conditional_maa_refill' ) ), Not(IsLandlessAdventurer( GetPlayer )) )]\""
        )
        self.assertEqual(self.gui.count("MilitaryView.OnMilitaryReinforcementClick"), 2)
        self.assertEqual(self.gui.count(hidden_toggle), 2)
        self.assertEqual(self.gui.count('text = "AAWC_POPULATION_MAINTENANCE_INFO"'), 2)

    def test_footer_explains_the_maintenance_contract(self) -> None:
        self.assertIn("AAWC_POPULATION_MAINTENANCE_INFO", self.localization)
        self.assertIn("pay unraised maintenance while unraised", self.localization)
        self.assertIn("physically formed on the map", self.localization)
        self.assertIn("Recruit → Reserve → Active", self.localization)

    def test_scripted_growth_is_exact_unraised_single_troop(self) -> None:
        attempt = block(self.local_maa, "aawc_s6_local_attempt_training_credit_effect")
        self.assertIn("scope:aawc_s6_local_current = { is_raised = no }", attempt)
        self.assertIn("change_maa_troops_count = 1", attempt)
        self.assertNotIn("change_maa_troops_count = 100", attempt)

    def test_recruit_and_reserve_progress_without_regiment_demand(self) -> None:
        owner = block(self.local_maa, "aawc_s6_local_process_character_effect")
        self.assertLess(
            owner.index("aawc_s6_pipeline_monthly_holding_effect"),
            owner.index("every_maa_regiment"),
        )
        holding = block(self.pipeline, "aawc_s6_pipeline_monthly_holding_effect")
        self.assertIn("aawc_s6_pipeline_attempt_recruit_effect", holding)
        self.assertIn("aawc_s6_pipeline_attempt_reserve_effect", holding)
        self.assertNotIn("regiment_station", holding)

    def test_candidate_version_and_master_record(self) -> None:
        self.assertIn('version="1.11.6.74"', read(MOD / "descriptor.mod"))
        self.assertIn('version="1.11.6.74"', read(ROOT / "mod/AGOT_Alternate_World_Compatch.mod"))
        self.assertIn(
            "1.11.6.74 supported MAA reinforcement-control candidate",
            read(ROOT / "docs/AGOT_Alternate_World_Compatch_Documentation_Master.md"),
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
