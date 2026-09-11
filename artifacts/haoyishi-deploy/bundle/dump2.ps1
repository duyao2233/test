<#
.SYNOPSIS
  Dump login-related UI/process/MySQL state for debugging.
#>
[CmdletBinding()]
param(
  [string]$MysqlHost = '127.0.0.1',
  [int]$Port = 3306,
  [string]$User = 'root',
  [string]$Password = '1016',
  [string]$Database = 'hys'
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Continue'

Add-Type @"
using System;
using System.Text;
using System.Runtime.InteropServices;
public static class DumpNative {
  public delegate bool EnumProc(IntPtr hWnd, IntPtr lParam);
  [DllImport("user32.dll")] public static extern bool EnumWindows(EnumProc cb, IntPtr lp);
  [DllImport("user32.dll")] public static extern bool EnumChildWindows(IntPtr hWnd, EnumProc cb, IntPtr lp);
  [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr hWnd, out uint pid);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern int GetWindowText(IntPtr hWnd, StringBuilder s, int n);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern int GetClassName(IntPtr hWnd, StringBuilder s, int n);
  [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr hWnd);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern int SendMessage(IntPtr hWnd, uint Msg, IntPtr wParam, StringBuilder lParam);
  public const uint WM_GETTEXT = 0x000D;
}
"@

function T([IntPtr]$h) {
  $sb = New-Object System.Text.StringBuilder 512
  [void][DumpNative]::GetWindowText($h, $sb, $sb.Capacity)
  return $sb.ToString()
}
function C([IntPtr]$h) {
  $sb = New-Object System.Text.StringBuilder 256
  [void][DumpNative]::GetClassName($h, $sb, $sb.Capacity)
  return $sb.ToString()
}
function WM([IntPtr]$h) {
  $sb = New-Object System.Text.StringBuilder 512
  [void][DumpNative]::SendMessage($h, [DumpNative]::WM_GETTEXT, [IntPtr]512, $sb)
  return $sb.ToString()
}

Write-Host '=== PROCESSES ==='
Get-Process -ErrorAction SilentlyContinue | Where-Object {
  $_.ProcessName -match 'Hys|Hao|Medical|mysql'
} | Format-Table Id, ProcessName, MainWindowTitle -AutoSize | Out-String | Write-Host

Write-Host '=== TCP :3306 ==='
try {
  Get-NetTCPConnection -RemotePort 3306 -ErrorAction SilentlyContinue |
    Select-Object State, LocalAddress, LocalPort, RemoteAddress, RemotePort, OwningProcess |
    Format-Table -AutoSize | Out-String | Write-Host
  Get-NetTCPConnection -LocalPort 3306 -ErrorAction SilentlyContinue |
    Select-Object State, LocalAddress, LocalPort, RemoteAddress, RemotePort, OwningProcess |
    Format-Table -AutoSize | Out-String | Write-Host
} catch { Write-Host $_ }

Write-Host '=== WINDOWS ==='
$enum = [DumpNative+EnumProc]{
  param([IntPtr]$hWnd, [IntPtr]$lp)
  if (-not [DumpNative]::IsWindowVisible($hWnd)) { return $true }
  $cls = C $hWnd
  $title = T $hWnd
  if ($cls -match 'Tfrm|Thunder|#32770' -or $title -match '医师|登录|授权|欢迎|医疗') {
    $pidOut = [uint32]0
    [void][DumpNative]::GetWindowThreadProcessId($hWnd, [ref]$pidOut)
    Write-Host ("HWND={0:X} PID={1} CLASS={2} TITLE={3}" -f [int64]$hWnd, $pidOut, $cls, $title)
    if ($title) {
      $hex = ([System.Text.Encoding]::GetEncoding(936).GetBytes($title) | ForEach-Object { $_.ToString('x2') }) -join ' '
      Write-Host "  TITLE_GBK_HEX=$hex"
    }
    $child = [DumpNative+EnumProc]{
      param([IntPtr]$c, [IntPtr]$l2)
      $cc = C $c
      $ct = T $c
      $wm = ''
      if ($cc -match 'Edit|TRzEdit') { $wm = WM $c }
      if ($cc -match 'Edit|Button|Static|TRz|TAdv') {
        Write-Host "  CHILD CLASS=$cc GT='$ct' WM='$wm'"
      }
      return $true
    }
    [void][DumpNative]::EnumChildWindows($hWnd, $child, [IntPtr]::Zero)
  }
  return $true
}
[void][DumpNative]::EnumWindows($enum, [IntPtr]::Zero)

Write-Host '=== MYSQL doctor (sample) ==='
$sql = "SELECT docid, usr_id, LEFT(d_password,40) pwd, last_login_time, last_login_ip, is_online FROM doctor LIMIT 10;"
& mysql "-h$MysqlHost" "-P$Port" "-u$User" "-p$Password" $Database -e $sql 2>&1 | Write-Host

Write-Host '=== MYSQL org ==='
& mysql "-h$MysqlHost" "-P$Port" "-u$User" "-p$Password" $Database -e "SELECT * FROM sys_organization LIMIT 5;" 2>&1 | Write-Host

Write-Host '=== PORTPROXY ==='
netsh interface portproxy show v4tov4 2>&1 | Write-Host

Write-Host 'dump2 done'
