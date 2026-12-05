from __future__ import annotations

import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MOD = ROOT / "mod" / "AGOT_Alternate_World_Compatch"
LOCAL = MOD / "common" / "scripted_effects" / "aawc_stage6_local_maa_effects.txt"
FIXTURE = MOD / "common" / "scripted_effects" / "aawc_stage6_local_fixture_effects.txt"
DECISIONS = MOD / "common" / "decisions" / "aawc_stage6_local_fixture_decisions.txt"
POPULATION = MOD / "common" / "scripted_effects" / "aawc_population_effects.txt"
DEFINES = MOD / "common" / "defines" / "00_defines.txt"
RULES = MOD / "common" / "game_rules" / "aawc_reforging_fixture_rules.txt"
TOOLTIPS = MOD / "localization" / "replace" / "english" / "zzzz_aawc_population_maa_replenishment_l_english.yml"
POPULATION_GUI = MOD / "gui" / "window_county_view.gui"
POPULATION_LOCALIZATION = MOD / "localization" / "english" / "aawc_population_l_english.yml"
MASTER = ROOT / "docs" / "AGOT_Alternate_World_Compatch_Documentation_Master.md"
STARTUP_RESET = MOD / "common" / "scripted_effects" / "zzzz_aawc_1101_character_reset_effects.txt"
STARTUP_ONACTION = MOD / "common" / "on_action" / "agot_on_actions" / "agot_game_start.txt"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig")


def block(text: str, name: str) -> str:
    match = re.search(rf"(?m)^{re.escape(name)}\s*=\s*\{{", text)
    if not match:
        raise AssertionError(f"missing block: {name}")
    start = match.start()
    depth = 0
    opened = False
    for index in range(match.end() - 1, len(text)):
        if text[index] == "{":
            depth += 1
            opened = True
        elif text[index] == "}":
            depth -= 1
            if opened and depth == 0:
                return text[start : index + 1]
    raise AssertionError(f"unterminated block: {name}")


class Stage6LocalMaaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.local = read(LOCAL)
        cls.fixture = read(FIXTURE)
        cls.decisions = read(DECISIONS)
        cls.population = read(POPULATION)
        cls.defines = read(DEFINES)
        cls.rules = read(RULES)
        cls.tooltips = read(TOOLTIPS)
        cls.population_gui = read(POPULATION_GUI)
        cls.population_localization = read(POPULATION_LOCALIZATION)
        cls.master = read(MASTER)
        cls.startup_reset = read(STARTUP_RESET)
        cls.startup_onaction = read(STARTUP_ONACTION)

    def test_files_have_balanced_braces(self) -> None:
        for path in (LOCAL, FIXTURE, DECISIONS, STARTUP_RESET, STARTUP_ONACTION):
            text = read(path)
            self.assertEqual(text.count("{"), text.count("}"), path)

    def test_age_of_silence_player_survives_unlanded_startup_cleanup(self) -> None:
        premark = block(self.startup_onaction, "aawc_1104_lineage_safe_landless_setup")
        self.assertIn(
            "add_character_flag = aawc_1101_after_lobby_player_protected",
            premark,
        )
        self.assertIn(
            "remove_list_global_variable = { name = hc_dummies target = this }",
            premark,
        )
        self.assertLess(
            premark.index(
                "add_character_flag = aawc_1101_after_lobby_player_protected"
            ),
            premark.index("limit = { is_landless_adventurer = yes }"),
        )
        after_lobby = block(self.startup_onaction, "on_game_start_after_lobby")
        self.assertLess(
            after_lobby.index("aawc_1104_lineage_safe_landless_setup"),
            after_lobby.index("agot_on_game_start_after_lobby"),
        )
        self.assertLess(
            after_lobby.index("agot_on_game_start_after_lobby"),
            after_lobby.index("aawc_1101_final_generated_ruler_equalization"),
        )
        agot_after_lobby = block(
            self.startup_onaction, "agot_on_game_start_after_lobby"
        )
        self.assertIn("has_game_rule = aawc_age_of_silence", agot_after_lobby)
        self.assertIn("variable = hc_dummies", agot_after_lobby)
        self.assertIn("is_alive = yes", agot_after_lobby)
        self.assertIn("is_from_ruler_designer = no", agot_after_lobby)
        self.assertIn(
            "AAWC filtered AGOT house-customizer dummy cleanup for Age of Silence",
            agot_after_lobby,
        )
        cleanup = block(self.startup_reset, "aawc_1101_final_generated_ruler_equalization_effect")
        self.assertGreaterEqual(
            cleanup.count(
                "NOT = { has_character_flag = aawc_1101_after_lobby_player_protected }"
            ),
            4,
        )
        self.assertNotRegex(
            cleanup,
            r"change_global_variable\s*=\s*\{\s*name\s*=\s*aawc_1101_final_unlanded_removed",
        )
        self.assertNotIn("death = { death_reason = death_disappearance }", cleanup)

    def test_slice_is_light_footmen_only_at_documented_cost(self) -> None:
        self.assertIn("is_maa_type = light_footmen", self.local)
        self.assertIn("aawc_s6_local_slot_$SLOT$_support_cost value = 6", self.local)
        self.assertIn("COMMIT EXACT HOLDING DEBIT SIX ADD ONE", self.local)
        self.assertNotRegex(self.local, r"is_maa_type\s*=\s*(?!light_footmen\b)[a-z0-9_]+")

    def test_source_is_exact_persisted_current_station(self) -> None:
        register = block(self.local, "aawc_s6_local_register_slot_effect")
        process = block(self.local, "aawc_s6_local_process_slot_effect")
        self.assertIn("regiment_station", register)
        self.assertIn("value = scope:aawc_s6_local_current", register)
        self.assertIn("value = scope:aawc_s6_local_current_station", register)
        self.assertIn("this = scope:aawc_s6_local_owner.var:aawc_s6_local_slot_$SLOT$_station", process)
        self.assertIn("UNSTATIONED SLOT $SLOT$ RETURNED 75 PERCENT AND CLEARED OLD ALLOCATION", process)
        self.assertIn("REASSIGNED SLOT $SLOT$ OLD ALLOCATION CLOSED; NEW DEBIT DEFERRED", process)

    def test_production_source_has_no_realm_or_type_fallback(self) -> None:
        forbidden = (
            "every_held_title",
            "every_sub_realm",
            "every_realm",
            "capital_county",
            "aawc_population_maa_source",
            "random_county",
        )
        for token in forbidden:
            self.assertNotIn(token, self.local)

    def test_only_young_and_older_adult_bands_are_classified(self) -> None:
        classify = block(self.local, "aawc_s6_local_fund_one_light_footman_effect")
        for band in (
            "15_19", "20_24", "25_29", "30_34", "35_39",
            "40_44", "45_49", "50_54", "55_59",
        ):
            self.assertIn(f"aawc_reforging_cohort_age_{band}", classify)
        for forbidden in ("00_04", "05_09", "10_14", "60_plus"):
            self.assertNotIn(f"aawc_reforging_cohort_age_{forbidden}", classify)

    def test_classification_preserves_parent_cohorts(self) -> None:
        classify = block(self.local, "aawc_s6_local_classify_band_effect")
        fund = block(self.local, "aawc_s6_local_fund_one_light_footman_effect")
        self.assertIn("aawc_reforging_cohort_classify_military_effect", classify)
        self.assertNotIn("change_variable = { name = $BAND$", classify)
        self.assertNotIn("aawc_reforging_cohort_debit_effect", fund)
        self.assertNotIn("aawc_reforging_cohort_death_effect", fund)

    def test_young_and_older_caps_are_separate(self) -> None:
        fund = block(self.local, "aawc_s6_local_fund_one_light_footman_effect")
        self.assertIn("aawc_s6_young_capacity_pct", fund)
        self.assertIn("aawc_s6_older_capacity_pct", fund)
        self.assertIn("aawc_reforging_ui_young_adults_military", fund)
        self.assertIn("aawc_reforging_ui_older_adults_military", fund)

    def test_first_packet_floor_is_local_bounded_and_only_for_an_empty_overlay(self) -> None:
        fund = block(self.local, "aawc_s6_local_fund_one_light_footman_effect")
        self.assertIn("var:aawc_s6_local_total_room < 6", fund)
        self.assertIn("var:aawc_s6_local_military_in_use = 0", fund)
        self.assertIn("var:aawc_s6_local_total_available >= 6", fund)
        self.assertIn("aawc_s6_local_young_available", fund)
        self.assertIn("aawc_s6_local_older_available", fund)
        self.assertIn("aawc_s6_local_total_room value = 6", fund)
        self.assertNotIn("scope:aawc_s6_local_owner.var:aawc_population", fund)

        # Exact production values from the retained normal-play failure save:
        # 41 young, 25 older, 5%/2% => 2 + 0 whole cap room. The discrete
        # first packet is permitted once, but not after any military overlay
        # already exists.
        young_room = int(41 * 0.05)
        older_room = int(25 * 0.02)
        available = 41 + 25
        first_packet_room = 6 if young_room + older_room < 6 and available >= 6 else young_room + older_room
        later_room = young_room + older_room
        self.assertEqual(6, first_packet_room)
        self.assertEqual(2, later_room)

    def test_one_full_local_charge_precedes_one_troop_add(self) -> None:
        process = block(self.local, "aawc_s6_local_attempt_training_credit_effect")
        self.assertIn("has_variable = aawc_s6_local_last_classified", process)
        classified = process.index("var:aawc_s6_local_last_classified = 6")
        receipt = process.index("aawc_s6_local_slot_$SLOT$_supported_troops add = 1")
        troop = process.index("change_maa_troops_count = 1")
        self.assertLess(classified, receipt)
        self.assertLess(receipt, troop)

    def test_training_credit_consumes_rate_but_not_capacity(self) -> None:
        process = block(self.local, "aawc_s6_local_fund_matched_station_effect")
        self.assertIn("aawc_s6_young_training_rate_x100", process)
        self.assertIn("aawc_s6_older_training_rate_x100", process)
        self.assertIn("aawc_s6_local_slot_$SLOT$_training_credit", process)
        self.assertNotIn("capacity_pct multiply = 0.01", process)
        self.assertEqual(3, process.count("aawc_s6_local_attempt_training_credit_effect"))

    def test_normal_rate_scale_restores_lost_fixed_point_thousandth(self) -> None:
        process = block(self.local, "aawc_s6_local_fund_matched_station_effect")
        scale = process.index("aawc_s6_local_training_rate_copy_x100 multiply = 0.01")
        restore = process.index("aawc_s6_local_training_rate_copy_x100 add = 0.001")
        credit = process.index(
            "aawc_s6_local_slot_$SLOT$_training_credit add = var:aawc_s6_local_training_rate_copy_x100"
        )
        self.assertLess(scale, restore)
        self.assertLess(restore, credit)

    def test_uncharged_increase_is_removed_and_exact_unraised_loss_reconciles(self) -> None:
        process = block(self.local, "aawc_s6_local_fund_matched_station_effect")
        self.assertIn("aawc_s6_local_uncharged_count > 0", process)
        self.assertIn("change_maa_troops_count = { value = scope:aawc_s6_local_owner.var:aawc_s6_local_uncharged_count multiply = -1 }", process)
        self.assertIn("aawc_s6_local_uncharged_count < 0", process)
        self.assertIn("scope:aawc_s6_local_current = { is_raised = no }", process)
        self.assertIn("save_scope_as = aawc_s6_casualty_owner", process)
        self.assertIn("name = aawc_s6_local_detected_loss value = var:aawc_s6_local_slot_$SLOT$_supported_troops", process)
        self.assertIn("scope:aawc_s6_local_current.maa_current_troops_count multiply = -1", process)
        self.assertIn("aawc_s6_casualty_required_adults multiply = var:aawc_s6_local_slot_$SLOT$_support_cost", process)
        self.assertIn("aawc_s6_casualty_reconcile_exact_slot_loss_effect = { SLOT = $SLOT$ }", process)
        self.assertIn("NOT = { has_variable = aawc_s6_local_slot_$SLOT$_loss_reconciled_this_pulse }", process)
        self.assertIn("remove_variable = aawc_s6_local_slot_$SLOT$_loss_reconciled_this_pulse", process)
        self.assertIn("maa_current_troops_count = scope:aawc_s6_local_owner.var:aawc_s6_local_slot_$SLOT$_supported_troops", process)
        self.assertIn("REFUSED AMBIGUOUS COUNT OR RAISED STATE", process)

    def test_lifecycle_closes_exact_old_station_once_and_rebinds_exact_new_station(self) -> None:
        process = block(self.local, "aawc_s6_local_process_slot_effect")
        release = block(self.local, "aawc_s6_local_release_old_station_effect")
        band = block(self.local, "aawc_s6_local_release_slot_band_effect")
        self.assertIn("scope:aawc_s6_local_owner.var:aawc_s6_local_slot_$SLOT$_station", process)
        self.assertIn("remove_variable = aawc_s6_local_slot_$SLOT$_station", process)
        self.assertIn("value = scope:aawc_s6_local_current_station", process)
        self.assertIn("NEW DEBIT DEFERRED", process)
        self.assertIn("REPEATED UNSTATIONED SLOT $SLOT$ NO SECOND RETURN", process)
        self.assertEqual(release.count("aawc_s6_local_release_slot_band_effect"), 9)
        self.assertIn("aawc_s6_reserve_age_$AGE$", band)
        self.assertIn("aawc_s6_reserve_total", band)
        self.assertIn("aawc_s6_active_total", band)
        self.assertNotIn("aawc_reforging_cohort_release_military_effect", band)
        self.assertNotIn("aawc_reforging_cohort_death_effect", band)
        self.assertIn("aawc_s6_local_slot_$SLOT$_supported_troops value = 0", release)
        self.assertIn("aawc_s6_local_lifecycle_closures add = 1", release)

    def test_per_band_allocations_are_persisted_and_fixture_clears_them(self) -> None:
        fund = block(self.local, "aawc_s6_local_attempt_training_credit_effect")
        copy = block(self.local, "aawc_s6_local_copy_commit_age_effect")
        clear = block(self.fixture, "aawc_s6_local_fixture_clear_slot_effect")
        for age in ("15_19", "20_24", "25_29", "30_34", "35_39", "40_44", "45_49", "50_54", "55_59"):
            self.assertIn(
                f"aawc_s6_local_copy_commit_age_effect = {{ SLOT = $SLOT$ AGE = {age} }}",
                fund,
            )
            self.assertIn(f"aawc_s6_local_slot_$SLOT$_alloc_age_{age}", clear)
        self.assertNotIn(
            "add = scope:aawc_s6_local_current_station.var:aawc_s6_local_commit_age_",
            fund,
        )
        for threshold in range(1, 7):
            self.assertIn(
                f"scope:aawc_s6_local_current_station.var:aawc_s6_local_commit_age_$AGE$ >= {threshold}",
                copy,
            )
        self.assertEqual(
            copy.count("aawc_s6_local_slot_$SLOT$_alloc_age_$AGE$ add = 1"),
            6,
        )

    def test_unregistered_unstationed_regiment_is_zeroed_without_a_source_fallback(self) -> None:
        processor = block(self.local, "aawc_s6_local_process_character_effect")
        self.assertIn("NOT = { exists = regiment_station }", processor)
        self.assertIn("change_maa_troops_count = { value = maa_current_troops_count multiply = -1 }", processor)
        self.assertIn("REFUSED UNREGISTERED UNSTATIONED AND REMOVED UNCHARGED TROOPS", processor)
        self.assertIn("aawc_population_maa_replenishment_cost_light_footmen:0 \"#Y Local Support Cost:#! @soldier_icon! #high 6#! eligible adults per supported soldier\"", self.tooltips)

    def test_native_starting_strength_is_zero_and_refill_define_is_valid(self) -> None:
        self.assertRegex(self.defines, r"(?m)^\s*REGIMENT_MONTHLY_MAA_REINFORCE_SPEED\s*=\s*0\.1\b")
        self.assertNotRegex(self.defines, r"(?m)^\s*REGIMENT_MONTHLY_MAA_REINFORCE_SPEED\s*=\s*0\.0\b")
        self.assertRegex(self.defines, r"(?m)^\s*REGIMENT_MAA_STARTING_COUNT\s*=\s*0\b")

    def test_population_tab_exposes_exact_station_military_and_civilian_adults(self) -> None:
        for value in (
            "aawc_reforging_ui_young_adults_military",
            "aawc_reforging_ui_older_adults_military",
            "aawc_reforging_ui_young_adults_civilian",
            "aawc_reforging_ui_older_adults_civilian",
        ):
            self.assertIn(value, self.population_gui)
        self.assertIn("@soldier_icon!", self.population_gui)
        self.assertIn("AAWC_COHORT_MILITARY_TT", self.population_gui)
        self.assertIn("AAWC_COHORT_CIVILIAN_ADULTS_TT", self.population_gui)
        self.assertIn("six eligible adults", self.population_localization.lower())
        self.assertIn("another holding cannot supply", self.population_localization.lower())

    def test_legacy_owner_wide_path_excludes_migrated_type(self) -> None:
        legacy = block(self.population, "aawc_population_apply_monthly_maa_reinforcement_character_effect")
        self.assertGreaterEqual(legacy.count("NOT = { is_maa_type = light_footmen }"), 3)
        monthly = block(self.population, "aawc_population_apply_monthly_growth_character_effect")
        self.assertLess(
            monthly.index("aawc_s6_local_monthly_character_effect = yes"),
            monthly.index("aawc_population_apply_monthly_maa_reinforcement_character_effect = yes"),
        )

    def test_receipts_and_monthly_lease_prevent_double_charge(self) -> None:
        process = block(self.local, "aawc_s6_local_process_slot_effect")
        monthly = block(self.local, "aawc_s6_local_monthly_character_effect")
        self.assertIn("NOT = { has_character_flag = aawc_s6_local_slot_$SLOT$_processed }", process)
        self.assertIn("add_character_flag = aawc_s6_local_slot_$SLOT$_processed", process)
        self.assertIn("NOT = { has_variable = aawc_s6_local_pulse_recent }", monthly)
        self.assertIn("days = 27", monthly)
        self.assertIn("REFUSED DUPLICATE MONTHLY PULSE", monthly)

    def test_fixture_is_default_off_player_only_and_not_a_production_caller(self) -> None:
        self.assertIn("default = aawc_reforging_fixtures_disabled", self.rules)
        self.assertIn("has_game_rule = aawc_reforging_disposable_fixtures", self.fixture)
        self.assertIn("is_ai = no", self.fixture)
        self.assertIn("has_game_rule = aawc_reforging_disposable_fixtures", self.decisions)
        self.assertNotIn("aawc_s6_local_fixture_", self.population)

    def test_fixture_covers_two_holdings_repeat_depletion_and_snapshots(self) -> None:
        for token in (
            "aawc_s6_fixture_province_a",
            "aawc_s6_fixture_province_b",
            "aawc_s6_local_fixture_repeat_effect",
            "aawc_s6_local_fixture_deplete_b_effect",
            "aawc_s6_local_fixture_snapshot_effect",
        ):
            self.assertIn(token, self.fixture)
        self.assertEqual(self.fixture.count("create_maa_regiment = { type = light_footmen"), 2)
        self.assertIn("random_held_title", self.fixture)
        self.assertIn("random_in_de_jure_hierarchy", self.fixture)
        self.assertNotIn("aawc_s6_fixture_holding_count", self.fixture)
        self.assertIn("tier = tier_barony", self.fixture)
        self.assertIn(
            "title_province = { NOT = { this = scope:aawc_s6_fixture_province_a_scope } }",
            self.fixture,
        )
        self.assertIn(
            "if = { limit = { has_holding = no } set_holding_type = tribal_holding }",
            self.fixture,
        )
        self.assertIn("PREPARED TWO EXACT HOLDINGS IN ONE DIRECT COUNTY", self.fixture)

    def test_master_records_candidate_without_claiming_stage_completion(self) -> None:
        self.assertIn("1.11.6.18 audited building channels", self.master)
        self.assertIn("six eligible adults per supported soldier", self.master)
        self.assertIn("not Stage 6 completion", self.master)


if __name__ == "__main__":
    unittest.main(verbosity=2)
