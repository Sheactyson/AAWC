"""Focused source checks for the centered multi-column Population tab."""
from __future__ import annotations

import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MOD = ROOT / "mod" / "AGOT_Alternate_World_Compatch"
GUI_PATHS = (
    MOD / "gui" / "window_county_view.gui",
    MOD / "gui_folder_valyria" / "window_county_view.gui",
)
UI_VALUES = MOD / "common" / "script_values" / "aawc_stage6_military_ui_values.txt"
LOC = MOD / "localization" / "english" / "aawc_population_l_english.yml"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig")


class PopulationTabLayoutTests(unittest.TestCase):
    def test_gui_assets_are_balanced_and_center_the_population_container(self) -> None:
        for path in GUI_PATHS:
            gui = read(path)
            self.assertEqual(gui.count("{"), gui.count("}"), path)
            population = gui[gui.index("#### POPULATION ####") : gui.index("#### LEGENDS ####")]
            self.assertRegex(
                population,
                r"(?s)vbox\s*=\s*\{.*?margin_left = 12\s+margin_right = 12",
            )
            self.assertRegex(
                population,
                r'(?s)blockoverride "scrollbox_margins"\s*\{.*?margin_right = 8\s+margin_left = 8',
            )

    def test_previously_accepted_multi_column_grids_are_restored(self) -> None:
        multi_column = (
            "aawc_population_county_summary",
            "aawc_population_county_details",
            "aawc_stage2_conditions_primary",
            "aawc_stage2_conditions_secondary",
            "aawc_population_holding_summary",
            "aawc_population_holding_details",
        )
        for path in GUI_PATHS:
            population = read(path)[read(path).index("#### POPULATION ####") : read(path).index("#### LEGENDS ####")]
            for name in multi_column:
                self.assertRegex(population, rf'hbox\s*=\s*\{{\s*name = "{name}"')

        population = read(GUI_PATHS[0])[read(GUI_PATHS[0]).index("#### POPULATION ####") : read(GUI_PATHS[0]).index("#### LEGENDS ####")]
        self.assertRegex(population, r'hbox\s*=\s*\{\s*name = "aawc_stage6_military_summary"')

    def test_one_centered_combined_adult_line_replaces_the_two_old_rows(self) -> None:
        for path in GUI_PATHS:
            population = read(path)[read(path).index("#### POPULATION ####") : read(path).index("#### LEGENDS ####")]
            self.assertEqual(population.count("AAWC_COHORT_ADULT_POPULATION"), 2, path)
            self.assertIn("aawc_s6_ui_all_adults", population)
            self.assertIn("aawc_s6_ui_military_total", population)
            self.assertNotIn("AAWC_COHORT_MILITARY_TT", population)
            self.assertNotIn("AAWC_COHORT_CIVILIAN_ADULTS_TT", population)
            line = next(row for row in population.splitlines() if "AAWC_COHORT_ADULT_POPULATION')]:" in row)
            self.assertIn("(#V [FixedPointToInt", line)
            position = population.index(line)
            self.assertIn("align = center", population[position : position + 700])

    def test_adult_and_military_totals_and_hover_explanation_are_explicit(self) -> None:
        values = read(UI_VALUES)
        total = re.search(r"^aawc_s6_ui_military_total = \{(.+)\}$", values, re.MULTILINE)
        self.assertIsNotNone(total)
        for state in ("recruit", "reserve", "active"):
            self.assertIn(f"aawc_s6_ui_{state}_total", total.group(1))

        self.assertTrue(LOC.read_bytes().startswith(b"\xef\xbb\xbf"))
        loc = read(LOC)
        tooltip = next(row for row in loc.splitlines() if row.startswith(" AAWC_COHORT_ADULT_POPULATION_TT:0"))
        self.assertIn("Only young adults supply Recruit capacity.", tooltip)
        self.assertIn("All adults supply Reserve and Active capacities.", tooltip)
        self.assertIn("not added again", tooltip)
        self.assertNotIn("AAWC_COHORT_MILITARY_TT", loc)
        self.assertNotIn("AAWC_COHORT_CIVILIAN_ADULTS_TT", loc)

    def test_current_population_and_military_bindings_remain_available(self) -> None:
        shared = (
            "aawc_population_county_total",
            "aawc_population_county_expected",
            "aawc_population_county_surplus",
            "aawc_population_holding_total",
            "aawc_population_holding_expected",
            "aawc_population_holding_surplus",
            "aawc_s6_ui_all_adults",
            "aawc_s6_ui_military_total",
            "aawc_population_holding_income_component",
            "aawc_migration_holding_projected_display",
        )
        for path in GUI_PATHS:
            gui = read(path)
            population = gui[gui.index("#### POPULATION ####") : gui.index("#### LEGENDS ####")]
            for binding in shared:
                self.assertIn(binding, population, (path, binding))
            for dimension in ("sustenance", "habitation", "opportunity", "health", "security", "amenities"):
                self.assertIn(f"aawc_stage2_effective_{dimension}_value", population, (path, dimension))

        military = read(GUI_PATHS[0])
        military = military[military.index('name = "aawc_stage6_military"') : military.index("#### LEGENDS ####")]
        for state in ("recruit", "reserve", "active"):
            self.assertIn(f"aawc_s6_ui_{state}_total", military)
            self.assertIn(f"aawc_s6_ui_{state}_cap", military)
            self.assertIn(f"aawc_s6_ui_{state}_remaining", military)
        for binding in ("aawc_s6_ui_stationed", "aawc_s6_ui_stationed_maa", "aawc_s6_ui_active_per_maa"):
            self.assertIn(binding, military)

    def test_station_summary_restores_the_compact_operational_row(self) -> None:
        gui = read(GUI_PATHS[0])
        station = gui[gui.index('name = "aawc_stage6_military"') : gui.index("#### LEGENDS ####")]
        current = next(row for row in station.splitlines() if "AAWC_S6_CURRENT_MAA" in row)
        self.assertIn("AAWC_S6_ACTIVE_PER_MAA", current)
        self.assertNotIn("align = center", current)

    def test_population_localization_references_resolve(self) -> None:
        keys = set()
        for path in (MOD / "localization").rglob("*.yml"):
            keys.update(re.findall(r"^\s*([A-Za-z0-9_.-]+):\d+\s", read(path), re.MULTILINE))

        for path in GUI_PATHS:
            gui = read(path)
            population = gui[gui.index("#### POPULATION ####") : gui.index("#### LEGENDS ####")]
            references = set(re.findall(r"Localize\('(AAWC_[A-Z0-9_]+)'\)", population))
            references.update(
                re.findall(
                    r'(?:text|tooltip|tooltip_when_disabled)\s*=\s*"(AAWC_[A-Z0-9_]+)"',
                    population,
                )
            )
            self.assertFalse(references - keys, (path, sorted(references - keys)))


if __name__ == "__main__":
    unittest.main(verbosity=2)
