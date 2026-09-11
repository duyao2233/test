<#
.SYNOPSIS
  Apply functional binary patches only (好医师 6.5.8.46401). Never patch title strings.
#>
[CmdletBinding()]
param(
  [string]$ExePath = 'C:\HaoYiShi\HysClient.exe',
  [switch]$WhatIf
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

if (-not (Test-Path -LiteralPath $ExePath)) {
  throw "Exe not found: $ExePath"
}

$patches = @(
  @{ Offset = 0x62690B; From = [byte[]](0x75, 0x61); To = [byte[]](0x90, 0x90); Name = 'repeatlogin' },
  @{ Offset = 0x2D5CB2; From = [byte[]](0xBA, 0x03); To = [byte[]](0xBA, 0x64); Name = 'limit-2D5CB2' },
  @{ Offset = 0x1A30B7; From = [byte[]](0xBA, 0x03); To = [byte[]](0xBA, 0x64); Name = 'limit-1A30B7' }
)

# MaxClient: C7 45 EC 01 → C7 45 EC 64 at 0x13605 (verify first 3 bytes)
$maxOffset = 0x13605

$bytes = [System.IO.File]::ReadAllBytes($ExePath)
$bak = "$ExePath.bak-$(Get-Date -Format 'yyyyMMdd-HHmmss')"
if (-not $WhatIf) {
  Copy-Item -LiteralPath $ExePath -Destination $bak -Force
  Write-Host "Backup $bak"
}

function Apply-At([int]$offset, [byte[]]$from, [byte[]]$to, [string]$name) {
  $ok = $true
  for ($i = 0; $i -lt $from.Length; $i++) {
    if ($bytes[$offset + $i] -ne $from[$i] -and $bytes[$offset + $i] -ne $to[$i]) {
      $ok = $false
    }
  }
  $already = $true
  for ($i = 0; $i -lt $to.Length; $i++) {
    if ($bytes[$offset + $i] -ne $to[$i]) { $already = $false }
  }
  if ($already) {
    Write-Host "OK already: $name @ 0x$($offset.ToString('X'))"
    return
  }
  $matchFrom = $true
  for ($i = 0; $i -lt $from.Length; $i++) {
    if ($bytes[$offset + $i] -ne $from[$i]) { $matchFrom = $false }
  }
  if (-not $matchFrom) {
    $got = ($bytes[$offset..($offset + $from.Length - 1)] | ForEach-Object { $_.ToString('X2') }) -join ' '
    throw "Unexpected bytes for $name @ 0x$($offset.ToString('X')): $got"
  }
  Write-Host "PATCH $name @ 0x$($offset.ToString('X'))"
  if (-not $WhatIf) {
    for ($i = 0; $i -lt $to.Length; $i++) { $bytes[$offset + $i] = $to[$i] }
  }
}

foreach ($p in $patches) {
  Apply-At $p.Offset $p.From $p.To $p.Name
}

# MaxClient last imm byte 01 -> 64 if pattern C7 45 EC ??
if ($bytes[$maxOffset] -eq 0xC7 -and $bytes[$maxOffset + 1] -eq 0x45 -and $bytes[$maxOffset + 2] -eq 0xEC) {
  $cur = $bytes[$maxOffset + 3]
  if ($cur -eq 0x64) {
    Write-Host 'OK already: MaxClient'
  } elseif ($cur -eq 0x01) {
    Write-Host 'PATCH MaxClient @ 0x13605'
    if (-not $WhatIf) { $bytes[$maxOffset + 3] = 0x64 }
  } else {
    Write-Warning ("MaxClient imm=0x{0:X2} — skipped" -f $cur)
  }
} else {
  Write-Warning 'MaxClient pattern not found — skipped'
}

if (-not $WhatIf) {
  # Stop process holding the file if needed
  Get-Process -ErrorAction SilentlyContinue | Where-Object {
    try { $_.Path -eq $ExePath } catch { $false }
  } | Stop-Process -Force -ErrorAction SilentlyContinue
  Start-Sleep -Milliseconds 500
  [System.IO.File]::WriteAllBytes($ExePath, $bytes)
  Write-Host "Wrote $ExePath"
}

# Ensure libmysql.dll beside exe
$dllSrc = Join-Path (Split-Path $ExePath) 'ZonnyMySQL\lib\libmysql.dll'
$dllDst = Join-Path (Split-Path $ExePath) 'libmysql.dll'
if ((Test-Path $dllSrc) -and -not (Test-Path $dllDst)) {
  Copy-Item $dllSrc $dllDst -Force
  Write-Host "Copied libmysql.dll -> $dllDst"
}

Write-Host 'apply-patches done (title string NOT patched).'
