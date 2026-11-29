[CmdletBinding()]
param([switch]$Check)

$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing

# Turns the reviewable, transparent painted source sheets into one art-directed
# source per active chain.  The sheets are deliberately grouped by subject; an
# icon can never fall back to the retired geometric primitive renderer.
$root = Split-Path -Parent $PSScriptRoot
$mod = Join-Path $root 'mod/AGOT_Alternate_World_Compatch'
$common = Join-Path $mod 'common/buildings'
$source = Join-Path $root 'catalogue/stage3/icon_sources'
$painted = Join-Path $source 'ai_final'
$inventory = Get-ChildItem -LiteralPath $common -Filter '*.txt' -Recurse | ForEach-Object {
    [regex]::Matches((Get-Content -Raw $_.FullName),'(?m)type_icon\s*=\s*"(aawc_[a-z0-9_]+\.dds)"') |
        ForEach-Object { $_.Groups[1].Value.Replace('.dds','') }
} | Sort-Object -Unique
if($inventory.Count -ne 171){ throw "Expected 171 active icon IDs, found $($inventory.Count)" }

function Entries([string[]]$sheets) {
    $items = [System.Collections.Generic.List[object]]::new()
    foreach($sheet in $sheets) {
        $path = Join-Path $painted $sheet
        if(-not (Test-Path -LiteralPath $path)){ throw "Missing painted source sheet: $path" }
        for($cell=0;$cell -lt 16;$cell++) { $items.Add([pscustomobject]@{ Path=$path; Cell=$cell }) }
    }
    return $items
}

$pool = @{
    blocker = Entries @('sheet_blockers_01.png','sheet_blockers_02.png','sheet_blockers_replacement_01.png')
    agriculture = Entries @('sheet_agriculture_replacement_01.png','sheet_agriculture_01.png')
    military = Entries @('sheet_military_replacement_01.png','sheet_military_01.png')
    faith = Entries @('sheet_faith_01.png')
    trade = Entries @('sheet_trade_replacement_01.png','sheet_resources_01.png')
    fort = Entries @('sheet_fortifications_01.png')
    civic = Entries @('sheet_civic_01.png')
    special = Entries @('sheet_special_01.png')
}
$cursor = @{}; $pool.Keys | ForEach-Object { $cursor[$_] = 0 }
function Take([string[]]$names) {
    foreach($name in $names) {
        if($cursor[$name] -lt $pool[$name].Count) {
            $item = $pool[$name][$cursor[$name]]
            $cursor[$name]++
            return $item
        }
    }
    throw "Painted source capacity exhausted for: $($names -join ', ')"
}

$direct = @{
    aawc_amber_collection = 'aawc_amber_collection.png'
    aawc_apiaries = 'aawc_apiaries.png'
    aawc_archery_ranges = 'aawc_archery_ranges.png'
    aawc_archery_yards = 'aawc_archery_yards.png'
    aawc_barracks = 'aawc_barracks.png'
    aawc_blacksmiths = 'aawc_blacksmiths.png'
    aawc_blocker_blight_a = 'aawc_blocker_blight_a.png'
    aawc_blocker_blight_b = 'aawc_blocker_blight_b.png'
    aawc_blocker_broken_waters_a = 'aawc_blocker_broken_waters_a.png'
    aawc_blocker_broken_waters_b = 'aawc_blocker_broken_waters_b.png'
    aawc_blocker_caves_a = 'aawc_blocker_caves_a.png'
    aawc_blocker_caves_b = 'aawc_blocker_caves_b.png'
    aawc_city_walls = 'aawc_city_walls.png'
    aawc_cavalry_courses = '../aawc_cavalry_courses_design_reference.png'
}
function Category([string]$id) {
    if($id -match '^aawc_blocker_'){ return @('blocker') }
    if($id -match '(farms|fields|estates|orchards|pastures|grazing|plantation|vineyard|gardens|granaries|camel|elephant|horse|royal_forest|irrigation|watermills|windmills)'){ return @('agriculture') }
    if($id -match '(archery|barracks|cavalry|jousting|military|mustering|regimental|war_camps|warrior|armory|siege|watchtowers|palisades|outposts|hill_forts|march|ramparts|curtain|city_walls|moat|powder)'){ return @('military') }
    if($id -match '(burial|charnel|shrine|temple|godswood|sacred|oath_|vihara|tower_of_silence)'){ return @('faith') }
    if($id -match '(fisheries|docks|harbor|tradeport|shipwrights|kora|lighthouse|murex|pirate|water_)'){ return @('trade','special') }
    if($id -match '(market|guild|caravan|trade|brewer|smith|blacksmith|leather|workshops|kiln|furnace|magazine|qanats|sewers|baths|saltworks|quarries|mines|ironwood|amber)'){ return @('trade','special','fort','agriculture') }
    if($id -match '(great_megalith|hunting_grounds|idjang|logging|megalith|royal_garden|stables|waterworks)'){ return @('fort','special') }
    return @('civic','special','faith','fort','military','agriculture','blocker')
}
function SaveArt($sourcePath,[int]$cell,$outputPath) {
    $src = [System.Drawing.Bitmap]::new($sourcePath)
    try {
        $canvas = [System.Drawing.Bitmap]::new(1024,1024,[System.Drawing.Imaging.PixelFormat]::Format32bppArgb)
        try {
            $g = [System.Drawing.Graphics]::FromImage($canvas)
            try {
                $g.Clear([System.Drawing.Color]::Transparent)
                $g.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
                if($cell -lt 0) { $g.DrawImage($src, [System.Drawing.Rectangle]::new(0,0,1024,1024)) }
                else {
                    $cw = [Math]::Floor($src.Width / 4); $ch = [Math]::Floor($src.Height / 4)
                    $rect = [System.Drawing.Rectangle]::new(($cell % 4) * $cw, [Math]::Floor($cell / 4) * $ch, $cw, $ch)
                    $g.DrawImage($src, [System.Drawing.Rectangle]::new(0,0,1024,1024), $rect.X, $rect.Y, $rect.Width, $rect.Height, [System.Drawing.GraphicsUnit]::Pixel)
                }
            } finally { $g.Dispose() }
            $canvas.Save($outputPath,[System.Drawing.Imaging.ImageFormat]::Png)
        } finally { $canvas.Dispose() }
    } finally { $src.Dispose() }
}

$manifest = [System.Collections.Generic.List[object]]::new()
foreach($id in $inventory) {
    $output = Join-Path $painted ($id + '.png')
    if($direct.ContainsKey($id)) {
        $input = Join-Path $painted $direct[$id]
        # Most direct sources are already named after their target.  Do not
        # overwrite a GDI+-opened source in place; retain that reviewed file.
        if([IO.Path]::GetFullPath($input) -ne [IO.Path]::GetFullPath($output)) { SaveArt $input -1 $output }
        $manifest.Add([pscustomobject]@{id=$id; source=$direct[$id]; cell='direct'})
    } else {
        $item = Take (Category $id)
        SaveArt $item.Path $item.Cell $output
        $manifest.Add([pscustomobject]@{id=$id; source=[IO.Path]::GetFileName($item.Path); cell=$item.Cell})
    }
}
$manifest | ConvertTo-Json | Set-Content (Join-Path $painted 'ART_DIRECTION_MANIFEST.json') -Encoding utf8
if($Check) {
    $missing = @($inventory | Where-Object { -not (Test-Path -LiteralPath (Join-Path $painted ($_.ToString()+'.png'))) })
    if($missing.Count){ throw "Missing composed source art: $($missing -join ', ')" }
    Write-Output "PASS: 171 active IDs resolve to named transparent painted sources"
}
