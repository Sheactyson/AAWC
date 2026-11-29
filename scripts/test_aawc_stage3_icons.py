"""Focused native-format and coverage checks for active AAWC building icons."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
import struct
import unittest

ROOT = Path(__file__).resolve().parents[1]
MOD = ROOT / 'mod/AGOT_Alternate_World_Compatch'
BUILDINGS = MOD / 'common/buildings'
ICON_DIR = MOD / 'gfx/interface/icons/building_types'
PAINTED_SOURCE_DIR = ROOT / 'catalogue/stage3/icon_sources/ai_final'


class NativeBuildingIcons(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.references = set()
        for path in BUILDINGS.rglob('*.txt'):
            cls.references.update(re.findall(r'type_icon\s*=\s*"(aawc_[a-z0-9_]+\.dds)"', path.read_text(encoding='utf-8-sig')))
        cls.assets = {path.name for path in ICON_DIR.glob('aawc_*.dds')}

    def test_active_inventory_is_exact_and_complete(self):
        self.assertEqual(len(self.references), 171)
        self.assertEqual(self.assets, self.references)

    def test_every_active_asset_uses_vanilla_compatible_bgra_alpha_layout(self):
        digests = set()
        for name in sorted(self.references):
            with self.subTest(name=name):
                payload = (ICON_DIR / name).read_bytes()
                self.assertEqual(len(payload), 128 + 150 * 130 * 4)
                self.assertEqual(payload[:4], b'DDS ')
                self.assertEqual(struct.unpack_from('<II', payload, 12), (130, 150))
                self.assertEqual(struct.unpack_from('<IIIIIIII', payload, 76),
                                 (32, 0x41, 0, 32, 0x00ff0000, 0x0000ff00, 0x000000ff, 0xff000000))
                pixels = payload[128:]
                alpha = pixels[3::4]
                self.assertIn(0, alpha, 'transparent background required')
                self.assertGreater(sum(value > 0 for value in alpha), 120, 'painted subject required')
                colors = set(zip(pixels[2::4], pixels[1::4], pixels[0::4]))
                self.assertGreater(len(colors), 12, 'detailed painted asset required')
                self.assertGreater(sum(any(channel > 15 for channel in color) for color in colors), 8)
                digests.add(hashlib.sha256(payload).digest())
        self.assertEqual(len(digests), 171, 'each active icon must be distinct artwork')

    def test_mounted_training_is_present_as_the_native_icon(self):
        self.assertIn('aawc_cavalry_courses.dds', self.references)
        payload = (ICON_DIR / 'aawc_cavalry_courses.dds').read_bytes()
        self.assertGreater(sum(value > 0 for value in payload[131::4]), 120)

    def test_every_active_icon_has_a_reviewable_painted_source_assignment(self):
        manifest_path = PAINTED_SOURCE_DIR / 'ART_DIRECTION_MANIFEST.json'
        self.assertTrue(manifest_path.exists())
        manifest = json.loads(manifest_path.read_text(encoding='utf-8-sig'))
        assignments = {item['id']: item for item in manifest}
        self.assertEqual(set(assignments), {name.removesuffix('.dds') for name in self.references})
        for item in assignments.values():
            self.assertIn('source', item)
            self.assertNotIn('aawc_stage3_icons_', item['source'])


if __name__ == '__main__':
    unittest.main()
