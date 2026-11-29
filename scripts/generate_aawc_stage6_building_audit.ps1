param(
    [switch]$Check
)

$ErrorActionPreference = 'Stop'
$repoRoot = Split-Path -Parent $PSScriptRoot
$cataloguePath = Join-Path $repoRoot 'catalogue/stage3/catalogue.json'
$chainSourcePath = Join-Path $repoRoot 'evidence/stage3/imported/AAWC_Reforging_Proposed_Building_Chains_v2.csv'
$policyPath = Join-Path $repoRoot 'catalogue/stage6/military_building_audit_policy.json'
$outputPath = Join-Path $repoRoot 'evidence/stage6/AAWC_STAGE6_BUILDING_MILITARY_AUDIT.csv'

$catalogue = Get-Content -LiteralPath $cataloguePath -Raw | ConvertFrom-Json
$sourceRows = Import-Csv -LiteralPath $chainSourcePath
$policy = Get-Content -LiteralPath $policyPath -Raw | ConvertFrom-Json
$sourceById = @{}
foreach ($row in $sourceRows) { $sourceById[$row.chain_id] = $row }

if ($catalogue.chains.Count -ne $policy.catalogue_contract.active_chains) {
    throw "Active chain count drift: $($catalogue.chains.Count)"
}

$rows = foreach ($chain in $catalogue.chains) {
    $chainId = $chain.id
    if (-not $sourceById.ContainsKey($chainId)) { throw "Missing chain-source row: $chainId" }
    $source = $sourceById[$chainId]
    $assignment = $policy.assignments.PSObject.Properties[$chainId].Value
    $specificExclusion = $policy.specific_exclusions.PSObject.Properties[$chainId].Value
    if ($assignment) {
        $ladder = $policy.ladders.PSObject.Properties[$assignment.ladder].Value
        foreach ($field in @('young_rate_bonus_pct','older_rate_bonus_pct','young_capacity_pp','older_capacity_pp')) {
            if ($ladder.$field.Count -ne $chain.levels.Count) {
                throw "Ladder $($assignment.ladder) field $field does not match $chainId tier count"
            }
        }
    }
    else {
        $categoryReason = $policy.category_exclusions.PSObject.Properties[$source.category].Value
        $reason = if ($specificExclusion) { $specificExclusion } elseif ($categoryReason) { $categoryReason } else { $policy.category_exclusions.default }
    }

    for ($index = 0; $index -lt $chain.levels.Count; $index++) {
        $level = $chain.levels[$index]
        [pscustomobject][ordered]@{
            chain_id = $chainId
            display_name = $source.display_name
            category = $source.category
            tier_id = $level.id
            tier = $level.tier
            tier_count = $chain.levels.Count
            disposition = if ($assignment) { $assignment.channel } else { 'excluded' }
            young_adults = if ($assignment) { 'eligible' } else { 'no_effect' }
            older_adults = if ($assignment) { 'eligible' } else { 'no_effect' }
            children = 'ineligible'
            elderly = 'ineligible'
            young_rate_bonus_pct = if ($assignment) { $ladder.young_rate_bonus_pct[$index] } else { 0 }
            older_rate_bonus_pct = if ($assignment) { $ladder.older_rate_bonus_pct[$index] } else { 0 }
            young_capacity_pp = if ($assignment) { $ladder.young_capacity_pp[$index] } else { 0 }
            older_capacity_pp = if ($assignment) { $ladder.older_capacity_pp[$index] } else { 0 }
            rationale = if ($assignment) { $assignment.rationale } else { $reason }
            replacement_semantics = 'current_tier_only'
        }
    }
}

if ($rows.Count -ne $policy.catalogue_contract.active_levels) {
    throw "Active level count drift: $($rows.Count)"
}

$csv = $rows | ConvertTo-Csv -NoTypeInformation
$rendered = ($csv -join "`r`n") + "`r`n"
if ($Check) {
    if (-not (Test-Path -LiteralPath $outputPath)) { throw "Missing generated audit: $outputPath" }
    $existing = Get-Content -LiteralPath $outputPath -Raw
    if ($existing -ne $rendered) { throw 'Generated Stage 6 building audit is stale' }
    Write-Output "PASS: $($catalogue.chains.Count) chains / $($rows.Count) tiers; generated audit is current"
}
else {
    [System.IO.File]::WriteAllText($outputPath, $rendered, [System.Text.UTF8Encoding]::new($false))
    Write-Output "WROTE: $outputPath ($($catalogue.chains.Count) chains / $($rows.Count) tiers)"
}
