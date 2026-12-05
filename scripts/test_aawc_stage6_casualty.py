from __future__ import annotations

import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MOD = ROOT / "mod" / "AGOT_Alternate_World_Compatch"
EFFECTS = MOD / "common" / "scripted_effects" / "aawc_stage6_casualty_effects.txt"
ON_ACTIONS = MOD / "common" / "on_action" / "aawc_stage6_casualty_on_actions.txt"
FIXTURE = MOD / "common" / "scripted_effects" / "aawc_stage6_local_fixture_effects.txt"
DECISIONS = MOD / "common" / "decisions" / "aawc_stage6_local_fixture_decisions.txt"
LOCAL = MOD / "common" / "scripted_effects" / "aawc_stage6_local_maa_effects.txt"
PIPELINE = MOD / "common" / "scripted_effects" / "aawc_stage6_military_pipeline_effects.txt"
MASTER = ROOT / "docs" / "AGOT_Alternate_World_Compatch_Documentation_Master.md"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig")


def block(text: str, name: str) -> str:
    match = re.search(rf"(?m)^{re.escape(name)}\s*=\s*\{{", text)
    if not match:
        raise AssertionError(f"missing block: {name}")
    depth = 0
    for index in range(match.end() - 1, len(text)):
        if text[index] == "{":
            depth += 1
        elif text[index] == "}":
            depth -= 1
            if depth == 0:
                return text[match.start() : index + 1]
    raise AssertionError(f"unterminated block: {name}")


class Stage6CasualtyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.effects = read(EFFECTS)
        cls.on_actions = read(ON_ACTIONS)
        cls.fixture = read(FIXTURE)
        cls.decisions = read(DECISIONS)
        cls.local = read(LOCAL)
        cls.pipeline = read(PIPELINE)
        cls.master = read(MASTER)

    def test_files_have_balanced_braces(self) -> None:
        for path in (EFFECTS, ON_ACTIONS, FIXTURE, DECISIONS):
            text = read(path)
            self.assertEqual(text.count("{"), text.count("}"), path)

    def test_endpoint_guard_executes_before_troop_reads(self):
        process = block(self.effects, "aawc_s6_casualty_process_slot_effect")
        self.assertLess(process.index("aawc_s6_casualty_validate_endpoint_effect"), process.index("maa_current_troops_count"))
        for name in ("capture_army", "capture_late_army"):
            self.assertIn("save_scope_as = aawc_s6_casualty_army", block(self.effects, "aawc_s6_casualty_" + name + "_effect"))
        self.assertIn("remove_variable = aawc_s6_casualty_slot_$SLOT$_army", block(self.effects, "aawc_s6_casualty_close_slot_effect"))

    def test_source_endpoint_guard_rejects_delayed_and_ambiguous_membership(self):
        # Execute the actual helper AST on a tiny explicit scope graph. This is
        # regression evidence, not a model of CK3 scope lifetime or native proof.
        from test_aawc_cohort_bounded_arithmetic import parse
        from validate_aawc_reforging_stage1_cohort_engine import definition_body
        source = definition_body(self.effects, "aawc_s6_casualty_validate_endpoint_effect").replace("$SLOT$", "01")
        tree = parse(source)
        prefix = "aawc_s6_casualty_slot_01_"
        for case in ("valid", "delayed", "dead_side", "dead_army", "legacy", "other_battle", "other_side", "other_army", "recreated", "disbanded", "duplicate", "transferred", "preinvalid"):
            with self.subTest(case=case):
                battle = {}; regiment = {}; side = {"combat": battle}
                army = {"involved_combat_side": side, "every_army_maa_regiment": [regiment]}
                owner = {prefix+"army": army, prefix+"side": side, prefix+"regiment": regiment,
                         "every_army": [army], "aawc_s6_casualty_slot_valid": 1}
                if case == "delayed": army.pop("involved_combat_side")
                if case == "dead_side": owner[prefix+"side"] = None
                if case == "dead_army": owner[prefix+"army"] = None
                if case == "legacy": owner.pop(prefix+"army")
                if case == "other_battle": side["combat"] = {}
                if case == "other_side": army["involved_combat_side"] = {"combat": battle}
                if case == "other_army": owner[prefix+"army"] = {}
                if case == "recreated": army["every_army_maa_regiment"] = [{}]
                if case == "disbanded": army["every_army_maa_regiment"] = []
                if case == "duplicate": army["every_army_maa_regiment"] = [regiment, regiment]
                if case == "transferred": owner["every_army"] = []
                if case == "preinvalid": owner["aawc_s6_casualty_slot_valid"] = 0
                scopes = {"aawc_s6_casualty_owner": owner, "aawc_s6_casualty_end_battle": battle}
                def value(x, node):
                    if x == "this": return node
                    if x.startswith("scope:"):
                        key, _, var = x[6:].partition(".var:")
                        return scopes[key].get(var) if var else scopes[key]
                    if x.startswith("var:"): return node.get(x[4:])
                    if x.isdigit(): return int(x)
                    return node.get(x)
                def condition(items, node):
                    results = []
                    for k, op, v in items:
                        assert op == "="
                        if k == "NOT": result = not condition(v, node)
                        elif k == "exists": result = value(v, node) is not None
                        elif isinstance(v, list):
                            target = value(k, node)
                            result = target is not None and condition(v, target)
                        else:
                            a, b = value(k, node), value(v, node)
                            result = a is b if isinstance(a, dict) or isinstance(b, dict) else a == b
                        results.append(result)
                    return all(results)
                def run(items, node):
                    for k, op, v in items:
                        if k == "if":
                            if condition(next(x for n,_,x in v if n == "limit"), node): run([x for x in v if x[0] != "limit"], node)
                        elif k in ("set_variable", "change_variable"):
                            args = {n:x for n,_,x in v}; name = args["name"]
                            node[name] = value(args["value"], node) if k == "set_variable" else node[name] + value(args["add"], node)
                        elif k == "remove_variable": node.pop(v, None)
                        elif k in ("every_army", "every_army_maa_regiment"):
                            for target in node[k]:
                                if condition(next(x for n,_,x in v if n == "limit"), target): run([x for x in v if x[0] != "limit"], target)
                        elif k.startswith("scope:"): run(v, value(k, node))
                        else: raise AssertionError(k)
                run(tree, owner)
                self.assertEqual(owner["aawc_s6_casualty_slot_valid"], int(case == "valid"))
                self.assertNotIn("aawc_s6_casualty_endpoint_matches", owner)

    def test_exact_build_uses_estimator_not_direct_casualty_claim(self) -> None:
        self.assertIn("ESTIMATE", self.effects)
        self.assertIn("no direct per-regiment casualty", self.effects)
        self.assertNotIn("direct death", self.effects.lower())

    def test_start_late_and_winner_only_hooks(self) -> None:
        self.assertIn("on_combat_start", self.on_actions)
        self.assertIn("on_combat_unit_join_side", self.on_actions)
        self.assertIn("on_combat_end_winner", self.on_actions)
        self.assertNotIn("on_combat_end_loser", self.on_actions)
        start = block(self.effects, "aawc_s6_casualty_on_combat_start_effect")
        self.assertIn("combat_attacker", start)
        self.assertIn("combat_defender", start)
        self.assertIn("exists = combat_war", start)

    def test_start_capture_filters_exact_army_side(self) -> None:
        capture = block(self.effects, "aawc_s6_casualty_capture_start_side_effect")
        self.assertIn("every_ruler", capture)
        self.assertNotIn("every_war_participant", capture)
        self.assertIn("every_army", capture)
        self.assertIn("involved_combat_side = { this = scope:aawc_s6_casualty_side }", capture)
        army = block(self.effects, "aawc_s6_casualty_capture_army_effect")
        self.assertIn("every_army_maa_regiment", army)
        self.assertIn("regiment_owner", army)

    def test_late_join_uses_joining_army_and_join_count(self) -> None:
        late = block(self.effects, "aawc_s6_casualty_on_late_join_effect")
        self.assertIn("scope:army", late)
        self.assertIn("combat = { save_scope_as = aawc_s6_casualty_battle }", late)
        self.assertIn("aawc_s6_casualty_capture_late_army_effect", late)
        late_army = block(self.effects, "aawc_s6_casualty_capture_late_army_effect")
        self.assertIn("aawc_s6_casualty_capture_late_context", late_army)
        self.assertNotIn("aawc_s6_casualty_late_marker", self.effects)
        self.assertLess(late_army.index("set_variable = { name = aawc_s6_casualty_capture_late_context"), late_army.index("aawc_s6_casualty_capture_regiment_effect = yes"))
        self.assertGreater(late_army.index("remove_variable = aawc_s6_casualty_capture_late_context"), late_army.index("aawc_s6_casualty_capture_regiment_effect = yes"))
        capture = block(self.effects, "aawc_s6_casualty_capture_slot_effect")
        self.assertIn("maa_current_troops_count", capture)
        self.assertIn("scope:aawc_s6_casualty_battle = { has_variable = aawc_s6_casualty_battle_token }", capture)
        self.assertIn("aawc_s6_casualty_slot_$SLOT$_battle_token value = scope:aawc_s6_casualty_battle.var:aawc_s6_casualty_battle_token", capture)
        self.assertIn("CAPTURED LATE JOIN EXACT REGIMENT AT JOIN COUNT", capture)

    def test_identity_never_matches_by_type_or_position(self) -> None:
        capture = block(self.effects, "aawc_s6_casualty_capture_slot_effect")
        self.assertIn("this = scope:aawc_s6_casualty_owner.var:aawc_s6_local_slot_$SLOT$_regiment", capture)
        self.assertIn("regiment_owner = { this = scope:aawc_s6_casualty_owner }", capture)
        self.assertIn("regiment_station = { this = scope:aawc_s6_casualty_owner.var:aawc_s6_local_slot_$SLOT$_station }", capture)
        self.assertNotIn("owner plus type", self.effects.lower())
        self.assertNotIn("enumeration position", self.effects.lower())

    def test_end_rejects_changed_identity_station_max_support_or_lifecycle(self) -> None:
        process = block(self.effects, "aawc_s6_casualty_process_slot_effect")
        for token in (
            "has_variable = aawc_s6_local_slot_$SLOT$_regiment",
            "has_variable = aawc_s6_local_slot_$SLOT$_lifecycle_state",
            "has_variable = aawc_s6_casualty_slot_$SLOT$_entry_lifecycle",
            "aawc_s6_casualty_slot_$SLOT$_invalid",
            "aawc_s6_local_slot_$SLOT$_supported_troops = var:aawc_s6_casualty_slot_$SLOT$_entry_supported",
            "aawc_s6_local_slot_$SLOT$_lifecycle_state = var:aawc_s6_casualty_slot_$SLOT$_entry_lifecycle",
            "maa_max_troops_count = scope:aawc_s6_casualty_owner.var:aawc_s6_casualty_slot_$SLOT$_entry_max",
            "maa_current_troops_count <= scope:aawc_s6_casualty_owner.var:aawc_s6_casualty_slot_$SLOT$_entry_count",
        ):
            self.assertIn(token, process)

    def test_active_slot_initializes_lifecycle_before_casualty_capture(self) -> None:
        register = block(self.local, "aawc_s6_local_register_slot_effect")
        self.assertIn("aawc_s6_local_slot_$SLOT$_lifecycle_state value = 1", register)
        capture = block(self.effects, "aawc_s6_casualty_capture_slot_effect")
        self.assertIn("has_variable = aawc_s6_local_slot_$SLOT$_lifecycle_state", capture)
        self.assertIn("var:aawc_s6_local_slot_$SLOT$_lifecycle_state = 1", capture)

    def test_missing_values_are_guarded_before_comparison(self) -> None:
        process = block(self.effects, "aawc_s6_casualty_process_slot_effect")
        guard = process.index("NOT = { has_variable = aawc_s6_casualty_slot_$SLOT$_entry_lifecycle }")
        compare = process.index("aawc_s6_local_slot_$SLOT$_lifecycle_state = var:aawc_s6_casualty_slot_$SLOT$_entry_lifecycle")
        self.assertLess(guard, compare)
        self.assertNotIn("var:aawc_s6_casualty_estimated_loss <= 0", process)

    def test_positive_delta_formula_and_supported_cap(self) -> None:
        process = block(self.effects, "aawc_s6_casualty_process_slot_effect")
        self.assertIn("name = aawc_s6_casualty_estimated_loss value = var:aawc_s6_casualty_slot_$SLOT$_entry_count", process)
        self.assertIn("scope:aawc_s6_casualty_regiment.maa_current_troops_count multiply = -1", process)
        self.assertIn("aawc_s6_casualty_estimated_loss > 0", process)
        self.assertIn("aawc_s6_casualty_estimated_loss <= var:aawc_s6_local_slot_$SLOT$_supported_troops", process)

    def test_release_clamps_preserve_positive_packets(self):
        # Execute the source arithmetic against independent lower-bound cases.
        # This catches the live .42 failure: max=0 erased every positive take.
        from test_aawc_cohort_bounded_arithmetic import parse, SourceVM, S
        vm = SourceVM.__new__(SourceVM)
        vm.vars, vm.values, vm.constants = {}, {}, {}
        for name in ("preflight", "commit"):
            body = block(self.effects, "aawc_s6_casualty_" + name + "_band_effect")
            expression = re.search(r"name = aawc_s6_casualty_band_take value = \{([^{}]+)\}", body)[1]
            for amount, expected in ((-1, 0), (0, 0), (1, 1), (12, 12), (192, 192)):
                with self.subTest(helper=name, amount=amount):
                    vm.vars["aawc_s6_casualty_band_take"] = amount * S
                    self.assertEqual(vm.value(parse(expression)), expected * S)

    def test_preflight_prevents_partial_population_mutation(self) -> None:
        process = block(self.effects, "aawc_s6_casualty_process_slot_effect")
        preflight = block(self.effects, "aawc_s6_casualty_preflight_band_effect")
        commit = block(self.effects, "aawc_s6_casualty_commit_band_effect")
        self.assertIn("aawc_s6_casualty_preflight_valid", preflight)
        self.assertIn("aawc_s6_casualty_preflight_result = 1", process)
        self.assertLess(process.index("aawc_s6_casualty_preflight_band_effect"), process.index("aawc_s6_casualty_commit_loss_effect"))
        self.assertIn("value = var:aawc_s6_casualty_band_take min = 0 floor = yes", preflight)
        self.assertIn("value = var:aawc_s6_casualty_band_take min = 0 floor = yes", commit)
        self.assertNotIn("value = var:aawc_s6_casualty_band_take max = 0", preflight)
        self.assertNotIn("value = var:aawc_s6_casualty_band_take max = 0", commit)

    def test_absent_zero_ledgers_are_skipped_but_inconsistent_nonzero_ledgers_fail_closed(self) -> None:
        preflight = block(self.effects, "aawc_s6_casualty_preflight_band_effect")
        commit = block(self.effects, "aawc_s6_casualty_commit_band_effect")
        ledger_guard = "scope:aawc_s6_casualty_owner = { has_variable = aawc_s6_local_slot_$SLOT$_alloc_$LEDGER$ }"
        self.assertIn(ledger_guard, preflight)
        self.assertIn(ledger_guard, commit)
        self.assertIn("var:aawc_s6_casualty_band_take > 0", preflight)
        self.assertIn("NOT = { has_variable = $MILITARY$ }", preflight)
        self.assertIn("set_variable = { name = aawc_s6_casualty_preflight_valid value = 0 }", preflight)
        self.assertLess(preflight.index(ledger_guard), preflight.index("NOT = { has_variable = $MILITARY$ }"))

    def test_all_eligible_bands_release_and_death_at_exact_half(self) -> None:
        commit = block(self.effects, "aawc_s6_casualty_commit_loss_effect")
        for age in ("15_19", "20_24", "25_29", "30_34", "35_39", "40_44", "45_49", "50_54", "55_59"):
            self.assertIn(f"LEDGER = age_{age}", commit)
        band = block(self.effects, "aawc_s6_casualty_commit_band_effect")
        self.assertIn("multiply = 0.5", band)
        self.assertIn("aawc_s6_casualty_half_carry", band)
        self.assertIn("aawc_reforging_cohort_release_military_effect", band)
        self.assertIn("aawc_reforging_cohort_death_effect", band)
        self.assertIn("aawc_s6_casualty_returned_total", band)
        self.assertIn("aawc_s6_casualty_dead_total", band)

    def test_exact_holding_allocation_and_supported_count_are_reduced(self) -> None:
        process = block(self.effects, "aawc_s6_casualty_process_slot_effect")
        band = block(self.effects, "aawc_s6_casualty_commit_band_effect")
        self.assertIn("var:aawc_s6_casualty_slot_$SLOT$_station = { aawc_s6_casualty_commit_loss_effect", process)
        self.assertIn("aawc_s6_local_slot_$SLOT$_alloc_$LEDGER$", band)
        self.assertIn("aawc_s6_local_slot_$SLOT$_$BUCKET$_alloc", band)
        self.assertIn("aawc_s6_local_slot_$SLOT$_supported_troops", process)

    def test_monthly_exact_slot_loss_reuses_full_preflight_and_blocks_same_pulse_refill(self) -> None:
        reconcile = block(self.effects, "aawc_s6_casualty_reconcile_exact_slot_loss_effect")
        matched = block(self.pipeline, "aawc_s6_pipeline_stationed_slot_effect")
        for age in ("15_19", "20_24", "25_29", "30_34", "35_39", "40_44", "45_49", "50_54", "55_59"):
            self.assertIn(f"AGE = {age}", reconcile)
            self.assertIn(f"LEDGER = age_{age}", reconcile)
        self.assertIn("aawc_s6_casualty_check_expected multiply = 6", reconcile)
        self.assertLess(
            reconcile.index("aawc_s6_casualty_preflight_band_effect"),
            reconcile.index("aawc_s6_casualty_commit_loss_effect"),
        )
        self.assertIn("aawc_s6_local_slot_$SLOT$_supported_troops", reconcile)
        self.assertIn("aawc_s6_casualty_estimated_losses_total", reconcile)
        self.assertIn("aawc_s6_casualty_commits_total add = 1", reconcile)
        self.assertIn("aawc_s6_local_slot_$SLOT$_loss_reconciled_this_pulse value = 1", reconcile)
        self.assertIn("aawc_s6_pipeline_uncharged < 0", matched)
        self.assertIn("aawc_s6_casualty_required_adults multiply = var:aawc_s6_local_slot_$SLOT$_support_cost", matched)
        self.assertIn("NOT = { has_variable = aawc_s6_local_slot_$SLOT$_loss_reconciled_this_pulse }", matched)
        self.assertIn("remove_variable = aawc_s6_local_slot_$SLOT$_loss_reconciled_this_pulse", matched)

    def test_exact_loss_preflight_accepts_only_bounded_partial_active_remainder(self) -> None:
        reconcile = block(self.effects, "aawc_s6_casualty_reconcile_exact_slot_loss_effect")
        self.assertIn("aawc_s6_casualty_check_expected multiply = 6", reconcile)
        self.assertIn("aawc_s6_casualty_check_ceiling add = 6", reconcile)
        self.assertIn("aawc_s6_casualty_check_young < var:aawc_s6_casualty_check_expected", reconcile)
        self.assertIn("aawc_s6_casualty_check_young >= var:aawc_s6_casualty_check_ceiling", reconcile)
        for supported, allocation, valid in (
            (4, 23, False), (4, 24, True), (4, 25, True),
            (4, 29, True), (4, 30, False),
        ):
            with self.subTest(supported=supported, allocation=allocation):
                self.assertEqual(valid, supported * 6 <= allocation < supported * 6 + 6)

    def test_one_light_footman_loss_is_six_active_three_reserve_three_dead(self) -> None:
        support_cost = 6
        active_removed = support_cost
        reserve_returned = active_removed // 2
        dead = active_removed - reserve_returned
        self.assertEqual(6, active_removed)
        self.assertEqual(3, reserve_returned)
        self.assertEqual(3, dead)
        band = block(self.effects, "aawc_s6_casualty_commit_band_effect")
        self.assertIn("multiply = 0.5", band)
        self.assertIn("aawc_s6_active_total", band)
        self.assertIn("aawc_s6_reserve_total", band)

    def test_receipt_closes_once_and_persists_sequence(self) -> None:
        close = block(self.effects, "aawc_s6_casualty_close_slot_effect")
        self.assertIn("aawc_s6_casualty_slot_$SLOT$_last_receipt", close)
        self.assertIn("aawc_s6_casualty_slot_$SLOT$_sequence", close)
        self.assertIn("remove_variable = aawc_s6_casualty_slot_$SLOT$_active", close)
        self.assertIn("remove_variable = aawc_s6_casualty_slot_$SLOT$_end_seen", close)
        process = block(self.effects, "aawc_s6_casualty_process_slot_effect")
        self.assertIn("has_variable = aawc_s6_casualty_slot_$SLOT$_active", process)
        self.assertIn("has_variable = aawc_s6_casualty_slot_$SLOT$_end_seen", process)

    def test_end_boundary_matches_engine_retained_combat_token(self) -> None:
        capture = block(self.effects, "aawc_s6_casualty_capture_slot_effect")
        end_owner = block(self.effects, "aawc_s6_casualty_mark_end_owner_effect")
        end_slot = block(self.effects, "aawc_s6_casualty_mark_end_slot_effect")
        end = block(self.effects, "aawc_s6_casualty_on_combat_end_effect")
        self.assertIn("exists = scope:aawc_s6_casualty_battle", capture)
        self.assertIn("aawc_s6_casualty_slot_$SLOT$_battle_token value = scope:aawc_s6_casualty_battle.var:aawc_s6_casualty_battle_token", capture)
        self.assertIn("combat = { save_scope_as = aawc_s6_casualty_end_battle }", end)
        start = block(self.effects, "aawc_s6_casualty_on_combat_start_effect")
        self.assertIn("set_global_variable = { name = aawc_s6_casualty_battle_sequence value = 0 }", start)
        self.assertIn("change_global_variable = { name = aawc_s6_casualty_battle_sequence add = 1 }", start)
        self.assertIn("set_variable = { name = aawc_s6_casualty_battle_token value = global_var:aawc_s6_casualty_battle_sequence }", start)
        self.assertIn("aawc_s6_casualty_mark_end_slot_effect", end_owner)
        self.assertIn("var:aawc_s6_casualty_slot_$SLOT$_battle_token = scope:aawc_s6_casualty_end_battle.var:aawc_s6_casualty_battle_token", end_slot)
        self.assertIn("aawc_s6_casualty_slot_$SLOT$_end_seen", end_slot)
        self.assertIn("MATCHED IDENTIFIED COMBAT TOKEN AT END", end_slot)
        self.assertNotIn("aawc_s6_casualty_mark_end_side_effect", self.effects)
        self.assertNotIn("this = scope:aawc_s6_casualty_owner.var:aawc_s6_casualty_slot_$SLOT$_side", block(self.effects, "aawc_s6_casualty_process_slot_effect"))

    def test_noncombat_drop_has_no_casualty_caller(self) -> None:
        drop = block(self.fixture, "aawc_s6_local_fixture_noncombat_drop_effect")
        self.assertIn("change_maa_troops_count = -1", drop)
        self.assertIn("NOT = { has_variable = aawc_s6_casualty_slot_01_active }", drop)
        self.assertNotIn("aawc_s6_casualty_commit", drop)
        self.assertNotIn("aawc_reforging_cohort_release_military_effect", drop)
        self.assertIn("aawc_s6_local_fixture_noncombat_drop_decision", self.decisions)

    def test_retained_fixture_adapter_is_exact_reconciled_and_population_neutral(self) -> None:
        adapt = block(self.fixture, "aawc_s6_local_fixture_adapt_retained_slot_effect")
        wrapper = block(self.fixture, "aawc_s6_local_fixture_adapt_retained_slots_effect")
        self.assertIn("has_game_rule = aawc_reforging_disposable_fixtures", wrapper)
        self.assertIn("regiment_owner = { this = scope:aawc_s6_fixture_owner }", adapt)
        self.assertIn("regiment_station = { this = scope:aawc_s6_fixture_owner.var:aawc_s6_local_slot_$SLOT$_station }", adapt)
        self.assertIn("aawc_s6_local_slot_$SLOT$_young_alloc = 30", adapt)
        self.assertIn("NOT = { var:aawc_s6_local_slot_$SLOT$_older_alloc > 0 }", adapt)
        for age, amount in (("20_24", 11), ("25_29", 12), ("30_34", 7)):
            self.assertIn(f"var:aawc_reforging_military_age_{age} = {amount}", adapt)
            self.assertIn(f"aawc_s6_local_slot_$SLOT$_alloc_age_{age} value = {amount}", adapt)
        for age in ("15_19", "35_39", "40_44", "45_49", "50_54", "55_59"):
            self.assertIn(f"var:aawc_reforging_military_age_{age} = 0", adapt)
        self.assertIn("aawc_s6_local_slot_$SLOT$_lifecycle_state value = 1", adapt)
        self.assertNotIn("change_maa_troops_count", adapt)
        self.assertNotIn("aawc_reforging_cohort_", adapt)
        self.assertNotIn("change_variable = { name = aawc_reforging_military_", adapt)
        self.assertIn("aawc_s6_local_fixture_adapt_retained_slots_decision", self.decisions)

    def test_disposable_training_uses_production_debits_without_synthetic_allocations(self):
        scale = block(self.fixture, "aawc_s6_local_fixture_scale_casualty_slot_effect")
        self.assertIn("has_game_rule = aawc_reforging_disposable_fixtures", scale)
        self.assertIn("is_ai = no", scale)
        self.assertIn("NOT = { any_army = { always = yes } }", scale)
        for slot in ("01", "02"):
            self.assertIn("NOT = { has_variable = aawc_s6_casualty_slot_" + slot + "_active }", scale)
        self.assertIn("aawc_s6_local_fixture_new_pulse_effect = yes", scale)
        self.assertIn("var:aawc_s6_fixture_training_windows < 30", scale)
        for forbidden in ("change_maa_troops_count", "aawc_reforging_military_age_", "_alloc_age_", "supported_troops add"):
            self.assertNotIn(forbidden, scale)
        boundary = read(MOD / "common/scripted_effects/aawc_stage6_battle_boundary_fixture_effects.txt")
        observer = block(boundary, "aawc_s6_fixture_observe_finished_slot_effect")
        self.assertLess(observer.index("aawc_s6_casualty_validate_endpoint_effect"), observer.index("maa_current_troops_count"))
        for forbidden in ("aawc_s6_casualty_mark_end", "aawc_s6_casualty_process_owner", "aawc_s6_casualty_commit", "change_maa_troops_count"):
            self.assertNotIn(forbidden, observer)
        repeat = block(boundary, "aawc_s6_fixture_repeat_casualty_effect")
        self.assertEqual(repeat.count("aawc_s6_casualty_process_owner_effect = yes"), 2)
        self.assertNotIn("_end_seen", repeat)
        self.assertEqual(boundary.count("{"), boundary.count("}"))

    def test_no_production_type_owner_or_realm_fallback(self) -> None:
        forbidden = (
            "random_maa_regiment",
            "random_county",
            "capital_county",
            "aawc_population_maa_source",
            "completed_battle",
            "main_losses",
            "pursuit_losses_maa",
        )
        for token in forbidden:
            self.assertNotIn(token, self.effects)

    def test_independent_identity_and_battle_high_water(self):
        capture = block(self.effects, "aawc_s6_casualty_capture_slot_effect")
        process = block(self.effects, "aawc_s6_casualty_process_slot_effect")
        close = block(self.effects, "aawc_s6_casualty_close_slot_effect")
        self.assertIn("name = aawc_s6_casualty_slot_$SLOT$_regiment value = scope:aawc_s6_casualty_regiment", capture)
        self.assertIn("this = scope:aawc_s6_casualty_owner.var:aawc_s6_casualty_slot_$SLOT$_regiment", process)
        self.assertIn("last_battle < scope:aawc_s6_casualty_battle.var:aawc_s6_casualty_battle_token", capture)
        self.assertIn("name = aawc_s6_casualty_slot_$SLOT$_last_battle", close)
        self.assertIn("NOT = { has_variable = aawc_s6_casualty_battle_token }", block(self.effects, "aawc_s6_casualty_on_combat_start_effect"))

    def test_whole_repaired_age_ledger_precedes_mutation(self):
        process = block(self.effects, "aawc_s6_casualty_process_slot_effect")
        check = block(self.effects, "aawc_s6_casualty_validate_ledger_band_effect")
        for age in ("15_19", "20_24", "25_29", "30_34", "35_39", "40_44", "45_49", "50_54", "55_59"):
            self.assertIn("AGE = " + age, process)
        self.assertLess(process.index("aawc_s6_casualty_validate_ledger_band_effect"), process.index("aawc_s6_casualty_commit_loss_effect"))
        self.assertIn("var:aawc_reforging_military_age_$AGE$ > var:aawc_reforging_cohort_age_$AGE$", check)
        self.assertIn("aawc_s6_casualty_check_expected multiply = 6", process)
        self.assertIn("NOT = { var:aawc_s6_local_slot_$SLOT$_support_cost = 6 }", process)

    def test_local_mutations_taint_open_window(self):
        for name in ("aawc_s6_local_release_old_station_effect", "aawc_s6_local_attempt_training_credit_effect", "aawc_s6_local_fund_matched_station_effect"):
            self.assertIn("name = aawc_s6_casualty_slot_$SLOT$_invalid value = 1", block(self.local, name))
        # Macro calls must contain arguments only, never injected effect bodies.
        self.assertEqual(self.local.count("# Any local mutation"), 3)
        self.assertEqual(self.effects.count("name = aawc_s6_casualty_slot_$SLOT$_last_battle"), 1)

    def test_version_and_master_record_candidate(self) -> None:
        inner = read(MOD / "descriptor.mod")
        outer = read(ROOT / "mod" / "AGOT_Alternate_World_Compatch.mod")
        inner_version = re.search(r'(?m)^version="([^"]+)"$', inner)
        outer_version = re.search(r'(?m)^version="([^"]+)"$', outer)
        self.assertIsNotNone(inner_version)
        self.assertIsNotNone(outer_version)
        self.assertEqual(inner_version.group(1), outer_version.group(1))
        self.assertIn("1.11.6.43 bounded casualty release-clamp repair", self.master)


if __name__ == "__main__":
    unittest.main(verbosity=2)
