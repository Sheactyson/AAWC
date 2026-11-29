[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [ValidateNotNullOrEmpty()]
    [string]$Key,

    [ValidateRange(1, 100)]
    [int]$Repeat = 1,

    [ValidateRange(1, 5000)]
    [int]$KeyHoldMilliseconds = 80,

    [string]$ProcessName = 'ck3',

    [switch]$DryRun
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

if (-not ('Aawc.Ck3WindowInput' -as [type])) {
    Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;

namespace Aawc {
    public static class Ck3WindowInput {
        [DllImport("user32.dll", SetLastError = true)]
        public static extern bool PostMessage(
            IntPtr hWnd,
            uint message,
            IntPtr wParam,
            IntPtr lParam
        );

        [DllImport("user32.dll")]
        public static extern uint MapVirtualKey(uint code, uint mapType);
    }
}
'@
}

$namedVirtualKeys = @{
    BACKSPACE = 0x08
    TAB       = 0x09
    ENTER     = 0x0D
    ESCAPE    = 0x1B
    SPACE     = 0x20
    LEFT      = 0x25
    UP        = 0x26
    RIGHT     = 0x27
    DOWN      = 0x28
    DELETE    = 0x2E
    F1        = 0x70
    F2        = 0x71
    F3        = 0x72
    F4        = 0x73
    F5        = 0x74
    F6        = 0x75
    F7        = 0x76
    F8        = 0x77
    F9        = 0x78
    F10       = 0x79
    F11       = 0x7A
    F12       = 0x7B
}

$normalizedKey = $Key.Trim().ToUpperInvariant()
if ($namedVirtualKeys.ContainsKey($normalizedKey)) {
    $virtualKey = [uint32]$namedVirtualKeys[$normalizedKey]
}
elseif ($normalizedKey -match '^[A-Z0-9]$') {
    $virtualKey = [uint32][char]$normalizedKey
}
else {
    throw "Unsupported key '$Key'. Use A-Z, 0-9, or one of: $($namedVirtualKeys.Keys -join ', ')."
}

$scanCode = [uint32][Aawc.Ck3WindowInput]::MapVirtualKey($virtualKey, 0)
if ($scanCode -eq 0) {
    throw "Windows did not provide a scan code for '$Key' (virtual key $virtualKey)."
}

$extendedKeys = @('LEFT', 'UP', 'RIGHT', 'DOWN', 'DELETE')
$downBits = [uint32](1 -bor ($scanCode -shl 16))
if ($extendedKeys -contains $normalizedKey) {
    $downBits = [uint32]($downBits -bor [uint32]16777216)
}
$upBits = [uint32]($downBits -bor [uint32]3221225472)

$target = $null
if (-not $DryRun) {
    $target = Get-Process -Name $ProcessName -ErrorAction Stop |
        Where-Object { $_.MainWindowHandle -ne 0 } |
        Select-Object -First 1

    if ($null -eq $target) {
        throw "No visible '$ProcessName' process was found."
    }
}

$postedDown = 0
$postedUp = 0
if (-not $DryRun) {
    for ($index = 0; $index -lt $Repeat; $index++) {
        $downOk = [Aawc.Ck3WindowInput]::PostMessage(
            $target.MainWindowHandle,
            0x0100,
            [IntPtr][long]$virtualKey,
            [IntPtr][long]$downBits
        )
        if (-not $downOk) {
            $errorCode = [Runtime.InteropServices.Marshal]::GetLastWin32Error()
            throw "WM_KEYDOWN for '$Key' failed with Win32 error $errorCode."
        }
        $postedDown++

        Start-Sleep -Milliseconds $KeyHoldMilliseconds

        $upOk = [Aawc.Ck3WindowInput]::PostMessage(
            $target.MainWindowHandle,
            0x0101,
            [IntPtr][long]$virtualKey,
            [IntPtr][long]$upBits
        )
        if (-not $upOk) {
            $errorCode = [Runtime.InteropServices.Marshal]::GetLastWin32Error()
            throw "WM_KEYUP for '$Key' failed with Win32 error $errorCode."
        }
        $postedUp++
    }
}

[ordered]@{
    process_name = $ProcessName
    process_id = if ($null -ne $target) { $target.Id } else { $null }
    window_handle = if ($null -ne $target) { $target.MainWindowHandle } else { $null }
    key = $normalizedKey
    virtual_key = $virtualKey
    scan_code = $scanCode
    down_lparam = $downBits
    up_lparam = $upBits
    repeat = $Repeat
    posted_down = $postedDown
    posted_up = $postedUp
    dry_run = [bool]$DryRun
    recorded_at = (Get-Date).ToString('o')
} | ConvertTo-Json -Compress
