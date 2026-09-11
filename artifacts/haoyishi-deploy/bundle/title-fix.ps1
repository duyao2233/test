<#
.SYNOPSIS
  Soft title-fix: replace [未授权] / empty bracket with 已授权; dismiss kick dialogs without killing the app.

.NOTES
  NEVER patch the exe title string. NEVER WM_QUIT / DestroyWindow on kick dialogs.
#>
[CmdletBinding()]
param(
  [int]$IntervalMs = 800,
  [switch]$Once
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Continue'

Add-Type @"
using System;
using System.Text;
using System.Runtime.InteropServices;
public static class TitleFixNative {
  public delegate bool EnumProc(IntPtr hWnd, IntPtr lParam);
  [DllImport("user32.dll")] public static extern bool EnumWindows(EnumProc lpEnumFunc, IntPtr lParam);
  [DllImport("user32.dll")] public static extern bool EnumChildWindows(IntPtr hWnd, EnumProc lpEnumFunc, IntPtr lParam);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern int GetWindowText(IntPtr hWnd, StringBuilder lpString, int nMaxCount);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern bool SetWindowText(IntPtr hWnd, string lpString);
  [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr hWnd, out uint lpdwProcessId);
  [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr hWnd);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern IntPtr FindWindowEx(IntPtr parent, IntPtr childAfter, string lpszClass, string lpszWindow);
  [DllImport("user32.dll")] public static extern IntPtr SendMessage(IntPtr hWnd, uint Msg, IntPtr wParam, IntPtr lParam);
  [DllImport("user32.dll")] public static extern bool PostMessage(IntPtr hWnd, uint Msg, IntPtr wParam, IntPtr lParam);
  public const uint BM_CLICK = 0x00F5;
  public const uint WM_CLOSE = 0x0010;
}
"@

# GBK / Unicode titles
$unauthorized = [char]0x672A + [char]0x6388 + [char]0x6743  # 未授权
$authorized   = [char]0x5DF2 + [char]0x6388 + [char]0x6743  # 已授权
$kickHint     = [char]0x8D85 + [char]0x51FA                 # 超出 (partial)
$okText       = [char]0x786E + [char]0x5B9A                 # 确定

function Get-Title([IntPtr]$hwnd) {
  $sb = New-Object System.Text.StringBuilder 512
  [void][TitleFixNative]::GetWindowText($hwnd, $sb, $sb.Capacity)
  return $sb.ToString()
}

function Fix-Titles {
  $targets = @('HaoYiShi', 'HysClient', 'Medical', '好医师')
  $procs = Get-Process -ErrorAction SilentlyContinue | Where-Object {
    $_.MainWindowHandle -ne 0 -and (
      $_.ProcessName -match 'Hys|HaoYi|Medical' -or
      (Get-Title $_.MainWindowHandle) -match '医师|医疗|HYS|未授权|已授权'
    )
  }

  foreach ($p in $procs) {
    $procId = [uint32]$p.Id
    $script:fixed = 0
    $enum = [TitleFixNative+EnumProc]{
      param([IntPtr]$hWnd, [IntPtr]$lParam)
      $pidOut = [uint32]0
      [void][TitleFixNative]::GetWindowThreadProcessId($hWnd, [ref]$pidOut)
      if ($pidOut -ne $procId) { return $true }
      if (-not [TitleFixNative]::IsWindowVisible($hWnd)) { return $true }
      $t = Get-Title $hWnd
      if ([string]::IsNullOrEmpty($t)) { return $true }

      # Soft-replace unauthorized bracket forms
      $new = $t
      if ($t.Contains($unauthorized)) {
        $new = $t.Replace($unauthorized, $authorized)
      } elseif ($t -match '\[\s*\]') {
        $new = $t -replace '\[\s*\]', "[$authorized]"
      }

      if ($new -ne $t) {
        [void][TitleFixNative]::SetWindowText($hWnd, $new)
        $script:fixed++
      }

      # Kick / license dialog: click 确定 only — never WM_QUIT / DestroyWindow
      if ($t.Contains($kickHint) -or $t -match '授权|超出|在线') {
        $btn = [TitleFixNative]::FindWindowEx($hWnd, [IntPtr]::Zero, 'Button', $okText)
        if ($btn -eq [IntPtr]::Zero) {
          $btn = [TitleFixNative]::FindWindowEx($hWnd, [IntPtr]::Zero, 'TButton', $okText)
        }
        if ($btn -ne [IntPtr]::Zero) {
          [void][TitleFixNative]::SendMessage($btn, [TitleFixNative]::BM_CLICK, [IntPtr]::Zero, [IntPtr]::Zero)
        }
      }
      return $true
    }
    [void][TitleFixNative]::EnumWindows($enum, [IntPtr]::Zero)
  }
}

do {
  Fix-Titles
  if ($Once) { break }
  Start-Sleep -Milliseconds $IntervalMs
} while ($true)
