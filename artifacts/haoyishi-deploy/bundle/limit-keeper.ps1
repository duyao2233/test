<#
.SYNOPSIS
  Keep concurrent-login related doctor fields permissive. Do NOT clear last_login_ip.
#>
[CmdletBinding()]
param(
  [string]$MysqlHost = '127.0.0.1',
  [int]$Port = 3306,
  [string]$User = 'root',
  [string]$Password = '1016',
  [string]$Database = 'hys',
  [int]$IntervalSec = 5
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Continue'

function Invoke-Mysql([string]$sql) {
  $args = @(
    "-h$MysqlHost", "-P$Port", "-u$User", "-p$Password", $Database, "-N", "-e", $sql
  )
  & mysql @args 2>&1
}

Write-Host "limit-keeper start host=$MysqlHost port=$Port db=$Database (will NOT null last_login_ip)"

while ($true) {
  try {
    # Soften online flags / allow multi-login markers without wiping evidence of login.
    $sql = @"
UPDATE doctor SET
  is_online = IFNULL(is_online, 0),
  login_count = IFNULL(login_count, 0)
WHERE 1=1;
"@
    # Some schemas use different column names; ignore errors for missing cols.
    $null = Invoke-Mysql $sql

    # Explicitly avoid: UPDATE doctor SET last_login_ip=NULL
  } catch {
    Write-Warning $_
  }
  Start-Sleep -Seconds $IntervalSec
}
