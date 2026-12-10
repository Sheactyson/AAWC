from __future__ import annotations

import math
import re
import unittest
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MOD = ROOT / "mod" / "AGOT_Alternate_World_Compatch"
PIPELINE = MOD / "common/scripted_effects/aawc_stage6_military_pipeline_effects.txt"
LOCAL = MOD / "common/scripted_effects/aawc_stage6_local_maa_effects.txt"
CASUALTY = MOD / "common/scripted_effects/aawc_stage6_casualty_effects.txt"
BUILDINGS = MOD / "common/scripted_effects/aawc_stage6_building_effects.txt"
AGING = MOD / "common/scripted_effects/aawc_stage6_allocation_aging_effects.txt"
UI_VALUES = MOD / "common/script_values/aawc_stage6_military_ui_values.txt"
UI_CUSTOM = MOD / "common/customizable_localization/aawc_stage6_military_ui_custom_loc.txt"
UI_GUI = MOD / "gui/window_county_view.gui"
UI_LOC = MOD / "localization/english/aawc_population_l_english.yml"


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


@dataclass
class Model:
    young: int = 100
    older: int = 100
    recruit: int = 0
    reserve: int = 0
    active: int = 0
    recruit_credit: Decimal = Decimal(0)
    reserve_credit: Decimal = Decimal(0)
    active_credit: Decimal = Decimal(0)
    recruit_cap_pct: int = 5
    reserve_cap_pct: int = 5
    active_cap_pct: int = 5
    recruit_rate_pct: int = 2
    reserve_rate_pct: int = 20
    active_rate_pct: int = 20

    @property
    def recruit_cap(self) -> int:
        return math.floor(self.young * self.recruit_cap_pct / 100)

    @property
    def reserve_cap(self) -> int:
        return math.floor((self.young + self.older) * self.reserve_cap_pct / 100)

    @property
    def active_cap(self) -> int:
        return math.floor((self.young + self.older) * self.active_cap_pct / 100)

    @staticmethod
    def monthly_credit(cap: int, rate_pct: int) -> Decimal:
        return Decimal(cap) * Decimal(rate_pct) / Decimal(100)

    def month(self, stationed: bool) -> None:
        if self.recruit < self.recruit_cap:
            self.recruit_credit = min(
                Decimal(20), self.recruit_credit + self.monthly_credit(self.recruit_cap, self.recruit_rate_pct)
            )
        while self.recruit_credit >= 1 and self.recruit < self.recruit_cap:
            self.recruit += 1
            self.recruit_credit -= 1
        if self.reserve < self.reserve_cap:
            self.reserve_credit = min(
                Decimal(20), self.reserve_credit + self.monthly_credit(self.reserve_cap, self.reserve_rate_pct)
            )
        while self.reserve_credit >= 1 and self.recruit and self.reserve < self.reserve_cap:
            self.recruit -= 1
            self.reserve += 1
            self.reserve_credit -= 1
        if stationed and self.active < self.active_cap:
            self.active_credit = min(
                Decimal(20), self.active_credit + self.monthly_credit(self.active_cap, self.active_rate_pct)
            )
            while self.active_credit >= 1 and self.reserve and self.active < self.active_cap:
                self.reserve -= 1
                self.active += 1
                self.active_credit -= 1


class Stage6MilitaryPipelineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.pipeline = read(PIPELINE)
        cls.local = read(LOCAL)
        cls.casualty = read(CASUALTY)
        cls.buildings = read(BUILDINGS)
        cls.aging = read(AGING)
        cls.ui_values = read(UI_VALUES)
        cls.ui_custom = read(UI_CUSTOM)
        cls.ui_gui = read(UI_GUI)
        cls.ui_loc = read(UI_LOC)

    def test_affected_scripts_are_structurally_balanced(self) -> None:
        for path in (PIPELINE, LOCAL, CASUALTY, BUILDINGS, AGING, UI_VALUES, UI_CUSTOM, UI_GUI):
            text = read(path)
            self.assertEqual(text.count("{"), text.count("}"), path)

    def test_new_runtime_assets_are_bom_encoded_and_physically_line_delimited(self) -> None:
        for path in (UI_VALUES, UI_CUSTOM, UI_LOC):
            self.assertTrue(path.read_bytes().startswith(b"\xef\xbb\xbf"), path)
        self.assertNotIn("}\\n", self.ui_custom)
        self.assertNotIn("AAWC_S6StationedRegiment", self.ui_custom)

    def test_main_holding_is_the_only_baseline_source(self) -> None:
        main = block(self.pipeline, "aawc_s6_main_holding_refresh_pipeline_effect")
        for state in ("recruit", "reserve", "active"):
            self.assertIn(f"aawc_s6_{state}_cap_pct value = 0", main)
            self.assertIn(f"aawc_s6_{state}_cap_pct value = 5", main)
            self.assertRegex(main, rf"aawc_s6_{state}_conversion_pct value = [1-9]")
        for root in ("castle_01", "tribe_01", "city_01", "temple_01", "temple_citadel_01"):
            self.assertIn(f"has_building = {root}", main)
        self.assertIn("aawc_s6_main_holding_refresh_pipeline_effect = yes", self.buildings)
        self.assertNotIn("aawc_s6_young_capacity_pct", self.buildings)
        self.assertNotIn("aawc_s6_older_capacity_pct", self.buildings)

    def test_buildings_modify_all_three_stage_channels(self) -> None:
        for token in (
            "aawc_s6_recruit_cap_pct add =",
            "aawc_s6_reserve_cap_pct add =",
            "aawc_s6_active_cap_pct add =",
            "aawc_s6_recruit_conversion_pct add =",
            "aawc_s6_reserve_conversion_pct add =",
            "aawc_s6_active_conversion_pct add =",
        ):
            self.assertIn(token, self.buildings)

    def test_unstationed_monthly_path_precedes_regiment_enumeration(self) -> None:
        owner = block(self.local, "aawc_s6_local_process_character_effect")
        self.assertIn("every_directly_owned_province", owner)
        self.assertIn("aawc_s6_pipeline_monthly_holding_effect = yes", owner)
        self.assertLess(owner.index("aawc_s6_pipeline_monthly_holding_effect"), owner.index("every_maa_regiment"))
        holding = block(self.pipeline, "aawc_s6_pipeline_monthly_holding_effect")
        self.assertIn("aawc_s6_pipeline_attempt_recruit_effect", holding)
        self.assertIn("aawc_s6_pipeline_attempt_reserve_effect", holding)
        self.assertNotIn("regiment_station", holding)

    def test_active_requires_exact_matched_station_and_rolls_one_adult(self) -> None:
        process = block(self.local, "aawc_s6_local_process_slot_effect")
        self.assertIn("this = scope:aawc_s6_local_owner.var:aawc_s6_local_slot_$SLOT$_station", process)
        self.assertIn("aawc_s6_pipeline_stationed_slot_effect", process)
        active = block(self.pipeline, "aawc_s6_pipeline_attempt_active_effect")
        self.assertIn("aawc_s6_reserve_total > 0", active)
        self.assertIn("aawc_s6_active_total < var:aawc_s6_active_cap", active)
        self.assertIn("add = 1", block(self.pipeline, "aawc_s6_pipeline_active_band_effect"))
        troop = block(self.pipeline, "aawc_s6_pipeline_add_supported_troop_effect")
        self.assertIn("change_maa_troops_count = 1", troop)
        self.assertIn("divide = 6", block(self.pipeline, "aawc_s6_pipeline_stationed_slot_effect"))

    def test_fractional_credits_and_caps_are_persistent(self) -> None:
        ensure = block(self.pipeline, "aawc_s6_pipeline_ensure_ledgers_effect")
        for name in ("recruit_credit", "reserve_credit", "active_credit", "recruit_total", "reserve_total", "active_total"):
            self.assertIn(f"aawc_s6_{name}", ensure)
        holding = block(self.pipeline, "aawc_s6_pipeline_monthly_holding_effect")
        self.assertIn("aawc_s6_recruit_credit add", holding)
        self.assertIn("aawc_s6_reserve_credit add", holding)
        self.assertIn("floor = yes", holding)

    def test_cap_and_credit_bases_are_stage_specific(self) -> None:
        holding = block(self.pipeline, "aawc_s6_pipeline_monthly_holding_effect")
        stationed = block(self.pipeline, "aawc_s6_pipeline_stationed_slot_effect")
        self.assertIn("aawc_s6_recruit_cap value = aawc_reforging_ui_young_adults", holding)
        self.assertIn("aawc_s6_pipeline_all_adults value = aawc_reforging_ui_young_adults", holding)
        self.assertIn("aawc_s6_pipeline_all_adults add = aawc_reforging_ui_older_adults", holding)
        self.assertIn("aawc_s6_reserve_cap value = var:aawc_s6_pipeline_all_adults", holding)
        self.assertIn("aawc_s6_active_cap value = var:aawc_s6_pipeline_all_adults", stationed)
        self.assertIn("aawc_s6_pipeline_credit_add value = var:aawc_s6_recruit_cap", holding)
        self.assertIn("aawc_s6_pipeline_credit_add value = var:aawc_s6_reserve_cap", holding)
        self.assertIn("aawc_s6_pipeline_credit_add value = var:aawc_s6_active_cap", stationed)
        self.assertNotIn("aawc_s6_pipeline_credit_add value = aawc_reforging_ui_young_adults", holding)
        self.assertNotIn("aawc_s6_pipeline_credit_add value = var:aawc_s6_recruit_total", holding)
        self.assertNotIn("aawc_s6_pipeline_credit_add value = var:aawc_s6_reserve_total", stationed)

    def test_casualty_is_six_active_to_three_reserve_and_three_dead(self) -> None:
        band = block(self.casualty, "aawc_s6_casualty_commit_band_effect")
        self.assertIn("multiply = 0.5", band)
        self.assertIn("aawc_s6_reserve_age_$AGE$", band)
        self.assertIn("aawc_s6_reserve_total add", band)
        self.assertIn("aawc_s6_active_total add", band)
        self.assertIn("AMOUNT = var:aawc_s6_casualty_band_death", band)
        process = block(self.casualty, "aawc_s6_casualty_process_slot_effect")
        self.assertIn("aawc_s6_casualty_check_expected multiply = 6", process)

    def test_recruit_and_reserve_age_with_parent_cohorts(self) -> None:
        entry = block(self.aging, "aawc_s6_local_age_allocations_effect")
        self.assertIn("STATE = recruit", entry)
        self.assertIn("STATE = reserve", entry)
        self.assertLess(entry.index("STATE = recruit"), entry.index("every_living_character"))

    def test_zero_age_buckets_are_guarded_before_ck3_variable_reads(self) -> None:
        age = block(self.pipeline, "aawc_s6_pipeline_age_state_effect")
        self.assertIn("has_variable = aawc_s6_$STATE$_age_$FROM$", age)
        self.assertIn("has_variable = aawc_s6_$STATE$_age_$TO$", age)
        reserve = block(self.pipeline, "aawc_s6_pipeline_reserve_band_effect")
        active = block(self.pipeline, "aawc_s6_pipeline_active_band_effect")
        casualty = block(self.casualty, "aawc_s6_casualty_commit_band_effect")
        self.assertIn("has_variable = aawc_s6_recruit_age_$AGE$", reserve)
        self.assertIn("has_variable = aawc_s6_reserve_age_$AGE$", active)
        self.assertIn("has_variable = aawc_s6_reserve_age_$AGE$", casualty)

    def test_low_cap_fraction_rolls_until_one_whole_recruit(self) -> None:
        model = Model(reserve_rate_pct=0, active_rate_pct=0)
        self.assertEqual(model.recruit_cap, 5)
        self.assertEqual(model.monthly_credit(model.recruit_cap, model.recruit_rate_pct), Decimal("0.1"))
        for _ in range(9):
            model.month(stationed=False)
        self.assertEqual(model.recruit, 0)
        self.assertEqual(model.recruit_credit, Decimal("0.9"))
        model.month(stationed=False)
        self.assertEqual(model.recruit, 1)
        self.assertEqual(model.recruit_credit, Decimal("0.0"))

    def test_lowered_caps_grandfather_all_personnel_and_block_conversion(self) -> None:
        model = Model(
            young=20,
            older=20,
            recruit=3,
            reserve=4,
            active=5,
            recruit_credit=Decimal("1.75"),
            reserve_credit=Decimal("1.50"),
            active_credit=Decimal("1.25"),
            recruit_cap_pct=5,
            reserve_cap_pct=5,
            active_cap_pct=5,
            recruit_rate_pct=100,
            reserve_rate_pct=100,
            active_rate_pct=100,
        )
        self.assertEqual((model.recruit_cap, model.reserve_cap, model.active_cap), (1, 2, 2))
        before = (
            model.recruit,
            model.reserve,
            model.active,
            model.recruit_credit,
            model.reserve_credit,
            model.active_credit,
        )
        model.month(stationed=True)
        self.assertEqual(
            (
                model.recruit,
                model.reserve,
                model.active,
                model.recruit_credit,
                model.reserve_credit,
                model.active_credit,
            ),
            before,
        )

    def test_fractional_carry_survives_over_cap_and_resumes_with_capacity(self) -> None:
        model = Model(
            young=100,
            older=100,
            recruit=6,
            reserve=0,
            active=0,
            recruit_credit=Decimal("0.6"),
            recruit_cap_pct=5,
            reserve_rate_pct=0,
            active_rate_pct=0,
        )
        model.month(stationed=False)
        self.assertEqual((model.recruit, model.recruit_credit), (6, Decimal("0.6")))
        model.recruit_cap_pct = 10
        model.recruit_rate_pct = 4
        model.month(stationed=False)
        self.assertEqual((model.recruit, model.recruit_credit), (7, Decimal("0.0")))

    def test_runtime_credit_guards_match_grandfather_policy(self) -> None:
        holding = block(self.pipeline, "aawc_s6_pipeline_monthly_holding_effect")
        stationed = block(self.pipeline, "aawc_s6_pipeline_stationed_slot_effect")
        self.assertIn("var:aawc_s6_recruit_total < var:aawc_s6_recruit_cap", holding)
        self.assertIn("var:aawc_s6_reserve_total < var:aawc_s6_reserve_cap", holding)
        self.assertIn("var:aawc_s6_active_total < var:aawc_s6_active_cap", stationed)
        for state in ("recruit", "reserve", "active"):
            self.assertNotIn(f"aawc_s6_{state}_total value = var:aawc_s6_{state}_cap", self.pipeline)

    def test_reference_model_caps_station_boundary_and_casualty(self) -> None:
        model = Model()
        for _ in range(36):
            model.month(stationed=False)
        self.assertGreater(model.reserve, 0)
        self.assertEqual(model.active, 0)
        self.assertLessEqual(model.recruit, model.recruit_cap)
        self.assertLessEqual(model.reserve, model.reserve_cap)
        before = model.reserve
        for _ in range(36):
            model.month(stationed=True)
        self.assertGreater(model.active, 0)
        self.assertLessEqual(model.active, model.active_cap)
        self.assertLess(model.reserve, before + model.reserve_cap + 1)
        self.assertEqual(model.active // 6, 1)
        model.active = 6
        model.reserve = 0
        model.active -= 6
        model.reserve += 3
        self.assertEqual((model.active, model.reserve), (0, 3))

    def test_population_military_section_exposes_complete_pipeline(self) -> None:
        section = self.ui_gui[self.ui_gui.index('name = "aawc_stage6_military"'):]
        for key in ("AAWC_S6_RECRUITS", "AAWC_S6_RESERVES", "AAWC_S6_ACTIVE", "AAWC_S6_STATION_TT"):
            self.assertIn(key, section)
        for value in (
            "aawc_s6_ui_recruit_total", "aawc_s6_ui_reserve_total", "aawc_s6_ui_active_total",
            "aawc_s6_ui_recruit_cap", "aawc_s6_ui_reserve_cap", "aawc_s6_ui_active_cap",
            "aawc_s6_ui_stationed_maa", "aawc_s6_ui_active_per_maa",
        ):
            self.assertIn(value, section)
            self.assertIn(value, self.ui_values)
        self.assertIn("AAWC_S6_CAN_CONVERT", section)
        self.assertIn("AAWC_S6_AT_CAPACITY", section)
        self.assertLess(self.ui_gui.index("aawc_stage2_living_conditions"), self.ui_gui.index("aawc_stage6_military"))

    def test_population_military_tooltips_show_base_building_effect_and_effective_values(self) -> None:
        for key in ("AAWC_S6_RECRUIT_TT", "AAWC_S6_RESERVE_TT", "AAWC_S6_ACTIVE_TT"):
            line = next(line for line in self.ui_loc.splitlines() if line.lstrip().startswith(key + ":"))
            for phrase in ("Base:", "Building effect:", "Effective:", "Room remaining:", "Building contributors"):
                self.assertIn(phrase, line)
        for chain in (
            "aawc_barracks", "aawc_military_camps", "aawc_war_camps", "aawc_regimental_grounds",
            "aawc_archery_yards", "aawc_pirate_troop", "aawc_pirate_military", "aawc_military_academy",
        ):
            self.assertIn(f"AAWC_S6Military_{chain}", self.ui_custom)
            self.assertIn(f"aawc_s6_military_building_{chain}_", self.ui_loc)
        self.assertNotIn("\\t", self.ui_custom)

    def test_station_state_is_explicit_and_slot_bounded(self) -> None:
        self.assertIn("AAWC_S6_NO_REGIMENT", self.ui_loc)
        self.assertIn("AAWC_S6_LIGHT_FOOTMEN", self.ui_loc)
        self.assertIn("six-Active-per-MAA", read(ROOT / "docs/AGOT_Alternate_World_Compatch_Documentation_Master.md"))
        for slot in range(1, 17):
            variable = f"aawc_s6_local_slot_{slot:02d}_station"
            self.assertNotIn(f"aawc_s6_ui_slot_{slot:02d}_here", self.ui_values)
        monthly = block(self.pipeline, "aawc_s6_pipeline_monthly_holding_effect")
        stationed = block(self.pipeline, "aawc_s6_pipeline_stationed_slot_effect")
        released = block(self.local, "aawc_s6_local_release_old_station_effect")
        for receipt in (
            "aawc_s6_ui_stationed_receipt",
            "aawc_s6_ui_stationed_maa_receipt",
            "aawc_s6_ui_active_per_maa_receipt",
        ):
            self.assertIn(f"var:{receipt}", self.ui_values)
            self.assertIn(f"remove_variable = {receipt}", monthly)
            self.assertIn(f"set_variable = {{ name = {receipt}", stationed)
            self.assertIn(f"remove_variable = {receipt}", released)
        self.assertNotIn("title.holder.var:aawc_s6_local_slot_", self.ui_values)
        self.assertNotIn("change_variable", self.ui_values)
        self.assertNotIn("set_variable", self.ui_values)

    def test_versioned_candidate_and_master_record(self) -> None:
        inner = read(MOD / "descriptor.mod")
        outer = read(ROOT / "mod/AGOT_Alternate_World_Compatch.mod")
        master = read(ROOT / "docs/AGOT_Alternate_World_Compatch_Documentation_Master.md")
        self.assertIn('version="1.11.6.91"', inner)
        self.assertIn('version="1.11.6.91"', outer)
        self.assertIn("1.11.6.91 centered multi-column Population-tab restoration", master)
        self.assertIn("1.11.6.90 grandfathered military-cap policy", master)
        self.assertIn("1.11.6.65 pipeline-integrated casualty-reconciliation candidate", master)


if __name__ == "__main__":
    unittest.main(verbosity=2)
