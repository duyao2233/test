<#
.SYNOPSIS
  Click-login automation for 好医师 TfrmLogin (Delphi TRzEdit).
  Proven path: PsExec -i 1 powershell -File cb.ps1

.NOTES
  - Do NOT force-write 999 into the top edit (often shows GT=999 but WM_GETTEXT is UserName).
  - Password via WM_CHAR per character after focus + EM_SETSEL.
  - Click only the 登录 AdvGlowButton (avoid 退出).
#>
[CmdletBinding()]
param(
  [string]$UserName = '002',
  [string]$Password = '123456',
  [string]$ExePath = 'C:\HaoYiShi\HysClient.exe',
  [int]$TimeoutSec = 90,
  [switch]$SkipLaunch
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

Add-Type @"
using System;
using System.Text;
using System.Runtime.InteropServices;
public static class CbNative {
  public delegate bool EnumProc(IntPtr hWnd, IntPtr lParam);
  [DllImport("user32.dll")] public static extern bool EnumWindows(EnumProc cb, IntPtr lp);
  [DllImport("user32.dll")] public static extern bool EnumChildWindows(IntPtr hWnd, EnumProc cb, IntPtr lp);
  [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr hWnd, out uint pid);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern int GetWindowText(IntPtr hWnd, StringBuilder s, int n);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern int GetClassName(IntPtr hWnd, StringBuilder s, int n);
  [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr hWnd);
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr hWnd);
  [DllImport("user32.dll")] public static extern IntPtr SetFocus(IntPtr hWnd);
  [DllImport("user32.dll")] public static extern bool PostMessage(IntPtr hWnd, uint Msg, IntPtr wParam, IntPtr lParam);
  [DllImport("user32.dll")] public static extern IntPtr SendMessage(IntPtr hWnd, uint Msg, IntPtr wParam, IntPtr lParam);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern IntPtr SendMessage(IntPtr hWnd, uint Msg, IntPtr wParam, string lParam);
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr hWnd, out RECT r);
  [DllImport("user32.dll")] public static extern bool SetCursorPos(int x, int y);
  [DllImport("user32.dll")] public static extern void mouse_event(uint flags, uint dx, uint dy, uint data, UIntPtr extra);
  [StructLayout(LayoutKind.Sequential)] public struct RECT { public int Left, Top, Right, Bottom; }
  public const uint WM_GETTEXT = 0x000D;
  public const uint WM_SETTEXT = 0x000C;
  public const uint WM_CHAR = 0x0102;
  public const uint EM_SETSEL = 0x00B1;
  public const uint BM_CLICK = 0x00F5;
  public const uint MOUSEEVENTF_LEFTDOWN = 0x0002;
  public const uint MOUSEEVENTF_LEFTUP = 0x0004;
}
"@

function Get-WndText([IntPtr]$h) {
  $sb = New-Object System.Text.StringBuilder 512
  [void][CbNative]::GetWindowText($h, $sb, $sb.Capacity)
  return $sb.ToString()
}
function Get-WndClass([IntPtr]$h) {
  $sb = New-Object System.Text.StringBuilder 256
  [void][CbNative]::GetClassName($h, $sb, $sb.Capacity)
  return $sb.ToString()
}
function Get-EditText([IntPtr]$h) {
  $sb = New-Object System.Text.StringBuilder 512
  [void][CbNative]::SendMessage($h, [CbNative]::WM_GETTEXT, [IntPtr]$sb.Capacity, $sb)
  # SendMessage string overload may not fill StringBuilder; use GetWindowText fallback + WM_GETTEXT via byte buffer
  $buf = New-Object System.Text.StringBuilder 512
  [CbNative]::SendMessage($h, [CbNative]::WM_GETTEXT, [IntPtr]512, $buf) | Out-Null
  $t = $buf.ToString()
  if ([string]::IsNullOrEmpty($t)) { $t = Get-WndText $h }
  return $t
}

function Click-Window([IntPtr]$h) {
  $r = New-Object CbNative+RECT
  [void][CbNative]::GetWindowRect($h, [ref]$r)
  $x = [int](($r.Left + $r.Right) / 2)
  $y = [int](($r.Top + $r.Bottom) / 2)
  [void][CbNative]::SetCursorPos($x, $y)
  Start-Sleep -Milliseconds 80
  [CbNative]::mouse_event([CbNative]::MOUSEEVENTF_LEFTDOWN, 0, 0, 0, [UIntPtr]::Zero)
  Start-Sleep -Milliseconds 40
  [CbNative]::mouse_event([CbNative]::MOUSEEVENTF_LEFTUP, 0, 0, 0, [UIntPtr]::Zero)
}

function Type-Chars([IntPtr]$edit, [string]$text) {
  Click-Window $edit
  Start-Sleep -Milliseconds 120
  [void][CbNative]::SendMessage($edit, [CbNative]::EM_SETSEL, [IntPtr]0, [IntPtr](-1))
  Start-Sleep -Milliseconds 50
  foreach ($ch in $text.ToCharArray()) {
    [void][CbNative]::PostMessage($edit, [CbNative]::WM_CHAR, [IntPtr][int][char]$ch, [IntPtr]::Zero)
    Start-Sleep -Milliseconds 30
  }
}

function Find-LoginUi {
  $script:loginHwnd = [IntPtr]::Zero
  $script:edits = New-Object System.Collections.Generic.List[IntPtr]
  $script:loginBtn = [IntPtr]::Zero
  $script:hasMain = $false

  $topEnum = [CbNative+EnumProc]{
    param([IntPtr]$hWnd, [IntPtr]$lp)
    if (-not [CbNative]::IsWindowVisible($hWnd)) { return $true }
    $cls = Get-WndClass $hWnd
    $title = Get-WndText $hWnd
    $pidOut = [uint32]0
    [void][CbNative]::GetWindowThreadProcessId($hWnd, [ref]$pidOut)

    # Main form
    if ($cls -eq 'TfrmMain' -or $title -match '主界面|主窗体') {
      $script:hasMain = $true
    }

    # DB fail MessageBox often titled 欢迎使用医疗软件
    if ($cls -eq '#32770' -and $title -match '欢迎|医疗') {
      $staticText = ''
      $childEnumMsg = [CbNative+EnumProc]{
        param([IntPtr]$c, [IntPtr]$l2)
        if ((Get-WndClass $c) -eq 'Static') {
          $script:msgStatic = Get-WndText $c
        }
        return $true
      }
      $script:msgStatic = ''
      [void][CbNative]::EnumChildWindows($hWnd, $childEnumMsg, [IntPtr]::Zero)
      Write-Host "MSGBOX: $title | $($script:msgStatic)"
      # Click 确定 to dismiss
      $childEnumBtn = [CbNative+EnumProc]{
        param([IntPtr]$c, [IntPtr]$l2)
        $ct = Get-WndText $c
        if ($ct -match '确定|OK') {
          [void][CbNative]::SendMessage($c, [CbNative]::BM_CLICK, [IntPtr]::Zero, [IntPtr]::Zero)
        }
        return $true
      }
      [void][CbNative]::EnumChildWindows($hWnd, $childEnumBtn, [IntPtr]::Zero)
      return $true
    }

    if ($cls -eq 'TfrmLogin' -or ($title -match '登录|Login' -and $cls -match 'Thunder|Tfrm')) {
      $script:loginHwnd = $hWnd
      $script:edits.Clear()
      $childEnum = [CbNative+EnumProc]{
        param([IntPtr]$c, [IntPtr]$l2)
        $cc = Get-WndClass $c
        $ct = Get-WndText $c
        if ($cc -match 'TRzEdit|TEdit|Edit') {
          $script:edits.Add($c) | Out-Null
        }
        if ($cc -match 'TAdvGlowButton|TButton|Button' -and $ct -eq '登录') {
          $script:loginBtn = $c
        }
        return $true
      }
      [void][CbNative]::EnumChildWindows($hWnd, $childEnum, [IntPtr]::Zero)
    }
    return $true
  }
  [void][CbNative]::EnumWindows($topEnum, [IntPtr]::Zero)
}

if (-not $SkipLaunch) {
  $running = Get-Process -ErrorAction SilentlyContinue | Where-Object { $_.Path -and $_.Path -like '*Hys*' }
  if (-not $running) {
    if (-not (Test-Path -LiteralPath $ExePath)) {
      $cand = Get-ChildItem -Path 'C:\HaoYiShi' -Filter '*.exe' -ErrorAction SilentlyContinue |
        Where-Object { $_.Name -match 'Hys|Client|Main' } | Select-Object -First 1
      if ($cand) { $ExePath = $cand.FullName }
    }
    Write-Host "Launch $ExePath"
    Start-Process -FilePath $ExePath
  }
}

$deadline = (Get-Date).AddSeconds($TimeoutSec)
$logged = $false
while ((Get-Date) -lt $deadline) {
  Find-LoginUi
  if ($script:hasMain) {
    Write-Host 'LOGGED_IN: TfrmMain present'
    $logged = $true
    break
  }
  if ($script:loginHwnd -ne [IntPtr]::Zero -and $script:edits.Count -ge 2) {
    [void][CbNative]::SetForegroundWindow($script:loginHwnd)
    # Heuristic: edits ordered top→bottom. Top often UserName (WM_GETTEXT), password is usually last or second-to-last.
    $userEdit = $script:edits[0]
    $passEdit = $script:edits[$script:edits.Count - 1]
    $curUser = Get-EditText $userEdit
    Write-Host "Login edits=$($script:edits.Count) userEditWM='$curUser' targetUser=$UserName"
    if ($curUser -ne $UserName) {
      Type-Chars $userEdit $UserName
    }
    Type-Chars $passEdit $Password
    Start-Sleep -Milliseconds 200
    if ($script:loginBtn -ne [IntPtr]::Zero) {
      Write-Host 'Click 登录'
      Click-Window $script:loginBtn
      [void][CbNative]::SendMessage($script:loginBtn, [CbNative]::BM_CLICK, [IntPtr]::Zero, [IntPtr]::Zero)
    } else {
      Write-Warning 'Login button not found'
    }
    Start-Sleep -Seconds 3
  } else {
    Start-Sleep -Milliseconds 800
  }
}

if (-not $logged) {
  Find-LoginUi
  if ($script:hasMain) {
    Write-Host 'LOGGED_IN: TfrmMain present'
    exit 0
  }
  Write-Error 'LOGIN_FAIL: TfrmMain not seen before timeout'
  exit 1
}
exit 0
