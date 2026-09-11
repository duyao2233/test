<#
.SYNOPSIS
  Configure 好医师 role: master or client (multi-machine offline).

.PARAMETER Role
  master | client

.PARAMETER MasterIp
  Required for client. Master MySQL host (e.g. 192.168.198.131).

.PARAMETER InstallRoot
  Default C:\HaoYiShi

.PARAMETER EncryptedLocalhost
  Default encrypted 127.0.0.1 Server value (do not regenerate via EncryCaller).
#>
[CmdletBinding()]
param(
  [Parameter(Mandatory = $true)]
  [ValidateSet('master', 'client')]
  [string]$Role,

  [string]$MasterIp = '',

  [string]$InstallRoot = 'C:\HaoYiShi',

  [string]$EncryptedLocalhost = '8330987BA25BBC698330927BA25FBC',

  [int]$MasterMysqlPort = 3306,

  [switch]$SkipPortProxy,
  [switch]$SkipAlias128
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

if ($Role -eq 'client' -and [string]::IsNullOrWhiteSpace($MasterIp)) {
  throw 'Client role requires -MasterIp <master-lan-ip>'
}

$configPath = Join-Path $InstallRoot 'HysClient.ini'
if (-not (Test-Path -LiteralPath $configPath)) {
  # Some installs use alternate names; try common variants.
  $alts = @(
    (Join-Path $InstallRoot 'hysclient.ini'),
    (Join-Path $InstallRoot 'Config.ini'),
    (Join-Path $InstallRoot 'HYS.ini')
  )
  foreach ($a in $alts) {
    if (Test-Path -LiteralPath $a) { $configPath = $a; break }
  }
}
if (-not (Test-Path -LiteralPath $configPath)) {
  Write-Warning "Config not found under $InstallRoot — writing new HysClient.ini"
  $configPath = Join-Path $InstallRoot 'HysClient.ini'
}

function Get-IniText([string]$path) {
  if (Test-Path -LiteralPath $path) {
    return [System.IO.File]::ReadAllText($path, [System.Text.Encoding]::Default)
  }
  return ''
}

function Set-IniKey([string]$text, [string]$section, [string]$key, [string]$value) {
  $secPattern = "(?ms)^(\[$([regex]::Escape($section))\])(.*?)(?=^\[|\z)"
  if ($text -notmatch $secPattern) {
    if ($text.Length -gt 0 -and -not $text.EndsWith("`r`n") -and -not $text.EndsWith("`n")) {
      $text += "`r`n"
    }
    $text += "[$section]`r`n$key=$value`r`n"
    return $text
  }
  $sec = [regex]::Match($text, $secPattern)
  $body = $sec.Groups[2].Value
  $keyPattern = "(?m)^$([regex]::Escape($key))=.*$"
  if ($body -match $keyPattern) {
    $newBody = [regex]::Replace($body, $keyPattern, "$key=$value")
  } else {
    $newBody = $body.TrimEnd() + "`r`n$key=$value`r`n"
  }
  return $text.Substring(0, $sec.Index) + "[$section]" + $newBody + $text.Substring($sec.Index + $sec.Length)
}

function Remove-IniKey([string]$text, [string]$section, [string]$key) {
  $secPattern = "(?ms)^(\[$([regex]::Escape($section))\])(.*?)(?=^\[|\z)"
  if ($text -notmatch $secPattern) { return $text }
  $sec = [regex]::Match($text, $secPattern)
  $body = $sec.Groups[2].Value
  $keyPattern = "(?m)^$([regex]::Escape($key))=.*(\r?\n)?"
  $newBody = [regex]::Replace($body, $keyPattern, '')
  return $text.Substring(0, $sec.Index) + "[$section]" + $newBody + $text.Substring($sec.Index + $sec.Length)
}

$text = Get-IniText $configPath

# HARD RULE: IsModify must stay 0. IsModify=1 rewrites Server to .255 and breaks login.
$text = Set-IniKey $text 'System' 'IsModify' '0'
$text = Set-IniKey $text 'Database' 'IsModify' '0'

# Prefer encrypted localhost; never leave plaintext LAN IP in Server=
$text = Set-IniKey $text 'Server' 'Server' $EncryptedLocalhost
$text = Set-IniKey $text 'Database' 'Server' $EncryptedLocalhost

if ($Role -eq 'master') {
  $text = Set-IniKey $text 'System' 'HysClientMode' '0'
  $text = Set-IniKey $text 'HYS' 'HysClientMode' '0'
} else {
  $text = Set-IniKey $text 'System' 'HysClientMode' '1'
  $text = Set-IniKey $text 'HYS' 'HysClientMode' '1'
  $text = Set-IniKey $text 'System' 'MasterIp' $MasterIp
  $text = Set-IniKey $text 'HYS' 'MasterIp' $MasterIp
}

# Strip known poison values
if ($text -match '192\.168\.198\.255') {
  Write-Warning 'Stripping 192.168.198.255 from config'
  $text = $text -replace '192\.168\.198\.255', '127.0.0.1'
}

$dir = Split-Path -Parent $configPath
if (-not (Test-Path -LiteralPath $dir)) {
  New-Item -ItemType Directory -Path $dir -Force | Out-Null
}
[System.IO.File]::WriteAllText($configPath, $text, [System.Text.Encoding]::Default)
Write-Host "Wrote $configPath (Role=$Role, IsModify=0, Server=encrypted-localhost)"

# Client: portproxy 127.0.0.1:3306 -> MasterIp:3306
if ($Role -eq 'client' -and -not $SkipPortProxy) {
  $existing = netsh interface portproxy show v4tov4 2>$null
  Write-Host "Current portproxy:`n$existing"
  netsh interface portproxy delete v4tov4 listenaddress=127.0.0.1 listenport=3306 2>$null | Out-Null
  netsh interface portproxy add v4tov4 listenaddress=127.0.0.1 listenport=3306 `
    connectaddress=$MasterIp connectport=$MasterMysqlPort
  if ($LASTEXITCODE -ne 0) {
    throw "portproxy add failed (need admin). MasterIp=$MasterIp"
  }
  Write-Host "portproxy: 127.0.0.1:3306 -> ${MasterIp}:${MasterMysqlPort}"
}

# Master: optional secondary IP .128 workaround for hardcoded SynSent target
if ($Role -eq 'master' -and -not $SkipAlias128) {
  try {
    $nic = Get-NetAdapter | Where-Object { $_.Status -eq 'Up' -and $_.Name -like 'Ethernet*' } | Select-Object -First 1
    if ($nic) {
      $has = Get-NetIPAddress -InterfaceIndex $nic.ifIndex -AddressFamily IPv4 -ErrorAction SilentlyContinue |
        Where-Object { $_.IPAddress -eq '192.168.198.128' }
      if (-not $has) {
        New-NetIPAddress -InterfaceIndex $nic.ifIndex -IPAddress 192.168.198.128 -PrefixLength 24 -ErrorAction Stop | Out-Null
        Write-Host 'Added secondary IP 192.168.198.128 (workaround for hardcoded DB target)'
      } else {
        Write-Host 'Secondary IP 192.168.198.128 already present'
      }
    }
  } catch {
    Write-Warning "Could not add .128 alias: $_"
  }
}

# Sanity: never leave IsModify=1
$check = Get-IniText $configPath
if ($check -match '(?m)^IsModify\s*=\s*1\s*$') {
  throw 'SANITY FAIL: IsModify=1 still present after write'
}
if ($check -match '192\.168\.198\.255') {
  throw 'SANITY FAIL: .255 still present in config'
}

Write-Host 'Configure-Role done.'
