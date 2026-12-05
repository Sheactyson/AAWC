"""Snapshot effective innovation definitions for the building-gate review.

Explicit game/AGOT roots are required; repository layers follow the Test stack.
This is source evidence, not a claim that an innovation is attainable in play.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re

from validate_aawc_reforging_stage1_cohort_engine import (
    definition_body, top_level_definitions, uncommented,
)

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / 'catalogue/stage6/innovation_source_inventory.json'
CATEGORY = 'common/culture/innovations'


def snapshot(roots):
    files = {}
    for label, root in roots:
        descriptor = root / 'descriptor.mod'
        if descriptor.exists():
            replacements = re.findall(r'replace_path\s*=\s*"([^"]+)"',
                                      descriptor.read_text(encoding='utf-8-sig'))
            if any(CATEGORY == p or CATEGORY.startswith(p + '/') for p in replacements):
                files.clear()
        for path in sorted((root / CATEGORY).rglob('*.txt')):
            files[path.relative_to(root / CATEGORY).as_posix()] = (label, root, path)
    rows = {}
    for _, (label, root, path) in sorted(files.items()):
        text = uncommented(path.read_text(encoding='utf-8-sig'))
        for name in sorted(top_level_definitions(text)):
            body = definition_body(text, name)
            era = re.search(r'\bculture_era\s*=\s*(\w+)', body)
            rows[name] = {
                'era': era.group(1) if era else None,
                'flags': sorted(set(re.findall(r'\bflag\s*=\s*(\w+)', body))),
                'source': label + '/' + path.relative_to(root).as_posix(),
                'source_sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
                'definition': body,
            }
    return {'schema_version': 1,
            'purpose': 'Effective source evidence; gate dispositions require separate authored review.',
            'load_order': [label for label, _ in roots],
            'innovations': dict(sorted(rows.items()))}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--game', type=Path, required=True)
    parser.add_argument('--agot', type=Path, required=True)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    for root in (args.game, args.agot):
        if not (root / CATEGORY).is_dir():
            parser.error(f'Innovation source directory missing: {root / CATEGORY}')
    data = snapshot([
        ('CK3', args.game), ('AGOT', args.agot),
        ('dependencies/AAWC_Dependencies_Modpack', ROOT / 'dependencies/AAWC_Dependencies_Modpack'),
        ('mod/AGOT_Alternate_World_Compatch', ROOT / 'mod/AGOT_Alternate_World_Compatch'),
    ])
    payload = (json.dumps(data, indent=2, ensure_ascii=False) + '\n').encode('utf-8')
    if args.check:
        if not OUTPUT.exists() or OUTPUT.read_bytes() != payload:
            raise SystemExit('Innovation inventory differs from the effective source stack')
    else:
        OUTPUT.write_bytes(payload)
    print(f"{len(data['innovations'])} effective innovation definitions; " +
          ('source parity verified' if args.check else 'source evidence written'))


if __name__ == '__main__':
    main()
