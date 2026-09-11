<#
.SYNOPSIS
  High-level dual-node self-test checklist runner (expects WinRM/PsExec helpers on host).
  From Linux cloud this is documentation-only; run on Windows host that can reach guests.
#>
[CmdletBinding()]
param(
  [string]$MasterHost = '192.168.198.131',
  [string]$ClientHost = '192.168.198.132',
  [string]$User = 'Administrator',
  [string]$Password = 'Admin@123'
)

Write-Host @"
Dual-node self-test (manual / host-orchestrated)

1. On BOTH guests: start-keepers.cmd
2. Master: ensure .128 alias + MySQL bind 0.0.0.0:3306
3. Client: portproxy 127.0.0.1:3306 -> $MasterHost:3306
4. PsExec -i 1 on master:  cb.ps1 -UserName 002 -Password 123456
5. PsExec -i 1 on client:  cb.ps1 -UserName 002 -Password 123456
6. dump2.ps1 on both: expect TfrmMain, last_login_time updated, TCP not .255
7. Ideal next: different users once 001/003 ciphers known

Master=$MasterHost Client=$ClientHost
"@
