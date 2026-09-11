<#
.SYNOPSIS
  Hunt for hardcoded 192.168.198.128 (and related) DB target sources on a guest.
#>
[CmdletBinding()]
param(
  [string]$InstallRoot = 'C:\HaoYiShi',
  [string]$NeedleIp = '192.168.198.128'
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Continue'

Write-Host "=== hunt-128 InstallRoot=$InstallRoot Needle=$NeedleIp ==="

# ASCII + common encodings of the IP
$ascii = [System.Text.Encoding]::ASCII.GetBytes($NeedleIp)
$utf16 = [System.Text.Encoding]::Unicode.GetBytes($NeedleIp)
$gbk = [System.Text.Encoding]::GetEncoding(936).GetBytes($NeedleIp)

function Find-BytesInFile([string]$path, [byte[]]$pattern, [string]$label) {
  try {
    $fs = [System.IO.File]::OpenRead($path)
    try {
      $buf = New-Object byte[] 1048576
      $carry = New-Object byte[] 0
      $offset = [int64]0
      while (($n = $fs.Read($buf, 0, $buf.Length)) -gt 0) {
        $data = New-Object byte[] ($carry.Length + $n)
        [Array]::Copy($carry, 0, $data, 0, $carry.Length)
        [Array]::Copy($buf, 0, $data, $carry.Length, $n)
        for ($i = 0; $i -le $data.Length - $pattern.Length; $i++) {
          $ok = $true
          for ($j = 0; $j -lt $pattern.Length; $j++) {
            if ($data[$i + $j] -ne $pattern[$j]) { $ok = $false; break }
          }
          if ($ok) {
            $abs = $offset - $carry.Length + $i
            if ($abs -lt 0) { $abs = $offset + $i }
            Write-Host ("HIT {0} {1} @ 0x{2:X}" -f $label, $path, $abs)
          }
        }
        $keep = [Math]::Min($pattern.Length - 1, $data.Length)
        $carry = New-Object byte[] $keep
        if ($keep -gt 0) {
          [Array]::Copy($data, $data.Length - $keep, $carry, 0, $keep)
        }
        $offset += $n
      }
    } finally { $fs.Close() }
  } catch {
    Write-Warning "skip $path : $_"
  }
}

Write-Host '--- config / ini / xml / json / dat text grep ---'
$ext = @('*.ini', '*.xml', '*.json', '*.config', '*.txt', '*.dat', '*.cfg', '*.conf', '*.sql', '*.db')
Get-ChildItem -LiteralPath $InstallRoot -Recurse -Include $ext -ErrorAction SilentlyContinue |
  ForEach-Object {
    try {
      $t = [System.IO.File]::ReadAllText($_.FullName, [System.Text.Encoding]::Default)
      if ($t -match [regex]::Escape($NeedleIp) -or $t -match '192\.168\.198\.255' -or $t -match '198\.128') {
        Write-Host "TEXT $($_.FullName)"
        Select-String -Path $_.FullName -Pattern '192\.168\.198\.(128|255)|198\.128' -Encoding Default -ErrorAction SilentlyContinue |
          ForEach-Object { Write-Host "  L$($_.LineNumber): $($_.Line.Trim())" }
      }
    } catch {}
  }

Write-Host '--- binary scan (exe/dll under install, may take a while) ---'
Get-ChildItem -LiteralPath $InstallRoot -Recurse -Include *.exe,*.dll,*.bpl,*.db,*.dat -ErrorAction SilentlyContinue |
  Where-Object { $_.Length -lt 80MB } |
  ForEach-Object {
    Find-BytesInFile $_.FullName $ascii 'ASCII'
    Find-BytesInFile $_.FullName $utf16 'UTF16'
  }

Write-Host '--- registry ---'
$regRoots = @(
  'HKLM:\SOFTWARE',
  'HKCU:\SOFTWARE',
  'HKLM:\SOFTWARE\WOW6432Node'
)
foreach ($root in $regRoots) {
  if (-not (Test-Path $root)) { continue }
  Get-ChildItem $root -Recurse -ErrorAction SilentlyContinue |
    Where-Object { $_.Name -match 'Hys|HaoYi|Zonny|Medical|好医师' } |
    ForEach-Object {
      try {
        $props = Get-ItemProperty $_.PSPath -ErrorAction SilentlyContinue
        $props.PSObject.Properties | ForEach-Object {
          if ($_.Value -match '192\.168\.198\.(128|255)') {
            Write-Host "REG $($_.PSPath) $($_.Name)=$($_.Value)"
          }
        }
      } catch {}
    }
}

Write-Host '--- live TCP ---'
try {
  Get-NetTCPConnection -ErrorAction SilentlyContinue |
    Where-Object { $_.RemoteAddress -eq $NeedleIp -or $_.RemotePort -eq 3306 } |
    Select-Object State, LocalAddress, RemoteAddress, RemotePort, OwningProcess |
    Format-Table -AutoSize | Out-String | Write-Host
} catch {}

Write-Host '--- MySQL variables / grants sample ---'
& mysql -h127.0.0.1 -uroot -p1016 -e "SHOW VARIABLES LIKE 'bind%'; SELECT user,host FROM mysql.user;" 2>&1 | Write-Host

Write-Host 'hunt-128 done'
