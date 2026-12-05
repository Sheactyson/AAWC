#!/usr/bin/env python3
"""Read the focused Stage 6 pipeline scalars from a CK3 binary save.

This deliberately narrow reader is for live-test receipts.  It does not try to
decode arbitrary Jomini data: it finds unique AAWC variable names in the
embedded ``gamestate`` and decodes CK3's observed fixed-point scalar token
(signed little-endian integer at 1e5 scale) or its compact zero token.
"""

from __future__ import annotations

import argparse
import io
import json
import struct
import zipfile
from pathlib import Path


VARIABLES = (
    "aawc_s6_recruit_total",
    "aawc_s6_reserve_total",
    "aawc_s6_active_total",
    "aawc_s6_pipeline_months",
    "aawc_s6_recruit_cap_pct",
    "aawc_s6_reserve_cap_pct",
    "aawc_s6_active_cap_pct",
    "aawc_s6_recruit_conversion_pct",
    "aawc_s6_reserve_conversion_pct",
    "aawc_s6_active_conversion_pct",
    "aawc_s6_casualty_estimated_losses_total",
    "aawc_s6_casualty_returned_total",
    "aawc_s6_casualty_dead_total",
    "aawc_s6_casualty_commits_total",
    "aawc_s6_casualty_rejections_total",
    "aawc_s6_local_slot_01_supported_troops",
    "aawc_s6_local_slot_01_young_alloc",
    "aawc_s6_local_slot_01_older_alloc",
)


def gamestate_bytes(path: Path) -> bytes:
    data = path.read_bytes()
    offset = data.find(b"PK\x03\x04")
    if offset < 0:
        # Autosaves written while debug_mode is active can be the raw CK3
        # binary gamestate rather than the usual SAV-header-plus-ZIP form.
        # The focused scalar tokens below are identical in both encodings.
        if data.startswith(b"SAV"):
            return data
        raise ValueError(f"{path} is neither an embedded nor raw CK3 gamestate")
    with zipfile.ZipFile(io.BytesIO(data[offset:])) as archive:
        return archive.read("gamestate")


def scalar_from_tail(tail: bytes, name: str) -> float:
    fixed_marker = b"\x9c\x02"
    marker = tail.find(fixed_marker)
    if marker >= 0:
        raw = struct.unpack_from("<q", tail, marker + len(fixed_marker))[0]
        return raw / 100_000
    # CK3 serializes a zero-valued variable through the compact value token
    # seen here as d2 02 04 00 instead of the fixed-point payload.
    if b"\xd2\x02\x04\x00" in tail:
        return 0.0
    raise ValueError(f"unsupported scalar encoding for {name}: {tail.hex()}")


def scalar_after_name(data: bytes, name: str) -> float | list[float] | None:
    token = name.encode("ascii")
    count = data.count(token)
    if count == 0:
        return None
    values: list[float] = []
    start = 0
    for _ in range(count):
        index = data.index(token, start)
        tail = data[index + len(token) : index + len(token) + 40]
        values.append(scalar_from_tail(tail, name))
        start = index + len(token)
    return values[0] if len(values) == 1 else values


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("save", type=Path)
    args = parser.parse_args()
    data = gamestate_bytes(args.save)
    values = {name: scalar_after_name(data, name) for name in VARIABLES}
    result = {
        "save": str(args.save.resolve()),
        "size": args.save.stat().st_size,
        "variables": values,
    }
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
