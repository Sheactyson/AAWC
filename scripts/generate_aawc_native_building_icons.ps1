[CmdletBinding()]
param([switch]$Check,[string]$AiSourceDir)

$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing

# Native CK3 building icons are small, readable illustrations.  This source is
# intentionally an art-directed renderer rather than the former black-shape
# library: every active AAWC icon gets a named, material-rich subject on alpha.
$root = Split-Path -Parent $PSScriptRoot
$mod = Join-Path $root 'mod/AGOT_Alternate_World_Compatch'
$common = Join-Path $mod 'common/buildings'
$out = Join-Path $mod 'gfx/interface/icons/building_types'
$source = Join-Path $root 'catalogue/stage3/icon_sources'
$referenceHorse = Join-Path $source 'aawc_cavalry_courses_design_reference.png'
$W = 150; $H = 130

function C([int]$r,[int]$g,[int]$b,[int]$a=255) { [System.Drawing.Color]::FromArgb($a,$r,$g,$b) }
function Brush($c) { [System.Drawing.SolidBrush]::new($c) }
function Pen($c,[single]$w=1.6) { [System.Drawing.Pen]::new($c,$w) }
function Pt([int]$x,[int]$y) { [System.Drawing.Point]::new($x,$y) }
function Poly($g,$fill,$outline,[object[]]$points) {
    $p=[System.Drawing.Point[]]@($points)
    $b=Brush $fill; $g.FillPolygon($b,$p); $b.Dispose()
    if($outline){$q=Pen $outline; $g.DrawPolygon($q,$p); $q.Dispose()}
}
function Rect($g,$fill,$outline,[int]$x,[int]$y,[int]$w,[int]$h) {
    $b=Brush $fill; $g.FillRectangle($b,$x,$y,$w,$h); $b.Dispose()
    if($outline){$q=Pen $outline; $g.DrawRectangle($q,$x,$y,$w,$h); $q.Dispose()}
}
function Ellipse($g,$fill,$outline,[int]$x,[int]$y,[int]$w,[int]$h) {
    $b=Brush $fill; $g.FillEllipse($b,$x,$y,$w,$h); $b.Dispose()
    if($outline){$q=Pen $outline; $g.DrawEllipse($q,$x,$y,$w,$h); $q.Dispose()}
}
function Line($g,$color,[single]$width,[int]$x1,[int]$y1,[int]$x2,[int]$y2) {$p=Pen $color $width;$g.DrawLine($p,$x1,$y1,$x2,$y2);$p.Dispose()}
function Hash($id) {
    # A broad deterministic seed prevents different named chains from quietly
    # resolving to the same painted output when their family is shared.
    [Int64]$v = 17
    foreach($c in $id.ToCharArray()) { $v = ($v * 131 + [int][char]$c) % 2147483629 }
    return [int]$v
}
function Palette($id) {
    $n=Hash $id; $h=$n%5
    @(
      @{Wall=(C 164 128 84); Roof=(C 112 50 37); Trim=(C 221 176 94); Ground=(C 83 104 50)},
      @{Wall=(C 139 144 139); Roof=(C 80 73 68); Trim=(C 194 151 68); Ground=(C 71 98 62)},
      @{Wall=(C 181 145 103); Roof=(C 107 63 35); Trim=(C 200 188 144); Ground=(C 92 103 48)},
      @{Wall=(C 126 111 91); Roof=(C 78 46 38); Trim=(C 178 127 54); Ground=(C 67 92 57)},
      @{Wall=(C 153 120 91); Roof=(C 74 70 62); Trim=(C 185 164 109); Ground=(C 92 89 50)}
    )[$h]
}
function Ground($g,$p,[int]$seed) {
    Ellipse $g (C 35 45 31 90) $null 13 106 125 16
    for($i=0;$i -lt 10;$i++){ $x=15+(($seed*($i+3))%118); $y=113+(($seed+$i*7)%8); Line $g $p.Ground 1 $x $y ($x+3) ($y-5) }
}
function Banner($g,$x,$y,$color) { Line $g (C 67 42 27) 2 $x $y $x ($y+31); Poly $g $color (C 67 42 27) @((Pt ($x+1) ($y+2)),(Pt ($x+17) ($y+7)),(Pt ($x+1) ($y+15))) }
function Windows($g,$x,$y,$cols,$rows,$p) {for($r=0;$r -lt $rows;$r++){for($c=0;$c -lt $cols;$c++){Rect $g (C 46 48 43) $p.Trim ($x+$c*9) ($y+$r*10) 5 7}}}
function Building($g,$id,$p,$kind) {
    $seed=Hash $id; Ground $g $p $seed
    $x=32+($seed%11);$y=45+($seed%6);$w=72-($seed%12);$h=57
    if($kind -eq 'fort') {
      Rect $g $p.Wall (C 53 45 38) $x $y $w $h
      for($i=0;$i -lt 6;$i++){Rect $g $p.Wall (C 53 45 38) ($x+$i*11) ($y-7) 7 9}
      Rect $g (C 67 54 42) (C 53 45 38) ($x+24) ($y+25) 20 32; Ellipse $g (C 44 37 34) $null ($x+29) ($y+31) 10 17
      Windows $g ($x+8) ($y+15) 2 2 $p; Banner $g ($x+$w-7) ($y-15) (C 151 47 37)
    } elseif($kind -eq 'temple') {
      Poly $g $p.Roof (C 55 44 37) @((Pt ($x-7) ($y+18)),(Pt ($x+$w/2) ($y-15)),(Pt ($x+$w+7) ($y+18)))
      Rect $g $p.Wall (C 55 44 37) $x ($y+17) $w 43
      for($i=0;$i -lt 4;$i++){Rect $g $p.Trim (C 55 44 37) ($x+7+$i*14) ($y+22) 7 31}
      Rect $g (C 65 49 41) (C 55 44 37) ($x+$w/2-7) ($y+38) 14 22
      Line $g $p.Trim 2 ($x+$w/2) ($y-22) ($x+$w/2) ($y-7); Line $g $p.Trim 2 ($x+$w/2-5) ($y-15) ($x+$w/2+5) ($y-15)
    } elseif($kind -eq 'hall' -or $kind -eq 'academy') {
      Rect $g $p.Wall (C 60 45 35) $x $y $w $h
      Poly $g $p.Roof (C 60 45 35) @((Pt ($x-7) ($y)),(Pt ($x+$w/2) ($y-24)),(Pt ($x+$w+7) ($y)))
      Rect $g (C 71 48 34) (C 54 39 31) ($x+$w/2-10) ($y+31) 20 26; Windows $g ($x+7) ($y+17) 2 2 $p
      if($kind -eq 'academy'){Line $g $p.Trim 2 ($x+8) ($y+42) ($x+$w-8) ($y+42); Banner $g ($x+$w-5) ($y-17) (C 51 93 130)}
    } elseif($kind -eq 'workshop') {
      Rect $g $p.Wall (C 59 43 31) $x ($y+15) $w 42
      Poly $g $p.Roof (C 60 45 35) @((Pt ($x-6) ($y+16)),(Pt ($x+$w/2) ($y-10)),(Pt ($x+$w+7) ($y+16)))
      Rect $g (C 91 75 61) (C 52 45 37) ($x+$w-18) ($y-12) 11 28
      Ellipse $g (C 44 42 38) $p.Trim ($x+11) ($y+39) 18 18; Line $g $p.Trim 2 ($x+20) ($y+48) ($x+20) ($y+39);Line $g $p.Trim 2 ($x+12) ($y+47) ($x+28) ($y+47)
    } elseif($kind -eq 'market') {
      Rect $g $p.Wall (C 56 44 35) $x ($y+26) $w 31
      for($i=0;$i -lt 4;$i++){Rect $g $(if($i%2){(C 198 168 92)}else{(C 155 61 45)}) (C 57 40 31) ($x+$i*[int]($w/4)) ($y+12) ([int]($w/4)+1) 17}
      Poly $g $p.Roof (C 57 40 31) @((Pt ($x-4) ($y+12)),(Pt ($x+$w/2) ($y-2)),(Pt ($x+$w+4) ($y+12)))
      for($i=0;$i -lt 3;$i++){Ellipse $g (C 172 117 48) (C 69 46 26) ($x+8+$i*17) ($y+53) 13 9}
    } else {
      Rect $g $p.Wall (C 58 45 35) $x $y $w $h
      Poly $g $p.Roof (C 58 45 35) @((Pt ($x-7) ($y)),(Pt ($x+$w/2) ($y-20)),(Pt ($x+$w+7) ($y)))
      Rect $g (C 64 48 38) (C 51 40 34) ($x+$w/2-8) ($y+33) 16 24; Windows $g ($x+7) ($y+17) 2 2 $p
    }
    for($i=0;$i -lt 4;$i++){Line $g (C 242 218 158 95) 1 ($x+4) ($y+4+$i*11) ($x+$w-4) ($y+3+$i*11)}
}
function Field($g,$id,$p,$rice=$false) {
    Ground $g $p (Hash $id); $soil=(C 122 80 39); Poly $g $soil (C 70 48 28) @((Pt 15 105),(Pt 135 105),(Pt 121 121),(Pt 27 121))
    for($i=0;$i -lt 6;$i++){Line $g (C 216 180 73) 2 (25+$i*18) 107 (18+$i*19) 120; if($rice){Line $g (C 84 147 148) 3 (28+$i*18) 109 (21+$i*19) 119}}
    for($i=0;$i -lt 12;$i++){ $x=25+($i*19)%103;$y=93+($i%3)*5; Line $g (C 87 132 53) 2 $x ($y+10) ($x+2) $y }
    Building $g $id $p 'house'
}
function Mine($g,$id,$p,$metal) {
    Ground $g $p (Hash $id); Poly $g (C 90 83 71) (C 47 43 39) @((Pt 14 111),(Pt 32 42),(Pt 71 24),(Pt 132 110))
    Poly $g (C 39 37 35) (C 30 29 27) @((Pt 50 109),(Pt 72 55),(Pt 96 109))
    Line $g (C 128 94 53) 4 45 57 101 57; Line $g (C 128 94 53) 4 54 56 54 108;Line $g (C 128 94 53) 4 93 56 93 108
    Ellipse $g $metal (C 56 52 46) 108 89 18 14; Ellipse $g $metal (C 56 52 46) 23 88 16 13
    Line $g (C 188 153 85) 3 110 36 89 82; Line $g (C 89 59 35) 3 101 42 118 30
}
function Water($g,$id,$p,$ship=$false) {
    Ground $g $p (Hash $id); for($i=0;$i -lt 5;$i++){Line $g (C 55 139 166) 3 (17+$i*22) (108-$i%2*3) (42+$i*22) (108-$i%2*3)}
    if($ship){Poly $g (C 102 57 35) (C 55 39 30) @((Pt 29 93),(Pt 120 93),(Pt 103 110),(Pt 45 110));Line $g (C 75 47 31) 3 76 92 76 34;Poly $g (C 232 218 174) (C 72 54 37) @((Pt 79 39),(Pt 113 77),(Pt 79 77));Banner $g 76 32 (C 149 44 39)}
    else {Building $g $id $p 'market'; Line $g (C 106 72 40) 4 29 95 118 95; for($i=0;$i-lt 5;$i++){Line $g (C 106 72 40) 3 (32+$i*20) 92 (32+$i*20) 113}}
}
function Animal($g,$id,$p,$species) {
    Ground $g $p (Hash $id);$dark=(C 65 44 30);$fur=if($species -eq 'elephant'){C 115 122 122}elseif($species -eq 'camel'){C 186 138 75}else{C 151 91 48}
    if($species -eq 'horse'){
      Ellipse $g $fur $dark 29 59 72 35;Ellipse $g $fur $dark 84 35 24 35;Poly $g $fur $dark @((Pt 91 39),(Pt 95 22),(Pt 100 40));Poly $g $fur $dark @((Pt 103 40),(Pt 111 26),(Pt 109 47));Ellipse $g $fur $dark 101 55 21 16
      foreach($x in 40,57,82,94){Line $g $dark 5 $x 88 ($x-3) 113};Line $g (C 207 174 89) 2 84 48 117 59;Line $g (C 207 174 89) 2 95 68 78 86
    } elseif($species -eq 'camel') {
      Ellipse $g $fur $dark 29 64 70 27;Ellipse $g $fur $dark 80 41 18 39;Ellipse $g $fur $dark 93 39 19 15;Poly $g $fur $dark @((Pt 45 65),(Pt 55 42),(Pt 66 64),(Pt 72 43),(Pt 84 65));foreach($x in 40,58,80,92){Line $g $dark 4 $x 87 ($x-2) 113}
    } else {
      Ellipse $g $fur $dark 26 57 77 38;Ellipse $g $fur $dark 88 44 27 29;Ellipse $g $fur $dark 104 50 24 20;Ellipse $g $fur $dark 93 30 20 24;foreach($x in 39,61,83,98){Line $g $dark 6 $x 91 ($x-2) 114};Line $g $dark 4 121 62 119 89;Poly $g (C 235 224 190) $dark @((Pt 110 45),(Pt 124 39),(Pt 114 52))
    }
}
function TrainingHorse($g) {
    # The mounted-training source is an art-directed transparent illustration,
    # retained at high resolution as a reference and composited unchanged apart
    # from native-frame scaling.  It avoids the old ambiguous animal primitive.
    if(Test-Path -LiteralPath $referenceHorse){$b=[System.Drawing.Bitmap]::new($referenceHorse);try{$g.DrawImage($b,[System.Drawing.Rectangle]::new(1,0,148,129))}finally{$b.Dispose()};return}
    Animal $g 'aawc_cavalry_courses' (Palette 'aawc_cavalry_courses') 'horse'
}
function Blocker($g,$id,$p) {
    $kind=$id -replace '^aawc_blocker_','' -replace '_[ab]$',''; Ground $g $p (Hash $id)
    switch -Regex ($kind) {
      'blight' {Field $g $id $p $false; for($i=0;$i-lt 8;$i++){Ellipse $g (C 89 58 40) (C 48 38 32) (25+$i*11) (70+($i%3)*9) 11 8}}
      'waters|rivers|coasts|deepwater' {Water $g $id $p $false; for($i=0;$i-lt 4;$i++){Line $g (C 215 225 226) 2 (20+$i*29) (80+($i%2)*7) (46+$i*28) (75+($i%2)*7)}}
      'caves|collapsed|crags|stone_fire' {Mine $g $id $p (C 195 77 37); if($kind -match 'fire'){for($i=0;$i-lt 3;$i++){Poly $g (C 227 93 30) (C 102 42 23) @((Pt (46+$i*21) 102),(Pt (53+$i*21) 67),(Pt (62+$i*21) 102))}}}
      'dense_growth|mires|venom|vermin|predators' {for($i=0;$i-lt 7;$i++){Ellipse $g (C 57 104 52) (C 32 66 36) (20+$i*15) (46+($i%2)*13) 29 46};if($kind -match 'predator'){Animal $g $id $p 'horse'}}
      'haunting|tombs' {Building $g $id $p 'temple';Ellipse $g (C 155 184 190) (C 55 80 91) 97 37 20 24}
      'elementals|sorcery' {Ellipse $g (C 110 74 157) (C 55 38 80) 42 32 65 67;for($i=0;$i-lt 5;$i++){Line $g (C 215 166 82) 2 75 65 (35+$i*19) (31+($i%2)*58)}}
      'warfields|constructs' {Building $g $id $p 'fort';Line $g (C 168 49 38) 3 26 109 122 35}
      default {Building $g $id $p 'fort'}
    }
}
function DrawIcon($g,$id) {
    $p=Palette $id; $g.Clear([System.Drawing.Color]::Transparent)
    if($id -match '^aawc_blocker_'){Blocker $g $id $p;return}
    switch -Regex ($id) {
      'cavalry_courses' {TrainingHorse $g; return}
      'camel_farms' {Animal $g $id $p 'camel';return}
      'elephant_pens' {Animal $g $id $p 'elephant';return}
      'horse_pastures|stables' {Animal $g $id $p 'horse';return}
      'fields|farms|estates|pastures|grazing|orchards|plantation|vineyard|gardens|granaries' {Field $g $id $p ($id -match 'paddy');return}
      'mines|quarries|peat|ironwood|amber|saltworks' {Mine $g $id $p $(if($id -match 'gold'){C 224 177 53}elseif($id -match 'silver'){C 188 204 210}else{C 136 101 58});return}
      'fisheries|docks|harbor|tradeport|shipwrights|kora_kora|lighthouse|murex' {Water $g $id $p ($id -match 'harbor|tradeport|shipwrights|kora');return}
      'walls|fort|ramparts|palisades|outposts|march|moat|siege|watchtowers|military_camps|war_camps|barracks|regimental|mustering|archery|jousting|warrior|armory' {Building $g $id $p 'fort';return}
      'temple|shrine|vihara|godswood|sacred|burial|charnel|tower_of_silence|oath_' {Building $g $id $p 'temple';return}
      'bureau|court|college|academy|schools|scholars|scriptorium|guilds|examination|assessor|theatre|palace|public_squares|tenements|tribe|longhouses|cottages|hospital|hospices|infirmaries' {Building $g $id $p 'academy';return}
      'markets|caravan|guild|trade|brewer|smith|blacksmith|leather|workshops|kiln|furnace|magazine|watermills|windmills|waterworks|qanats|sewers|baths' {Building $g $id $p 'workshop';return}
      'pirate' {Water $g $id $p $true;return}
      default {Building $g $id $p 'house'}
    }
}
function Header([int]$width,[int]$height) {
    $h=New-Object byte[] 128;[Text.Encoding]::ASCII.GetBytes('DDS ').CopyTo($h,0)
    function U($offset,[uint32]$value){[BitConverter]::GetBytes($value).CopyTo($h,$offset)}
    U 4 124;U 8 0x100F;U 12 $height;U 16 $width;U 20 ($width*4);U 76 32;U 80 0x41;U 88 32;U 92 0x00ff0000;U 96 0x0000ff00;U 100 0x000000ff;U 104 ([uint32]::Parse('FF000000',[Globalization.NumberStyles]::HexNumber));U 108 0x1000;return $h
}
function WriteDds($bitmap,$path) {
    $r=[System.Drawing.Rectangle]::new(0,0,$W,$H);$d=$bitmap.LockBits($r,[System.Drawing.Imaging.ImageLockMode]::ReadOnly,[System.Drawing.Imaging.PixelFormat]::Format32bppArgb)
    try{$raw=New-Object byte[] ($W*$H*4);for($y=0;$y-lt $H;$y++){[Runtime.InteropServices.Marshal]::Copy([IntPtr]($d.Scan0.ToInt64()+$y*$d.Stride),$raw,$y*$W*4,$W*4)};$all=Header $W $H;$all+=$raw;[IO.File]::WriteAllBytes($path,$all)}finally{$bitmap.UnlockBits($d)}
}
function TestDds($path) {
    if(-not(Test-Path -LiteralPath $path)){return $false};$b=[IO.File]::ReadAllBytes($path)
    if($b.Length -ne (128+$W*$H*4) -or [Text.Encoding]::ASCII.GetString($b,0,4) -ne 'DDS '){return $false}
    if([BitConverter]::ToUInt32($b,12) -ne $H -or [BitConverter]::ToUInt32($b,16) -ne $W -or [BitConverter]::ToUInt32($b,80) -ne 0x41){return $false}
    $opaque = 0
    for($offset=131;$offset -lt $b.Length;$offset+=4){if($b[$offset] -ne 0){$opaque++;if($opaque -gt 20){return $true}}}
    return $false
}

$ids = Get-ChildItem -LiteralPath $common -Filter '*.txt' -Recurse | ForEach-Object {[regex]::Matches((Get-Content -Raw $_.FullName),'(?m)type_icon\s*=\s*"(aawc_[a-z0-9_]+\.dds)"') | ForEach-Object {$_.Groups[1].Value}} | Sort-Object -Unique
if($ids.Count -ne 171){throw "Expected 171 active building icons, found $($ids.Count)"}
if($Check){$bad=@($ids|Where-Object{-not(TestDds (Join-Path $out $_))});if($bad.Count){throw "Invalid native DDS icon(s): $($bad -join ', ')"};Write-Output "PASS: 171 active AAWC icons are 150x130 uncompressed BGRA DDS with alpha";exit 0}

# Shipping art must always come from the reviewed painted source manifest.
# Keeping the former shape renderer as a callable fallback would let an
# incidental rebuild silently restore the rejected abstract icon set.
if(-not $AiSourceDir){ throw 'A reviewed painted source directory is required; use generate_aawc_stage3_icons.ps1.' }

New-Item -ItemType Directory -Path $out,$source -Force | Out-Null
$renders=@{}
if($AiSourceDir){
    if(-not (Test-Path -LiteralPath $AiSourceDir)){throw "AI source directory does not exist: $AiSourceDir"}
    $missing=@($ids | Where-Object{-not(Test-Path -LiteralPath (Join-Path $AiSourceDir ($_.Replace('.dds','.png'))))})
    if($missing.Count){throw "AI source directory is incomplete ($($missing.Count) missing): $($missing -join ', ')"}
}
foreach($id in $ids){$b=[System.Drawing.Bitmap]::new($W,$H,[System.Drawing.Imaging.PixelFormat]::Format32bppArgb);$g=[System.Drawing.Graphics]::FromImage($b);try{$g.SmoothingMode=[System.Drawing.Drawing2D.SmoothingMode]::AntiAlias;$g.InterpolationMode=[System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic;$g.PixelOffsetMode=[System.Drawing.Drawing2D.PixelOffsetMode]::HighQuality;if($AiSourceDir){$src=[System.Drawing.Bitmap]::new((Join-Path $AiSourceDir ($id.Replace('.dds','.png'))));try{$g.DrawImage($src,[System.Drawing.Rectangle]::new(1,1,148,128))}finally{$src.Dispose()}}else{DrawIcon $g ([IO.Path]::GetFileNameWithoutExtension($id))};WriteDds $b (Join-Path $out $id);$renders[$id]=$b.Clone()}finally{$g.Dispose();$b.Dispose()}}
# Reviewable transparent source atlases use the same native cells (4x4 at 600x520).
for($page=0;$page -lt [Math]::Ceiling($ids.Count/16);$page++){$sheet=[System.Drawing.Bitmap]::new(600,520,[System.Drawing.Imaging.PixelFormat]::Format32bppArgb);$g=[System.Drawing.Graphics]::FromImage($sheet);try{$g.Clear([System.Drawing.Color]::Transparent);for($cell=0;$cell-lt 16;$cell++){$i=$page*16+$cell;if($i-ge $ids.Count){break};$g.DrawImageUnscaled($renders[$ids[$i]],($cell%4)*150,[Math]::Floor($cell/4)*130)};$sheet.Save((Join-Path $source ('aawc_native_icons_{0:D2}.png' -f ($page+1))),[System.Drawing.Imaging.ImageFormat]::Png)}finally{$g.Dispose();$sheet.Dispose()}}
$renders.Values|ForEach-Object{$_.Dispose()}
& $PSCommandPath -Check
