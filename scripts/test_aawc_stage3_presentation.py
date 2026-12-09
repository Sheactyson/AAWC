"""Focused Stage 3 building-copy and compact-presentation validation."""
import json
import re
import unittest
from unittest.mock import patch

import generate_aawc_stage2_conditions as adapter
import generate_aawc_stage3_buildings as g
from validate_aawc_reforging_stage1_cohort_engine import definition_body


def localization(payload):
    return {
        key: json.loads(value)
        for key, value in re.findall(
            r'^ ([A-Za-z0-9_]+):0 (.*)$', payload.decode('utf-8-sig'), re.MULTILINE
        )
    }


class Presentation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = g.load_source(g.SOURCE)
        cls.artifacts = g.compile_buildings(cls.data, g.load_source(g.CONSTRUCTION))
        cls.custom = localization(cls.artifacts[g.LOC])
        cls.retained = localization(cls.artifacts[g.RETAINED_LOC])

    def test_every_custom_level_has_compact_flavor_without_effects_location_boilerplate(self):
        seen = set()
        functional_sentence = (
            'Its current functional effects are the structural-condition and '
            'settlement-space values shown below.'
        )
        for chain in self.data['chains']:
            for level in chain['levels']:
                description = self.custom[level['player']['description_key']]
                with self.subTest(level=level['id']):
                    self.assertTrue(description.startswith('#F '))
                    self.assertTrue(description.endswith('#!'))
                    self.assertNotIn(functional_sentence, description)
                    self.assertNotIn('This tier provides ', description)
                    self.assertNotIn('shown below', description.lower())
                    self.assertGreaterEqual(len(description), 80)
                    self.assertNotIn('deferred', description.lower())
                seen.add(chain['id'])
        self.assertEqual(len(seen), 131)

    def test_custom_effects_are_exact_compact_icon_rows(self):
        forbidden = ('Structural conditions:', ';', 'Native economic',
                     'Growth Rating', 'Building Capacity', 'Migration Rating')
        for chain in self.data['chains']:
            for level in chain['levels']:
                effect = self.custom[level['player']['effect_description_key']]
                expected = ['#T AAWC Structural Conditions#!',
                            *g.dimension_lines(level['conditions'], level['capacity']['space_percent']),
                            *g.stage6_military_lines(
                                json.loads(g.STAGE6_MILITARY_POLICY.read_text(encoding='utf-8')),
                chain['id'], level['tier'], len(chain['levels']),
                            )]
                rows = g.progression_requirements(
                    chain['id'].removeprefix('aawc_'), level['tier']
                )
                if rows:
                    expected += ['', '#T Building Prerequisites#!', *g.prerequisite_lines(rows)]
                with self.subTest(level=level['id']):
                    self.assertEqual(effect, '\n'.join(expected))
                    self.assertFalse(any(term in effect for term in forbidden))
                    for row in g.dimension_lines(
                            level['conditions'], level['capacity']['space_percent']):
                        self.assertRegex(row, r'^@[A-Za-z0-9_]+! #(P|N|high) ')

    def test_all_nontribal_playable_displays_match_shipped_gameplay_adapter(self):
        """Cross-check every displayed sign/value against the production adapter."""
        gameplay = (
            g.MOD / 'common/scripted_effects/aawc_stage2_building_contributions.txt'
        ).read_text(encoding='utf-8-sig')
        self.assertEqual(gameplay, adapter.render(adapter.rows()))
        buildings = self.artifacts[g.BUILDINGS].decode('utf-8-sig')
        runtime_rows = {row['building']: row for row in adapter.rows()}
        audited_chains = set()
        audited_levels = 0
        signed_values = {'positive': 0, 'negative': 0}
        for chain in self.data['chains']:
            if chain['id'] == 'aawc_tribe':
                continue
            audited_chains.add(chain['id'])
            for level in chain['levels']:
                row = runtime_rows[level['id']]
                effect_key = level['player']['effect_description_key']
                expected = [
                    '#T AAWC Structural Conditions#!',
                    *g.dimension_lines(
                        level['conditions'], level['capacity']['space_percent']
                    ),
                    *g.stage6_military_lines(
                        json.loads(g.STAGE6_MILITARY_POLICY.read_text(encoding='utf-8')),
                    chain['id'], level['tier'], len(chain['levels']),
                    ),
                ]
                prerequisites = g.progression_requirements(
                    chain['id'].removeprefix('aawc_'), level['tier']
                )
                if prerequisites:
                    expected += [
                        '', '#T Building Prerequisites#!',
                        *g.prerequisite_lines(prerequisites),
                    ]
                with self.subTest(level=level['id']):
                    self.assertEqual(
                        {field: float(row[field]) for field in adapter.DIMENSIONS},
                        {field: float(level['conditions'][field]) for field in adapter.DIMENSIONS},
                    )
                    self.assertEqual(
                        float(row['space_percent']),
                        float(level['capacity']['space_percent']),
                    )
                    self.assertEqual(self.custom[effect_key], '\n'.join(expected))
                    self.assertRegex(
                        definition_body(buildings, level['id']),
                        rf'(?m)^\s*effect_desc\s*=\s*{effect_key}\s*$',
                    )
                for field in adapter.FIELDS:
                    value = float(row[field])
                    if value > 0:
                        signed_values['positive'] += 1
                    elif value < 0:
                        signed_values['negative'] += 1
                audited_levels += 1
        self.assertEqual(len(audited_chains), 130)
        self.assertEqual(audited_levels, 769)
        self.assertGreater(signed_values['positive'], 0)
        self.assertGreater(signed_values['negative'], 0)

    def test_prerequisite_copy_resolves_exact_scripted_tiers(self):
        localized_buildings = {
            level['player']['name_key']
            for chain in self.data['chains'] for level in chain['levels']
        }
        for chain in self.data['chains']:
            for level in chain['levels']:
                rows = g.progression_requirements(
                    chain['id'].removeprefix('aawc_'), level['tier']
                )
                effect = self.custom[level['player']['effect_description_key']]
                referenced = set(re.findall(r'\$building_(aawc_[A-Za-z0-9_]+)\$', effect))
                expected = {bid for row in rows for bid in row['ids']}
                self.assertEqual(referenced, expected)
                self.assertTrue({f'building_{bid}' for bid in referenced} <= localized_buildings)

    def test_retained_main_lines_have_exact_tier_dimensions(self):
        overlay_path = g.MOD / 'common/buildings/zzzz_aawc_population_building_effects.txt'
        overlay = overlay_path.read_text(encoding='utf-8-sig')
        count = 0
        for chain, (tiers, _) in g.RETAINED_MAIN_LINE.items():
            for tier in range(1, tiers + 1):
                bid = f'{chain}_{tier:02}'
                body = definition_body(overlay, bid)
                effect_key = f'aawc_retained_{bid}_effects'
                effect = self.retained[effect_key]
                contribution_id = g.RETAINED_CONTRIBUTION_CHAINS.get(chain)
                if contribution_id:
                    contribution_chain = next(
                        item for item in self.data['chains'] if item['id'] == contribution_id
                    )
                    level = next(item for item in contribution_chain['levels'] if item['legacy_id'] == bid)
                    conditions = level['conditions']
                    space_percent = level['capacity']['space_percent']
                else:
                    conditions = {
                        'sustenance': 0,
                        'habitation': (tier - 1) * 3,
                        'opportunity': tier - 1,
                        'health': 0,
                        'security': 0,
                        'amenities': 0,
                    }
                    space_percent = 0
                with self.subTest(building=bid):
                    self.assertRegex(body, rf'(?m)^\s*effect_desc\s*=\s*{effect_key}\s*$')
                    self.assertEqual(
                        effect,
                        '\n'.join([
                            '#T AAWC Structural Conditions#!',
                            *g.dimension_lines(conditions, space_percent, include_zero=True),
                        ]),
                    )
                    self.assertTrue(self.retained[f'building_{bid}_desc'].startswith('#F '))
                    self.assertNotRegex(effect, r'Growth Rating|Building Capacity|Migration Rating')
                count += 1
        self.assertEqual(count, 23)

    def test_retained_alias_displays_use_gameplay_contribution_authority(self):
        """Native alias tooltips must agree with the Population tab adapter."""
        gameplay = (
            g.MOD / 'common/scripted_effects/aawc_stage2_building_contributions.txt'
        ).read_text(encoding='utf-8-sig')
        legacy_levels = {
            level['legacy_id']: (chain['id'], level)
            for chain in self.data['chains']
            for level in chain['levels']
            if level['legacy_id']
        }
        overlaps = {
            retained: legacy_levels[f'{retained}_01'][0]
            for retained in g.RETAINED_MAIN_LINE
            if f'{retained}_01' in legacy_levels
        }
        self.assertEqual(overlaps, g.RETAINED_CONTRIBUTION_CHAINS)
        self.assertEqual(overlaps, {
            'temple_citadel': 'aawc_temple_citadel',
            'tribe': 'aawc_tribe',
        })
        audited = 0
        for retained, chain_id in overlaps.items():
            chain = next(item for item in self.data['chains'] if item['id'] == chain_id)
            for level in chain['levels']:
                bid = level['legacy_id']
                effect = self.retained[f'aawc_retained_{bid}_effects']
                expected = '\n'.join([
                    '#T AAWC Structural Conditions#!',
                    *g.dimension_lines(
                        level['conditions'], level['capacity']['space_percent'], include_zero=True
                    ),
                ])
                with self.subTest(building=bid):
                    self.assertEqual(effect, expected)
                    gameplay_row = re.search(
                        rf'(?s)OR\s*=\s*\{{[^{{}}]*has_building\s*=\s*{level["id"]}'
                        rf'[^{{}}]*has_building\s*=\s*{bid}[^{{}}]*\}}\s*\}}\s*'
                        r'aawc_stage2_add_contribution_effect\s*=\s*\{([^{}]+)\}',
                        gameplay,
                    )
                    self.assertIsNotNone(gameplay_row)
                    applied = {
                        key.lower(): float(value)
                        for key, value in re.findall(
                            r'(\w+)\s*=\s*(-?[0-9.]+)', gameplay_row.group(1)
                        )
                    }
                    self.assertEqual(
                        {key: applied[key] for key in level['conditions']},
                        {key: float(value) for key, value in level['conditions'].items()},
                    )
                    self.assertEqual(
                        applied['space_percent'],
                        float(level['capacity']['space_percent']),
                    )
                audited += 1
        self.assertEqual(audited, 6)
        self.assertIn('@building_icon! #P +7#! Habitation', self.retained['aawc_retained_tribe_01_effects'])
        self.assertIn('@county_fertility_icon! #P +1#! Health', self.retained['aawc_retained_tribe_01_effects'])
        self.assertIn('@building_icon! #P +10%#! Settlement Space', self.retained['aawc_retained_tribe_01_effects'])
        self.assertIn('@county_fertility_icon! #N -1#! Sustenance', self.retained['aawc_retained_tribe_02_effects'])
        self.assertIn('@county_icon! #N -1#! Opportunity', self.retained['aawc_retained_temple_citadel_03_effects'])
        self.assertIn('@building_icon! #N -2%#! Settlement Space', self.retained['aawc_retained_temple_citadel_04_effects'])

    def test_retained_alias_repairs_are_presentation_only(self):
        with patch.object(g, 'RETAINED_CONTRIBUTION_CHAINS', {}):
            unbridged = g.compile_buildings(self.data, g.load_source(g.CONSTRUCTION))
        self.assertNotEqual(unbridged[g.RETAINED_LOC], self.artifacts[g.RETAINED_LOC])
        for path in self.artifacts:
            if path != g.RETAINED_LOC:
                with self.subTest(path=path):
                    self.assertEqual(unbridged[path], self.artifacts[path])

    def test_retained_ruins_show_zero_inactive_structural_values(self):
        path = g.MOD / 'common/buildings/lv_blocker_buildings.txt'
        text = path.read_text(encoding='utf-8-sig')
        count = 0
        for chain in g.RETAINED_RUINS:
            for tier in range(1, 4):
                bid = f'{chain}_{tier:02}'
                effect_key = f'aawc_retained_{bid}_effects'
                body = definition_body(text, bid)
                effect = self.retained[effect_key]
                with self.subTest(building=bid):
                    self.assertRegex(body, rf'(?m)^\s*effect_desc\s*=\s*{effect_key}\s*$')
                    self.assertIn('@building_icon! #high 0%#! Settlement Space', effect)
                    for _, label in g.DIMENSION_PRESENTATION.values():
                        self.assertIn(label, effect)
                    self.assertIn('inactive while this holding is a ruin', effect)
                    self.assertNotRegex(effect, r'Growth Rating|Building Capacity|Migration Rating')
                    self.assertTrue(self.retained[f'building_{bid}_desc'].startswith('#F '))
                count += 1
        self.assertEqual(count, 9)

    def test_retained_localization_is_exhaustive_and_unique(self):
        self.assertEqual(len(self.retained), (23 + 9) * 3)
        self.assertEqual(
            set(re.findall(r'^ ([A-Za-z0-9_]+):0 ',
                           self.artifacts[g.RETAINED_LOC].decode('utf-8-sig'), re.MULTILINE)),
            set(self.retained),
        )


if __name__ == '__main__':
    unittest.main()
