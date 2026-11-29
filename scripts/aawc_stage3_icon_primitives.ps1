$ErrorActionPreference = 'Stop'

Add-Type -AssemblyName System.Drawing

function New-AawcPointArray([int[]]$Coordinates) {
    if (($Coordinates.Count % 2) -ne 0) { throw 'Point coordinates must be x/y pairs' }
    $points = [System.Drawing.Point[]]::new($Coordinates.Count / 2)
    for ($index = 0; $index -lt $Coordinates.Count; $index += 2) {
        $points[$index / 2] = [System.Drawing.Point]::new($Coordinates[$index], $Coordinates[$index + 1])
    }
    return ,$points
}

function Add-AawcPolygon($Graphics, $Brush, [int[]]$Coordinates) {
    $Graphics.FillPolygon($Brush, (New-AawcPointArray $Coordinates))
}

function Add-AawcLine($Graphics, $Pen, [int[]]$Coordinates) {
    $Graphics.DrawLines($Pen, (New-AawcPointArray $Coordinates))
}

function Add-AawcHouse($Graphics, $Brush, [int]$Variant) {
    Add-AawcPolygon $Graphics $Brush @(42, 116, 128, 42, 214, 116)
    $Graphics.FillRectangle($Brush, 58, 108, 140, 104)
    $Graphics.FillRectangle($Brush, 184 - (($Variant % 3) * 18), 62, 18, 58)
    if (($Variant % 2) -eq 0) { $Graphics.FillRectangle($Brush, 28, 198, 200, 18) }
}

function Add-AawcFort($Graphics, $Brush, [int]$Variant) {
    $Graphics.FillRectangle($Brush, 42, 104, 172, 108)
    $Graphics.FillRectangle($Brush, 28, 72, 50, 144)
    $Graphics.FillRectangle($Brush, 178, 72, 50, 144)
    foreach ($x in @(28, 53, 178, 203)) { $Graphics.FillRectangle($Brush, $x, 54, 18, 34) }
    for ($x = 86; $x -le 158; $x += 36) { $Graphics.FillRectangle($Brush, $x, 86, 18, 34) }
    if (($Variant % 2) -eq 1) { Add-AawcPolygon $Graphics $Brush @(28, 54, 53, 24, 78, 54) }
}

function Add-AawcFarm($Graphics, $Brush, $Pen, [int]$Variant) {
    $Graphics.FillRectangle($Brush, 30, 202, 196, 18)
    for ($x = 54; $x -le 202; $x += 37) {
        Add-AawcLine $Graphics $Pen @($x, 205, $($x + ((($Variant % 3) - 1) * 5)), 70)
        Add-AawcPolygon $Graphics $Brush @($x, 92, $($x - 26), 68, $($x - 4), 112)
        Add-AawcPolygon $Graphics $Brush @($x, 126, $($x + 26), 102, $($x + 4), 146)
    }
}

function Add-AawcWater($Graphics, $Brush, $Pen, [int]$Variant) {
    Add-AawcPolygon $Graphics $Brush @(34, 150, 222, 150, 194, 198, 62, 198)
    $Graphics.FillRectangle($Brush, 118, 58, 18, 94)
    Add-AawcPolygon $Graphics $Brush @(136, 62, 194, 134, 136, 134)
    if (($Variant % 2) -eq 1) { Add-AawcPolygon $Graphics $Brush @(116, 82, 62, 136, 116, 136) }
    Add-AawcLine $Graphics $Pen @(30, 222, 68, 206, 106, 222, 144, 206, 182, 222, 226, 206)
}

function Add-AawcMine($Graphics, $Brush, $Pen, [int]$Variant) {
    Add-AawcPolygon $Graphics $Brush @(28, 210, 88, 86, 126, 144, 164, 64, 228, 210)
    Add-AawcLine $Graphics $Pen @(62, 70, 190, 190)
    Add-AawcLine $Graphics $Pen @(54, 78, 92, 42, 130, 78)
    if (($Variant % 2) -eq 1) { $Graphics.FillEllipse($Brush, 174, 44, 34, 34) }
}

function Add-AawcMilitary($Graphics, $Brush, $Pen, [int]$Variant) {
    Add-AawcPolygon $Graphics $Brush @(128, 40, 202, 70, 190, 164, 128, 218, 66, 164, 54, 70)
    Add-AawcLine $Graphics $Pen @(42, 208, 210, 52)
    Add-AawcLine $Graphics $Pen @(46, 48, 214, 208)
    if (($Variant % 3) -eq 0) { $Graphics.FillRectangle($Brush, 92, 104, 72, 18) }
}

function Add-AawcCivic($Graphics, $Brush, $Pen, [int]$Variant) {
    Add-AawcPolygon $Graphics $Brush @(34, 92, 128, 40, 222, 92)
    $Graphics.FillRectangle($Brush, 30, 92, 196, 18)
    foreach ($x in @(52, 94, 136, 178)) { $Graphics.FillRectangle($Brush, $x, 104, 22, 92) }
    $Graphics.FillRectangle($Brush, 26, 194, 204, 24)
    if (($Variant % 2) -eq 1) { $Graphics.FillEllipse($Brush, 108, 52, 40, 40) }
}

function Add-AawcFaith($Graphics, $Brush, $Pen, [int]$Variant) {
    Add-AawcPolygon $Graphics $Brush @(44, 120, 128, 42, 212, 120)
    $Graphics.FillRectangle($Brush, 58, 112, 140, 102)
    $Graphics.FillRectangle($Brush, 118, 22, 20, 72)
    $Graphics.FillRectangle($Brush, 96, 42, 64, 18)
    if (($Variant % 2) -eq 1) { $Graphics.FillEllipse($Brush, 102, 130, 52, 52) }
}

function Add-AawcIndustry($Graphics, $Brush, $Pen, [int]$Variant) {
    $Graphics.FillEllipse($Brush, 68, 58, 120, 120)
    foreach ($angle in 0..7) {
        $x = 118 + [int](72 * [Math]::Cos($angle * [Math]::PI / 4))
        $y = 108 + [int](72 * [Math]::Sin($angle * [Math]::PI / 4))
        $Graphics.FillRectangle($Brush, $x, $y, 28, 28)
    }
    $Graphics.FillRectangle($Brush, 42, 184, 172, 30)
    if (($Variant % 2) -eq 1) { Add-AawcPolygon $Graphics $Brush @(74, 54, 110, 24, 146, 54) }
}

function Add-AawcNature($Graphics, $Brush, $Pen, [int]$Variant) {
    $Graphics.FillRectangle($Brush, 116, 104, 24, 116)
    $Graphics.FillEllipse($Brush, 70, 40, 116, 108)
    $Graphics.FillEllipse($Brush, 40, 82, 92, 80)
    $Graphics.FillEllipse($Brush, 124, 82, 92, 80)
    if (($Variant % 2) -eq 1) { $Graphics.FillEllipse($Brush, 102, 20, 52, 52) }
}

function Add-AawcAnimal($Graphics, $Brush, $Pen, [int]$Variant) {
    $Graphics.FillEllipse($Brush, 54, 92, 136, 86)
    $Graphics.FillEllipse($Brush, 160, 66, 58, 58)
    $Graphics.FillRectangle($Brush, 78, 158, 20, 62)
    $Graphics.FillRectangle($Brush, 154, 158, 20, 62)
    Add-AawcPolygon $Graphics $Brush @(184, 72, 196, 38, 208, 78)
    Add-AawcLine $Graphics $Pen @(62, 104, 34, 72)
    if (($Variant % 2) -eq 1) { $Graphics.FillEllipse($Brush, 182, 86, 10, 10) }
}

function Add-AawcPirate($Graphics, $Brush, $Pen, [int]$Variant) {
    $Graphics.FillEllipse($Brush, 62, 38, 132, 126)
    Add-AawcPolygon $Graphics $Brush @(84, 138, 172, 138, 160, 202, 96, 202)
    Add-AawcLine $Graphics $Pen @(44, 212, 212, 54)
    Add-AawcLine $Graphics $Pen @(44, 54, 212, 212)
    if (($Variant % 2) -eq 1) { $Graphics.FillRectangle($Brush, 42, 30, 172, 22) }
}

function Add-AawcFoundationAccent($Graphics, $Brush, [int]$Index) {
    # A wide attached foundation varies the otherwise shared construction
    # vocabulary without resorting to dots, colour, or hairline detail.  The
    # subject above remains the recognisable chain cue; this is only the
    # chain's architectural treatment (stepped, arched or buttressed).
    for ($bit = 0; $bit -lt 8; $bit++) {
        if (($Index -band (1 -shl $bit)) -ne 0) {
            $x = 14 + ($bit * 30)
            if (($bit % 2) -eq 0) { Add-AawcPolygon $Graphics $Brush @($x,254,$($x+12),220,$($x+24),254) }
            else { $Graphics.FillRectangle($Brush, $x, 228, 24, 28) }
        }
    }
}

# Stage 3 construction icons are deliberately read as a subject first, and a
# building family second.  The original blocker-derived delivery format gives
# CK3 the plate, colour and disabled-state treatment; these opaque silhouettes
# must therefore carry the entire identity at the menu's small icon size.
#
# These are broad, curved emblem silhouettes instead of miniature perspective
# drawings.  A flat black supplied by the runtime is easier to read than fine
# colour detail, and avoids putting an incompatible baked plate behind an icon.
function Add-AawcSheaf($Graphics, $Brush, $Pen, [int]$Variant) {
    Add-AawcLine $Graphics $Pen @(128,218,112,72)
    Add-AawcLine $Graphics $Pen @(128,218,144,72)
    Add-AawcLine $Graphics $Pen @(128,218,78,104)
    Add-AawcLine $Graphics $Pen @(128,218,178,104)
    foreach ($y in @(84,116,148)) {
        Add-AawcPolygon $Graphics $Brush @(110,$y,70,($y-22),96,($y+12))
        Add-AawcPolygon $Graphics $Brush @(146,$y,186,($y-22),160,($y+12))
    }
    $Graphics.FillEllipse($Brush,76,190,104,30)
}

function Add-AawcBeehive($Graphics, $Brush, $Pen, [int]$Variant) {
    $Graphics.FillEllipse($Brush,56,42,144,154)
    foreach ($y in @(82,118,154)) { Add-AawcLine $Graphics $Pen @(62,$y,194,$y) }
    $Graphics.FillEllipse($Brush,108,142,40,28)
    Add-AawcLine $Graphics $Pen @(70,46,94,24,116,48)
    Add-AawcLine $Graphics $Pen @(166,46,190,24,212,48)
}

function Add-AawcTarget($Graphics, $Brush, $Pen, [int]$Variant) {
    $Graphics.FillEllipse($Brush,42,42,172,172)
    $clear = [System.Drawing.SolidBrush]::new([System.Drawing.Color]::Transparent)
    try { $Graphics.FillEllipse($clear,76,76,104,104) } finally { $clear.Dispose() }
    $Graphics.FillEllipse($Brush,112,112,32,32)
    Add-AawcLine $Graphics $Pen @(40,216,202,48)
    Add-AawcPolygon $Graphics $Brush @(192,40,224,26,210,58)
    Add-AawcPolygon $Graphics $Brush @(184,70,214,80,202,98)
}

function Add-AawcHammer($Graphics, $Brush, $Pen, [int]$Variant) {
    Add-AawcPolygon $Graphics $Brush @(42,50,156,50,174,76,144,94,42,94)
    Add-AawcLine $Graphics $Pen @(140,80,68,214)
    Add-AawcPolygon $Graphics $Brush @(42,196,176,196,202,220,30,220)
}

function Add-AawcBarrel($Graphics, $Brush, $Pen, [int]$Variant) {
    $Graphics.FillEllipse($Brush,54,36,148,44)
    $Graphics.FillEllipse($Brush,54,174,148,44)
    $Graphics.FillRectangle($Brush,54,58,148,138)
    foreach ($x in @(86,160)) { Add-AawcLine $Graphics $Pen @($x,44,$x,208) }
    Add-AawcLine $Graphics $Pen @(58,118,198,118)
}

function Add-AawcMoat($Graphics, $Brush, $Pen, [int]$Variant) {
    $Graphics.FillEllipse($Brush,22,38,212,184)
    $clear = [System.Drawing.SolidBrush]::new([System.Drawing.Color]::Transparent)
    try { $Graphics.FillEllipse($clear,48,62,160,136) } finally { $clear.Dispose() }
    $Graphics.FillRectangle($Brush,84,88,88,84)
    foreach ($x in @(84,112,140,168)) { $Graphics.FillRectangle($Brush,$x,68,16,30) }
    Add-AawcLine $Graphics $Pen @(36,198,72,184,108,198,144,184,180,198,218,184)
}

function Add-AawcTomb($Graphics, $Brush, $Pen, [int]$Variant) {
    $Graphics.FillRectangle($Brush,64,86,128,126)
    $Graphics.FillEllipse($Brush,64,38,128,96)
    Add-AawcLine $Graphics $Pen @(128,58,128,164)
    Add-AawcLine $Graphics $Pen @(94,94,162,94)
    $Graphics.FillEllipse($Brush,38,198,180,26)
}

function Add-AawcCamel($Graphics, $Brush, $Pen, [int]$Variant) {
    $Graphics.FillEllipse($Brush,38,114,134,70)
    $Graphics.FillEllipse($Brush,72,62,58,82)
    $Graphics.FillEllipse($Brush,146,70,56,52)
    $Graphics.FillRectangle($Brush,62,172,20,50)
    $Graphics.FillRectangle($Brush,136,172,20,50)
    Add-AawcLine $Graphics $Pen @(190,86,216,56)
}

function Add-AawcElephant($Graphics, $Brush, $Pen, [int]$Variant) {
    $Graphics.FillEllipse($Brush,36,82,146,108)
    $Graphics.FillEllipse($Brush,156,62,70,70)
    $Graphics.FillRectangle($Brush,192,114,24,92)
    $Graphics.FillRectangle($Brush,62,174,22,46)
    $Graphics.FillRectangle($Brush,142,174,22,46)
    Add-AawcLine $Graphics $Pen @(178,112,154,148,178,166)
}

function Add-AawcScroll($Graphics, $Brush, $Pen, [int]$Variant) {
    $Graphics.FillEllipse($Brush,48,30,160,44)
    $Graphics.FillEllipse($Brush,48,182,160,44)
    $Graphics.FillRectangle($Brush,48,52,160,152)
    foreach ($y in @(88,124,160)) { Add-AawcLine $Graphics $Pen @(76,$y,180,$y) }
}

function Add-AawcCaravan($Graphics, $Brush, $Pen, [int]$Variant) {
    Add-AawcPolygon $Graphics $Brush @(34,126,110,58,188,126)
    $Graphics.FillRectangle($Brush,48,120,126,62)
    foreach ($x in @(72,154)) { $Graphics.FillEllipse($Brush,$x,166,50,50) }
    Add-AawcLine $Graphics $Pen @(34,186,214,186)
}

function Add-AawcShip($Graphics, $Brush, $Pen, [int]$Variant) {
    Add-AawcPolygon $Graphics $Brush @(30,164,224,164,188,210,66,210)
    Add-AawcLine $Graphics $Pen @(128,44,128,166)
    Add-AawcPolygon $Graphics $Brush @(134,54,202,136,134,136)
    Add-AawcPolygon $Graphics $Brush @(118,74,66,142,118,142)
    Add-AawcLine $Graphics $Pen @(36,224,72,210,108,224,144,210,180,224,218,210)
}

function Add-AawcFish($Graphics, $Brush, $Pen, [int]$Variant) {
    $Graphics.FillEllipse($Brush,38,84,136,88)
    Add-AawcPolygon $Graphics $Brush @(164,128,222,76,222,180)
    Add-AawcPolygon $Graphics $Brush @(96,84,126,44,138,86)
    Add-AawcLine $Graphics $Pen @(48,128,156,128)
    $Graphics.FillEllipse($Brush,72,108,16,16)
}

function Add-AawcLighthouse($Graphics, $Brush, $Pen, [int]$Variant) {
    Add-AawcPolygon $Graphics $Brush @(70,212,186,212,166,88,90,88)
    $Graphics.FillRectangle($Brush,82,62,92,34)
    Add-AawcPolygon $Graphics $Brush @(70,62,128,26,186,62)
    Add-AawcLine $Graphics $Pen @(58,74,26,52)
    Add-AawcLine $Graphics $Pen @(198,74,230,52)
}

function Add-AawcQuarry($Graphics, $Brush, $Pen, [int]$Variant) {
    Add-AawcPolygon $Graphics $Brush @(28,204,72,106,118,156,162,72,228,204)
    Add-AawcLine $Graphics $Pen @(46,206,92,138,136,206,180,116,214,206)
    $Graphics.FillEllipse($Brush,100,38,58,58)
}

function Add-AawcTree($Graphics, $Brush, $Pen, [int]$Variant) {
    $Graphics.FillRectangle($Brush,112,132,32,88)
    $Graphics.FillEllipse($Brush,46,40,164,128)
    $Graphics.FillEllipse($Brush,74,20,110,86)
    Add-AawcLine $Graphics $Pen @(52,216,204,216)
}

function Add-AawcWheel($Graphics, $Brush, $Pen, [int]$Variant) {
    $Graphics.FillEllipse($Brush,38,38,180,180)
    foreach ($angle in 0..5) {
        $x=128+[int](78*[Math]::Cos($angle*[Math]::PI/3)); $y=128+[int](78*[Math]::Sin($angle*[Math]::PI/3))
        Add-AawcLine $Graphics $Pen @(128,128,$x,$y)
    }
    $Graphics.FillEllipse($Brush,108,108,40,40)
}

function Add-AawcWindmill($Graphics, $Brush, $Pen, [int]$Variant) {
    Add-AawcPolygon $Graphics $Brush @(74,216,182,216,158,96,98,96)
    $Graphics.FillEllipse($Brush,106,70,44,44)
    Add-AawcLine $Graphics $Pen @(128,92,128,22)
    Add-AawcLine $Graphics $Pen @(128,92,202,54)
    Add-AawcLine $Graphics $Pen @(128,92,184,166)
    Add-AawcLine $Graphics $Pen @(128,92,58,132)
}

function Add-AawcBath($Graphics, $Brush, $Pen, [int]$Variant) {
    $Graphics.FillEllipse($Brush,36,120,184,86)
    Add-AawcPolygon $Graphics $Brush @(52,110,76,66,100,110,124,50,148,110,172,66,204,110)
    Add-AawcLine $Graphics $Pen @(44,178,212,178)
}

function Add-AawcMask($Graphics, $Brush, $Pen, [int]$Variant) {
    $Graphics.FillEllipse($Brush,58,34,140,168)
    $Graphics.FillEllipse($Brush,84,90,28,20)
    $Graphics.FillEllipse($Brush,144,90,28,20)
    Add-AawcLine $Graphics $Pen @(92,156,164,156)
    Add-AawcPolygon $Graphics $Brush @(86,194,128,224,170,194)
}

function Add-AawcTemple($Graphics, $Brush, $Pen, [int]$Variant) {
    Add-AawcPolygon $Graphics $Brush @(30,94,128,32,226,94)
    foreach ($x in @(52,94,136,178)) { $Graphics.FillRectangle($Brush,$x,92,22,106) }
    $Graphics.FillRectangle($Brush,32,196,192,26)
    $Graphics.FillRectangle($Brush,118,14,20,48)
}

function Add-AawcChain($Graphics, $Brush, $Pen, [int]$Variant) {
    $Graphics.FillEllipse($Brush,26,74,100,100)
    $Graphics.FillEllipse($Brush,130,74,100,100)
    Add-AawcLine $Graphics $Pen @(88,152,168,96)
    Add-AawcLine $Graphics $Pen @(40,212,216,212)
}

function Add-AawcAmber($Graphics, $Brush, $Pen, [int]$Variant) {
    Add-AawcPolygon $Graphics $Brush @(128,28,194,104,164,208,92,208,62,104)
    $clear = [System.Drawing.SolidBrush]::new([System.Drawing.Color]::Transparent)
    try { $Graphics.FillEllipse($clear,106,100,44,62) } finally { $clear.Dispose() }
    Add-AawcLine $Graphics $Pen @(50,218,206,218)
}

function Add-AawcSubject($Graphics, $Brush, $Pen, [string]$Name, [int]$Variant) {
    switch -Regex ($Name) {
        '^(apiaries)$' { Add-AawcBeehive $Graphics $Brush $Pen $Variant; break }
        '^(cereal_fields|farm_estates|hill_farms|steppe_farms|urban_farms|duchy_agricultural_estates|stilted_granaries)$' { Add-AawcSheaf $Graphics $Brush $Pen $Variant; break }
        '^(archery_ranges|archery_yards)$' { Add-AawcTarget $Graphics $Brush $Pen $Variant; break }
        '^(blacksmiths|smiths)$' { Add-AawcHammer $Graphics $Brush $Pen $Variant; break }
        '^(breweries)$' { Add-AawcBarrel $Graphics $Brush $Pen $Variant; break }
        '^(building_moat)$' { Add-AawcMoat $Graphics $Brush $Pen $Variant; break }
        '^(burial_site|charnel_grounds|tower_of_silence)$' { Add-AawcTomb $Graphics $Brush $Pen $Variant; break }
        '^(camel_farms)$' { Add-AawcCamel $Graphics $Brush $Pen $Variant; break }
        '^(elephant_pens)$' { Add-AawcElephant $Graphics $Brush $Pen $Variant; break }
        '^(capital_bureau|tax_assessor|examination_hall|scholars_quarters|scriptorium)$' { Add-AawcScroll $Graphics $Brush $Pen $Variant; break }
        '^(caravanserai)$' { Add-AawcCaravan $Graphics $Brush $Pen $Variant; break }
        '^(common_tradeport|duchy_grand_harbor|river_docks|shipwrights|kora_kora_yards)$' { Add-AawcShip $Graphics $Brush $Pen $Variant; break }
        '^(coastal_fisheries|river_fisheries|murex_farm)$' { Add-AawcFish $Graphics $Brush $Pen $Variant; break }
        '^(lighthouse)$' { Add-AawcLighthouse $Graphics $Brush $Pen $Variant; break }
        '^(amber_collection)$' { Add-AawcAmber $Graphics $Brush $Pen $Variant; break }
        '^(gold_mines|silver_mines|iron_island_mines|quarries|peat_quarries|saltworks)$' { Add-AawcQuarry $Graphics $Brush $Pen $Variant; break }
        '^(godswood|ironwood|logging_camps|royal_forest|orchards)$' { Add-AawcTree $Graphics $Brush $Pen $Variant; break }
        '^(watermills)$' { Add-AawcWheel $Graphics $Brush $Pen $Variant; break }
        '^(windmills|wind_furnace)$' { Add-AawcWindmill $Graphics $Brush $Pen $Variant; break }
        '^(public_baths|sacred_pool|water_temples)$' { Add-AawcBath $Graphics $Brush $Pen $Variant; break }
        '^(duchy_royal_theatre|leisure_palace|wantilan)$' { Add-AawcMask $Graphics $Brush $Pen $Variant; break }
        '^(citadel_shrine|temple_citadel|vihara_halls|monastic_schools|oath_|megalith|great_megalith)$' { Add-AawcTemple $Graphics $Brush $Pen $Variant; break }
        '^slave_' { Add-AawcChain $Graphics $Brush $Pen $Variant; break }
        'pirate' { Add-AawcPirate $Graphics $Brush $Pen $Variant; break }
        '^(camel|cavalry|horse|stables)' { Add-AawcAnimal $Graphics $Brush $Pen $Variant; break }
        '^(wall|fort|rampart|palisade|outpost|watchtower|citadel)' { Add-AawcFort $Graphics $Brush $Variant; break }
        '^(paddy|pastures|vineyard|plantations|spice|terraced|hillside|irrigation|qanats)' { Add-AawcFarm $Graphics $Brush $Pen $Variant; break }
        '^(barracks|military|war_|warrior|joust|mustering|regimental|siege|armory|powder|march$|hunting)' { Add-AawcMilitary $Graphics $Brush $Pen $Variant; break }
        '^(guild|market|public_squares|duchy_civic|duchy_grand_hospital|hospices|infirmaries|academy|monument|scholastic)' { Add-AawcCivic $Graphics $Brush $Pen $Variant; break }
        '^(leather|workshops|dragon_kiln|glass_gardens|sewers|waterworks)' { Add-AawcIndustry $Graphics $Brush $Pen $Variant; break }
        '^(tribe|longhouses|village_cottages|urban_tenements)' { Add-AawcHouse $Graphics $Brush $Variant; break }
        default { Add-AawcHouse $Graphics $Brush $Variant; break }
    }
}

function New-AawcStage3Icon([string]$ChainId, [int]$Index) {
    $bitmap = [System.Drawing.Bitmap]::new(256, 256, [System.Drawing.Imaging.PixelFormat]::Format32bppArgb)
    $graphics = [System.Drawing.Graphics]::FromImage($bitmap)
    $brush = [System.Drawing.SolidBrush]::new([System.Drawing.Color]::Black)
    $pen = [System.Drawing.Pen]::new([System.Drawing.Color]::Black, 18)
    try {
        $graphics.CompositingMode = [System.Drawing.Drawing2D.CompositingMode]::SourceCopy
        $graphics.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::None
        $graphics.PixelOffsetMode = [System.Drawing.Drawing2D.PixelOffsetMode]::None
        $graphics.Clear([System.Drawing.Color]::Transparent)
        $pen.StartCap = [System.Drawing.Drawing2D.LineCap]::Square
        $pen.EndCap = [System.Drawing.Drawing2D.LineCap]::Square
        $pen.LineJoin = [System.Drawing.Drawing2D.LineJoin]::Miter

        $name = $ChainId -replace '^aawc_', ''
        $variant = $Index % 6
        Add-AawcSubject $graphics $brush $pen $name $variant

        # The subject itself carries recognition; the attached foundation is
        # deliberately broad enough to remain visible at normal menu size.
        Add-AawcFoundationAccent $graphics $brush $Index
        return $bitmap
    } catch {
        $bitmap.Dispose()
        throw
    } finally {
        $pen.Dispose()
        $brush.Dispose()
        $graphics.Dispose()
    }
}
