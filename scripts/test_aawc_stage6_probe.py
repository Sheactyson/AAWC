"""Focused fail-closed source checks; native semantics require CK3 evidence."""
from pathlib import Path
import re
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
MOD = ROOT / 'mod/AGOT_Alternate_World_Compatch'
PROBE = MOD / 'common/scripted_effects/aawc_stage6_probe_effects.txt'
DECISIONS = MOD / 'common/decisions/aawc_stage6_probe_decisions.txt'

def code(path):
    return '\n'.join(line.split('#')[0] for line in path.read_text(encoding='utf-8-sig').splitlines())

def blocks(text):
    result = {}
    for m in re.finditer(r'^([a-z0-9_]+) = \{', text, re.M):
        depth, end = 1, m.end()
        while depth and end < len(text):
            depth += (text[end] == '{') - (text[end] == '}')
            end += 1
        if depth:
            raise ValueError('unbalanced block')
        result[m[1]] = text[m.end():end-1]
    return result

class ProbeBoundaryTests(unittest.TestCase):
    def test_no_production_callers(self):
        callers = [str(p.relative_to(MOD)) for p in MOD.rglob('*.txt')
                   if p not in (PROBE, DECISIONS) and 'aawc_s6_probe_' in code(p)]
        self.assertEqual(callers, [])

    def test_snapshot_read_only_and_uncertainty(self):
        snapshot = blocks(code(PROBE))['aawc_s6_probe_snapshot_effect']
        for forbidden in ('change_maa', 'create_maa', 'destroy_maa', 'aawc_population', 'aawc_reforging'):
            self.assertNotIn(forbidden, snapshot)
        self.assertIn('CAUSE UNKNOWN', snapshot)
        self.assertIn('ORIGIN AND LOSS CAUSE UNPROVEN', snapshot)
        self.assertIn('1.11.6.1 SNAPSHOT BEGIN', snapshot)

    def test_reference_not_recaptured_after_destruction(self):
        snapshot = blocks(code(PROBE))['aawc_s6_probe_snapshot_effect']
        self.assertIn('NOT = { has_character_flag = aawc_s6_probe_captured }', snapshot)
        self.assertNotIn('NOT = { has_variable = aawc_s6_probe_reference }', snapshot)
        self.assertEqual(snapshot.count('name = aawc_s6_probe_reference'), 1)
        self.assertIn('add_character_flag = aawc_s6_probe_captured', snapshot)

    def test_all_decisions_manual_default_off_and_ai_disabled(self):
        decisions = blocks(code(DECISIONS))
        self.assertEqual(len(decisions), 9)
        for decision in decisions.values():
            self.assertEqual(decision.count('has_game_rule = aawc_reforging_disposable_fixtures'), 2)
            self.assertEqual(decision.count('is_ai = no'), 2)
            self.assertIn('ai_check_interval = 0', decision)
            self.assertIn('ai_potential = { always = no }', decision)
            self.assertIn('ai_will_do = { base = 0 }', decision)

    def test_stimuli_guarded_and_target_exact_reference(self):
        effects = blocks(code(PROBE))
        for action in ('damage', 'refill', 'grow', 'shrink', 'destroy', 'duplicate'):
            body = effects['aawc_s6_probe_' + action + '_effect']
            for required in ('has_game_rule = aawc_reforging_disposable_fixtures', 'is_ai = no',
                             'has_character_flag = aawc_s6_probe_enabled',
                             'this = scope:aawc_s6_probe_owner.var:aawc_s6_probe_reference'):
                self.assertIn(required, body)
            self.assertNotIn('aawc_population', body)
            self.assertIn('REQUEST NOT', body)

    def test_cleanup_all_persistent_probe_state(self):
        text = code(PROBE)
        cleanup = blocks(text)['aawc_s6_probe_cleanup_effect']
        for name in ('reference', 'count', 'matches'):
            self.assertIn('remove_variable = aawc_s6_probe_' + name, cleanup)
        for name in ('enabled', 'captured', 'duplicated'):
            self.assertIn('remove_character_flag = aawc_s6_probe_' + name, cleanup)

    def test_training_inputs_remain_inactive(self):
        text = code(MOD / 'common/script_values/aawc_reforging_cohort_stage1_values.txt')
        inputs = re.findall(r'^aawc_reforging_military_building_\w+ = \{ value = (\d+) \}', text, re.M)
        self.assertEqual(inputs, ['0'] * 10)

    def test_fixture_rule_defaults_disabled(self):
        text = code(MOD / 'common/game_rules/aawc_reforging_fixture_rules.txt')
        self.assertIn('default = aawc_reforging_fixtures_disabled', text)

    def test_completed_stage_payload_preserved(self):
        # The completed icon-redraw candidate superseded the older 1.11.5.17
        # payload and is the preservation baseline for subsequent Stage 6 work.
        baseline = (ROOT / 'release' / 'stage3-icon-redraw'
                    / 'AGOT_Alternate_World_Compatch_1.11.6.2.zip')
        # Stage 6 local sourcing intentionally owns these two pre-existing
        # production files. Every other baseline payload entry remains under
        # this byte-preservation guard; new Stage 6 files are additive.
        stage6_owned = {
            'common/defines/00_defines.txt',
            'common/scripted_effects/aawc_population_effects.txt',
            'localization/english/aawc_stage3_buildings_l_english.yml',
            'localization/replace/english/zzzz_aawc_population_maa_replenishment_l_english.yml',
        }
        with zipfile.ZipFile(baseline) as archive:
            prefix = MOD.name + '/'
            for name in archive.namelist():
                if name.startswith(prefix) and not name.endswith('/'):
                    relative = name[len(prefix):]
                    if relative != 'descriptor.mod' and relative not in stage6_owned:
                        self.assertEqual((MOD / relative).read_bytes(), archive.read(name), relative)

            tooltip_relative = 'localization/replace/english/zzzz_aawc_population_maa_replenishment_l_english.yml'
            baseline_tooltips = archive.read(prefix + tooltip_relative).decode('utf-8-sig').replace('\r\n', '\n')
            expected_tooltips = baseline_tooltips.replace(
                'aawc_population_maa_replenishment_cost_light_footmen:0 "#Y Replenishment Cost:#! @soldier_icon! #high 8#! Population"',
                'aawc_population_maa_replenishment_cost_light_footmen:0 "#Y Local Support Cost:#! @soldier_icon! #high 6#! eligible adults per supported soldier"',
            )
            self.assertNotEqual(expected_tooltips, baseline_tooltips)
            self.assertEqual(
                (MOD / tooltip_relative).read_text(encoding='utf-8-sig'),
                expected_tooltips,
                'Light Footmen tooltip must be the only change in the generated legacy table',
            )

    def test_localization_encoding_and_structure(self):
        loc = MOD / 'localization/english/aawc_stage6_probe_l_english.yml'
        for path in (PROBE, DECISIONS, loc):
            self.assertTrue(path.read_bytes().startswith(b'\xef\xbb\xbf'))
        keys = re.findall(r'^ ([a-z0-9_]+):0', loc.read_text(encoding='utf-8-sig'), re.M)
        for key in blocks(code(DECISIONS)):
            for suffix in ('', '_desc', '_tooltip', '_confirm'):
                self.assertIn(key + suffix, keys)
        self.assertEqual(len(keys), len(set(keys)))

if __name__ == '__main__':
    unittest.main()
