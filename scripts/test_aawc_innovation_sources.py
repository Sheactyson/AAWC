"""Verify effective-stack inventory replacement and extraction boundaries."""
import tempfile
import unittest
from pathlib import Path

from audit_aawc_innovation_sources import CATEGORY, snapshot


class InnovationSourceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.roots = [('base', self.base / 'base'), ('overlay', self.base / 'overlay')]

    def write(self, layer, filename, text):
        path = self.roots[layer][1] / CATEGORY / filename
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding='utf-8')

    def test_same_filename_replaces_whole_file(self):
        self.write(0, 'a.txt', 'removed = { culture_era = old }\n')
        self.write(1, 'a.txt', 'retained = { culture_era = new }\n')
        rows = snapshot(self.roots)['innovations']
        self.assertEqual({'retained'}, set(rows))
        self.assertEqual('new', rows['retained']['era'])

    def test_later_definition_wins_and_keeps_provenance(self):
        self.write(0, 'a.txt', 'same = { culture_era = old }\n')
        self.write(1, 'z.txt', 'same = { culture_era = new flag = global_regular }\n')
        row = snapshot(self.roots)['innovations']['same']
        self.assertEqual('new', row['era'])
        self.assertEqual(['global_regular'], row['flags'])
        self.assertEqual('overlay/' + CATEGORY + '/z.txt', row['source'])
        self.assertEqual(64, len(row['source_sha256']))

    def test_replace_path_clears_prior_layer(self):
        self.write(0, 'a.txt', 'removed = { culture_era = old }\n')
        self.write(1, 'b.txt', 'retained = { culture_era = new }\n')
        (self.roots[1][1] / 'descriptor.mod').write_text(
            'replace_path = "common/culture"', encoding='utf-8')
        self.assertEqual({'retained'}, set(snapshot(self.roots)['innovations']))

    def test_comments_and_nested_scopes_are_not_innovations(self):
        self.write(0, 'a.txt', '# fake = { }\nreal = {\n culture_era = bronze\n potential = { always = no }\n}\n')
        rows = snapshot(self.roots)['innovations']
        self.assertEqual({'real'}, set(rows))
        self.assertIn('always = no', rows['real']['definition'])


if __name__ == '__main__':
    unittest.main()
