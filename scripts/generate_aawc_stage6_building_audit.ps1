param([switch]$Check)

$ErrorActionPreference = 'Stop'
$repoRoot = Split-Path -Parent $PSScriptRoot
$cataloguePath = Join-Path $repoRoot 'catalogue/stage3/catalogue.json'
$policyPath = Join-Path $repoRoot 'catalogue/stage6/military_building_audit_policy.json'
$outputPath = Join-Path $repoRoot 'evidence/stage6/AAWC_STAGE6_BUILDING_MILITARY_AUDIT.csv'
$catalogue = Get-Content -LiteralPath $cataloguePath -Raw | ConvertFrom-Json
$policy = Get-Content -LiteralPath $policyPath -Raw | ConvertFrom-Json

function Get-LadderValue([int]$Top, [int]$Tier, [int]$Count) {
    if ($Top -eq 0) { return 0 }
    $magnitude = [Math]::Max(1, [Math]::Round([Math]::Abs($Top) * $Tier / $Count, 0, [MidpointRounding]::ToEven))
    if ($Top -lt 0) { return -$magnitude }
    return $magnitude
}

if ($catalogue.chains.Count -ne $policy.catalogue_contract.active_chains) { throw 'Active chain count drift' }
$fields = @($policy.effect_fields)
$rows = foreach ($chain in $catalogue.chains) {
    $assignment = $policy.assignments.PSObject.Properties[$chain.id].Value
    for ($index = 0; $index -lt $chain.levels.Count; $index++) {
        $tier = $index + 1
        $values = @{}
        foreach ($field in $fields) { $values[$field] = 0 }
        if ($assignment) {
            if ($chain.id -eq 'aawc_barracks') {
                $neutral = $policy.neutral_cap_ladder[$index]
                foreach ($field in @('recruit_cap_pct','reserve_cap_pct','active_cap_pct')) { $values[$field] = $neutral }
            }
            if ($chain.id -ne 'aawc_barracks') {
                foreach ($property in $assignment.max_effects.PSObject.Properties) {
                    $values[$property.Name] = Get-LadderValue ([int]$property.Value) $tier $chain.levels.Count
                }
            }
        }
        $hasGlobal = ($values.Values | Where-Object { $_ -ne 0 }).Count -gt 0
        $hasSpecialist = $assignment -and $assignment.specialist_family
        $disposition = if ($hasGlobal -and $hasSpecialist) { 'global_and_specialist' } elseif ($hasGlobal) { 'global' } elseif ($hasSpecialist) { 'specialist' } else { 'excluded' }
        [pscustomobject][ordered]@{
            chain_id = $chain.id
            tier_id = $chain.levels[$index].id
            tier = $tier
            tier_count = $chain.levels.Count
            disposition = $disposition
            role = if ($assignment) { $assignment.role } else { '' }
            specialist_family = if ($hasSpecialist) { $assignment.specialist_family } else { '' }
            recruit_rate_pct = $values.recruit_rate_pct
            reserve_rate_pct = $values.reserve_rate_pct
            active_rate_pct = $values.active_rate_pct
            recruit_cap_pct = $values.recruit_cap_pct
            reserve_cap_pct = $values.reserve_cap_pct
            active_cap_pct = $values.active_cap_pct
            rationale = if ($assignment) { $assignment.rationale } else { $policy.category_exclusions.default }
            replacement_semantics = 'current_tier_only'
        }
    }
}
if ($rows.Count -ne $policy.catalogue_contract.active_levels) { throw 'Active level count drift' }
$rendered = (($rows | ConvertTo-Csv -NoTypeInformation) -join "`n") + "`n"
if ($Check) {
    if (-not (Test-Path -LiteralPath $outputPath)) { throw "Missing generated audit: $outputPath" }
    if ((Get-Content -LiteralPath $outputPath -Raw) -ne $rendered) { throw 'Generated Stage 6 building audit is stale' }
    Write-Output "PASS: $($catalogue.chains.Count) chains / $($rows.Count) tiers; differentiated audit is current"
} else {
    [System.IO.File]::WriteAllText($outputPath, $rendered, [System.Text.UTF8Encoding]::new($false))
    Write-Output "WROTE: $outputPath ($($catalogue.chains.Count) chains / $($rows.Count) tiers)"
}
