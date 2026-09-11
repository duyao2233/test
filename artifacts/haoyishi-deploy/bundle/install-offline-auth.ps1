<#
.SYNOPSIS
  Install offline-auth bundle to guest C:\HaoYiShi\offline-auth and optional scheduled tasks.
#>
[CmdletBinding()]
param(
  [string]$InstallRoot = 'C:\HaoYiShi',
  [string]$SourceDir = ''
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

if ([string]::IsNullOrWhiteSpace($SourceDir)) {
  $SourceDir = $PSScriptRoot
}

$dest = Join-Path $InstallRoot 'offline-auth'
New-Item -ItemType Directory -Path $dest -Force | Out-Null

$files = @(
  'title-fix.ps1',
  'limit-keeper.ps1',
  'cb.ps1',
  'dump2.ps1',
  'ensure-org.ps1',
  'apply-patches.ps1',
  'restore-002-password.ps1',
  'selftest-dual.ps1',
  'hunt-128.ps1',
  'capture-password-ciphers.ps1',
  'fix-doctor-triggers.sql',
  'start-keepers.cmd'
)

foreach ($f in $files) {
  $src = Join-Path $SourceDir $f
  if (Test-Path -LiteralPath $src) {
    Copy-Item -LiteralPath $src -Destination (Join-Path $dest $f) -Force
    Write-Host "Installed $f"
  } else {
    Write-Warning "Missing $f in $SourceDir"
  }
}

# Optional stubs placeholder (license online bypass helpers — site-specific)
$stubDir = Join-Path $dest 'stubs'
New-Item -ItemType Directory -Path $stubDir -Force | Out-Null

Write-Host "Bundle at $dest"
Write-Host 'Start keepers: start-keepers.cmd (or schtasks). Login UI: PsExec -i 1 powershell -File cb.ps1'
