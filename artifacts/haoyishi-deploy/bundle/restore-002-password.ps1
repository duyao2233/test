<#
.SYNOPSIS
  Restore known-good d_password for docid 002 (lab). Does not invent ciphertext for other users.
#>
[CmdletBinding()]
param(
  [string]$MysqlHost = '127.0.0.1',
  [int]$Port = 3306,
  [string]$User = 'root',
  [string]$Password = '1016',
  [string]$Database = 'hys',
  [string]$DocId = '002',
  [string]$Cipher = 'HnC2rIUx5iPPpgb4jKufzi4pE1fPV1jo3Wzna+xKH3mIuvkduMk='
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

if ($DocId -ne '002') {
  Write-Warning 'Ciphertext is salted per user. Only 002 is proven with this Cipher. Aborting for other DocId.'
  throw "Refusing to apply 002 cipher to docid=$DocId"
}

$sql = "UPDATE doctor SET d_password='$Cipher' WHERE docid='$DocId'; SELECT docid, usr_id, d_password, last_login_time FROM doctor WHERE docid='$DocId';"
& mysql "-h$MysqlHost" "-P$Port" "-u$User" "-p$Password" $Database -e $sql
if ($LASTEXITCODE -ne 0) { throw 'restore password failed' }
Write-Host "Restored d_password for docid=$DocId (plaintext login: 123456)"
