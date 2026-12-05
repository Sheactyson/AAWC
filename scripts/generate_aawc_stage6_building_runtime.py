from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
POLICY = ROOT / "catalogue" / "stage6" / "military_building_audit_policy.json"
OUTPUT = (
    ROOT
    / "mod"
    / "AGOT_Alternate_World_Compatch"
    / "common"
    / "scripted_effects"
    / "aawc_stage6_building_effects.txt"
)


def main() -> None:
    policy = json.loads(POLICY.read_text(encoding="utf-8"))
    contract = policy["catalogue_contract"]
    lines = [
        "# Generated from catalogue/stage6/military_building_audit_policy.json.",
        "# Province scope. Values are cumulative for the exact current tier only.",
        "# Main-holding baselines come from the pipeline adapter; this file adds building bonuses.",
        "aawc_s6_building_refresh_channels_effect = {",
		"\taawc_s6_main_holding_refresh_pipeline_effect = yes",
        f"\tset_variable = {{ name = aawc_s6_young_training_rate_x100 value = {int(contract['base_training_rate_multiplier'] * 100)} }}",
        f"\tset_variable = {{ name = aawc_s6_older_training_rate_x100 value = {int(contract['base_training_rate_multiplier'] * 100)} }}",
        "\tset_variable = { name = aawc_s6_young_capacity_pct value = 0 }",
        "\tset_variable = { name = aawc_s6_older_capacity_pct value = 0 }",
    ]

    for chain_id, assignment in policy["assignments"].items():
        ladder = policy["ladders"][assignment["ladder"]]
        tier_count = len(ladder["young_rate_bonus_pct"])
        lines += ["", f"\t# {chain_id}: {assignment['channel']}"]
        for tier in range(tier_count, 0, -1):
            keyword = "if" if tier == tier_count else "else_if"
            lines.append(f"\t{keyword} = {{")
            if chain_id == "aawc_military_academy" and tier == 3:
                lines += [
                    "\t\tlimit = {",
                    "\t\t\tOR = {",
                    "\t\t\t\thas_building = aawc_military_academy_03",
                    "\t\t\t\tAND = {",
                    "\t\t\t\t\thas_game_rule = aawc_reforging_disposable_fixtures",
                    "\t\t\t\t\thas_variable = aawc_s6_fixture_military_center_override",
                    "\t\t\t\t\tvar:aawc_s6_fixture_military_center_override = 1",
                    "\t\t\t\t}",
                    "\t\t\t}",
                    "\t\t}",
                ]
            else:
                lines.append(f"\t\tlimit = {{ has_building = {chain_id}_{tier:02} }}")
            values = {
                "aawc_s6_young_training_rate_x100": ladder["young_rate_bonus_pct"][tier - 1],
                "aawc_s6_older_training_rate_x100": ladder["older_rate_bonus_pct"][tier - 1],
                "aawc_s6_young_capacity_pct": ladder["young_capacity_pp"][tier - 1],
                "aawc_s6_older_capacity_pct": ladder["older_capacity_pp"][tier - 1],
            }
            for variable, amount in values.items():
                if amount:
                    lines.append(
                        f"\t\tchange_variable = {{ name = {variable} add = {amount} }}"
                    )
            lines.append("\t}")

    lines += [
        "",
		"\t# Map audited bonuses into the three-state holding interface.",
		"\tchange_variable = { name = aawc_s6_recruit_cap_pct add = var:aawc_s6_young_capacity_pct }",
		"\tchange_variable = { name = aawc_s6_reserve_cap_pct add = var:aawc_s6_older_capacity_pct }",
		"\tchange_variable = { name = aawc_s6_active_cap_pct add = var:aawc_s6_young_capacity_pct }",
		"\tchange_variable = { name = aawc_s6_recruit_conversion_pct multiply = { value = var:aawc_s6_young_training_rate_x100 multiply = 0.01 } }",
		"\tchange_variable = { name = aawc_s6_reserve_conversion_pct multiply = { value = var:aawc_s6_older_training_rate_x100 multiply = 0.01 } }",
		"\tchange_variable = { name = aawc_s6_active_conversion_pct multiply = { value = var:aawc_s6_young_training_rate_x100 multiply = 0.01 } }",
		"\tset_variable = { name = aawc_s6_recruit_cap_pct value = { value = var:aawc_s6_recruit_cap_pct min = 0 max = 100 } }",
		"\tset_variable = { name = aawc_s6_reserve_cap_pct value = { value = var:aawc_s6_reserve_cap_pct min = 0 max = 100 } }",
		"\tset_variable = { name = aawc_s6_active_cap_pct value = { value = var:aawc_s6_active_cap_pct min = 0 max = 100 } }",
		"",
        "\t# Independent safety bounds; rate is deliberately not derived from cap.",
        "\tset_variable = { name = aawc_s6_young_capacity_pct value = { value = var:aawc_s6_young_capacity_pct min = 0 max = 100 } }",
        "\tset_variable = { name = aawc_s6_older_capacity_pct value = { value = var:aawc_s6_older_capacity_pct min = 0 max = 100 } }",
        "}",
        "",
    ]
    OUTPUT.write_text("\n".join(lines), encoding="utf-8-sig", newline="\n")
    print(f"Stage 6 building runtime: {len(policy['assignments'])} relevant chains generated")


if __name__ == "__main__":
    main()
