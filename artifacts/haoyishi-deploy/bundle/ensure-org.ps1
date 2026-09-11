<#
.SYNOPSIS
  Ensure sys_organization has non-empty org fields so TfrmCorpset wizard is skipped.
#>
[CmdletBinding()]
param(
  [string]$MysqlHost = '127.0.0.1',
  [int]$Port = 3306,
  [string]$User = 'root',
  [string]$Password = '1016',
  [string]$Database = 'hys',
  [string]$OrgName = '好医师诊所',
  [string]$Address = '内网部署',
  [string]$Tel = '00000000'
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$sql = @"
UPDATE sys_organization
SET
  org_name = IF(org_name IS NULL OR org_name='', '$OrgName', org_name),
  address  = IF(address IS NULL OR address='', '$Address', address),
  tel      = IF(tel IS NULL OR tel='', '$Tel', tel);
SELECT org_name, address, tel FROM sys_organization LIMIT 5;
"@

& mysql "-h$MysqlHost" "-P$Port" "-u$User" "-p$Password" $Database -e $sql
if ($LASTEXITCODE -ne 0) { throw 'ensure-org mysql failed' }
Write-Host 'ensure-org done'
