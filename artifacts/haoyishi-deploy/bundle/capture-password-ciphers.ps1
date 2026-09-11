<#
.SYNOPSIS
  Capture doctor.d_password before/after a manual UI password change.
  Use to obtain per-docid ciphertext for 001/003 after setting plaintext 123456 in the app.
#>
[CmdletBinding()]
param(
  [string]$MysqlHost = '127.0.0.1',
  [int]$Port = 3306,
  [string]$User = 'root',
  [string]$Password = '1016',
  [string]$Database = 'hys',
  [string]$OutDir = 'C:\HaoYiShi\offline-auth\cipher-capture'
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

New-Item -ItemType Directory -Path $OutDir -Force | Out-Null
$stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
$before = Join-Path $OutDir "before-$stamp.csv"
$after  = Join-Path $OutDir "after-$stamp.csv"

$sql = "SELECT docid, usr_id, d_password, last_login_time, last_login_ip FROM doctor ORDER BY docid;"
& mysql "-h$MysqlHost" "-P$Port" "-u$User" "-p$Password" $Database -N -B -e $sql |
  ForEach-Object { $_ -replace "`t", ',' } | Set-Content -Path $before -Encoding UTF8
Write-Host "Wrote $before"
Write-Host @"

Next:
1) Login as a known user (002/123456).
2) In the app, set password of 001 and 003 to 123456.
3) Re-run:  .\capture-password-ciphers.ps1 -OutDir $OutDir
4) Diff the newest before/after CSVs; store each docid's new d_password in PITFALLS.md.
5) Test: cb.ps1 -UserName 001 -Password 123456

Do NOT copy 002's ciphertext onto other docids.
"@

# Also write a second snapshot path hint
Write-Host "(Optional immediate second snapshot path will be after-$stamp.csv on next run)"
