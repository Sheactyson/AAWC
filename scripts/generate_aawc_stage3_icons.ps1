[CmdletBinding()]
param([switch]$Check)

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$renderer = Join-Path $PSScriptRoot 'generate_aawc_native_building_icons.ps1'
$composer = Join-Path $PSScriptRoot 'compose_aawc_stage3_icon_sources.ps1'
$aiSources = Join-Path $root 'catalogue/stage3/icon_sources/ai_final'
if(-not (Test-Path -LiteralPath $renderer)){throw "Missing native icon renderer: $renderer"}
if(-not (Test-Path -LiteralPath $composer)){throw "Missing painted source composer: $composer"}

if($Check) {
    & $renderer -Check
    exit $LASTEXITCODE
}

# Compose transient per-ID sources from the compact named painted sheets before
# rendering. This prevents stale or partial artwork from ever selecting the
# retired geometric renderer.
& $composer
if($LASTEXITCODE -ne 0){ exit $LASTEXITCODE }
& $renderer -AiSourceDir $aiSources
exit $LASTEXITCODE
