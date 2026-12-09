from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
POLICY = ROOT / "catalogue/stage6/military_building_audit_policy.json"
CATALOGUE = ROOT / "catalogue/stage3/catalogue.json"
OUTPUT = ROOT / "mod/AGOT_Alternate_World_Compatch/common/scripted_effects/aawc_stage6_building_effects.txt"


VARIABLES = {
    "recruit_rate_pct": "aawc_s6_recruit_conversion_pct",
    "reserve_rate_pct": "aawc_s6_reserve_conversion_pct",
    "active_rate_pct": "aawc_s6_active_conversion_pct",
    "recruit_cap_pct": "aawc_s6_recruit_cap_pct",
    "reserve_cap_pct": "aawc_s6_reserve_cap_pct",
    "active_cap_pct": "aawc_s6_active_cap_pct",
}


def ladder(top: int, tier: int, count: int) -> int:
    magnitude = max(1, round(abs(top) * tier / count)) if top else 0
    return magnitude if top >= 0 else -magnitude


def tier_effects(policy: dict, chain_id: str, tier: int, count: int) -> dict[str, int]:
    assignment = policy["assignments"][chain_id]
    if chain_id == "aawc_barracks":
        value = policy["neutral_cap_ladder"][tier - 1]
        return {field: value for field in ("recruit_cap_pct", "reserve_cap_pct", "active_cap_pct")}
    return {field: ladder(amount, tier, count) for field, amount in assignment["max_effects"].items()}


def main() -> None:
    policy = json.loads(POLICY.read_text(encoding="utf-8"))
    catalogue = json.loads(CATALOGUE.read_text(encoding="utf-8"))
    counts = {chain["id"]: len(chain["levels"]) for chain in catalogue["chains"]}
    lines = [
        "# Generated from catalogue/stage6/military_building_audit_policy.json.",
        "# Province scope. Values are cumulative for the exact current tier only.",
        "aawc_s6_building_refresh_channels_effect = {",
        "\taawc_s6_main_holding_refresh_pipeline_effect = yes",
    ]
    for chain_id, assignment in policy["assignments"].items():
        count = counts[chain_id]
        if not assignment["max_effects"]:
            continue
        lines += ["", f"\t# {assignment['role']}: {chain_id}"]
        for tier in range(count, 0, -1):
            branch = "if" if tier == count else "else_if"
            lines += [f"\t{branch} = {{", f"\t\tlimit = {{ has_building = {chain_id}_{tier:02} }}"]
            for field, amount in tier_effects(policy, chain_id, tier, count).items():
                lines.append(f"\t\tchange_variable = {{ name = {VARIABLES[field]} add = {amount} }}")
            lines.append("\t}")
    lines += [
        "",
        "\t# Independent safety bounds preserve explicit drawbacks without allowing invalid totals.",
        "\tset_variable = { name = aawc_s6_recruit_cap_pct value = { value = var:aawc_s6_recruit_cap_pct min = 0 max = 100 } }",
        "\tset_variable = { name = aawc_s6_reserve_cap_pct value = { value = var:aawc_s6_reserve_cap_pct min = 0 max = 100 } }",
        "\tset_variable = { name = aawc_s6_active_cap_pct value = { value = var:aawc_s6_active_cap_pct min = 0 max = 100 } }",
        "\tset_variable = { name = aawc_s6_recruit_conversion_pct value = { value = var:aawc_s6_recruit_conversion_pct min = 0 max = 100 } }",
        "\tset_variable = { name = aawc_s6_reserve_conversion_pct value = { value = var:aawc_s6_reserve_conversion_pct min = 0 max = 100 } }",
        "\tset_variable = { name = aawc_s6_active_conversion_pct value = { value = var:aawc_s6_active_conversion_pct min = 0 max = 100 } }",
        "}", "",
    ]
    OUTPUT.write_text("\n".join(lines), encoding="utf-8-sig", newline="\n")
    print(f"Stage 6 building runtime: {len(policy['assignments'])} differentiated chains generated")


if __name__ == "__main__":
    main()
