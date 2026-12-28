param(
    [Parameter(Mandatory = $true)][string]$InputGb,
    [Parameter(Mandatory = $true)][string]$Output,
    [string]$Format = "png",
    [int]$Rotation = 0,
    [int]$LabelFontSize = 15,
    [int]$RulerFontSize = 16,
    [int]$TitleFontSize = 20,
    [ValidateSet("Outside", "Inside", "Inside/Outside", "None")][string]$LabelPosition = "Outside",
    [int]$Width = 0,
    [int]$Height = 0,
    [double]$Scale = 2.0,
    [int]$TimeoutSec = 60,
    [switch]$NoCrop,
    [switch]$KeepOpen,
    [switch]$NoMaximize
)

$ErrorActionPreference = "Stop"

Add-Type -AssemblyName UIAutomationClient
Add-Type -AssemblyName UIAutomationTypes
Add-Type -AssemblyName System.Drawing
Add-Type -ReferencedAssemblies "System.Drawing" @"
using System;
using System.Drawing;
using System.Drawing.Imaging;
using System.Runtime.InteropServices;
using System.Text;
using System.Threading;

public class UgMapNative {
    [DllImport("shcore.dll")] public static extern int SetProcessDpiAwareness(int v);
    [DllImport("user32.dll")] public static extern bool SetCursorPos(int x, int y);
    [DllImport("user32.dll")] public static extern void mouse_event(uint f, uint dx, uint dy, uint d, UIntPtr e);
    [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
    [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
    [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
    [DllImport("kernel32.dll")] public static extern uint GetCurrentThreadId();
    [DllImport("user32.dll")] public static extern bool AttachThreadInput(uint a, uint b, bool attach);
    [DllImport("user32.dll")] public static extern void SwitchToThisWindow(IntPtr h, bool alt);
    [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int cmd);
    [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
    [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
    [DllImport("user32.dll", CharSet = CharSet.Unicode)] public static extern int GetWindowText(IntPtr h, StringBuilder sb, int n);
    [DllImport("user32.dll")] public static extern bool EnumWindows(EnumProc cb, IntPtr l);
    public delegate bool EnumProc(IntPtr h, IntPtr l);
    [StructLayout(LayoutKind.Sequential)] public struct RECT { public int L, T, R, B; }

    public static IntPtr FindWindowContains(uint pid, string subtitle, int minWidth) {
        IntPtr found = IntPtr.Zero;
        EnumWindows((h, l) => {
            if (!IsWindowVisible(h)) return true;
            RECT r; GetWindowRect(h, out r);
            if (minWidth > 0 && (r.R - r.L) < minWidth) return true;
            var sb = new StringBuilder(512); GetWindowText(h, sb, 512);
            if (!sb.ToString().Contains(subtitle)) return true;
            uint p; GetWindowThreadProcessId(h, out p);
            if (pid != 0 && p != pid) return true;
            found = h; return false;
        }, IntPtr.Zero);
        return found;
    }

    public static IntPtr FindWindowExact(uint pid, string title) {
        IntPtr found = IntPtr.Zero;
        EnumWindows((h, l) => {
            if (!IsWindowVisible(h)) return true;
            var sb = new StringBuilder(512); GetWindowText(h, sb, 512);
            if (sb.ToString() != title) return true;
            uint p; GetWindowThreadProcessId(h, out p);
            if (pid != 0 && p != pid) return true;
            found = h; return false;
        }, IntPtr.Zero);
        return found;
    }

    public static void Activate(IntPtr h) {
        IntPtr fg = GetForegroundWindow();
        uint p; uint t2 = GetWindowThreadProcessId(fg, out p);
        uint cur = GetCurrentThreadId();
        AttachThreadInput(cur, t2, true);
        SetForegroundWindow(h);
        SwitchToThisWindow(h, true);
        AttachThreadInput(cur, t2, false);
    }

    public static void Click(int x, int y) {
        SetCursorPos(x, y); Thread.Sleep(70);
        mouse_event(2, 0, 0, 0, UIntPtr.Zero); Thread.Sleep(40);
        mouse_event(4, 0, 0, 0, UIntPtr.Zero); Thread.Sleep(110);
    }

    public static Bitmap CropWhite(Bitmap src, int pad) {
        int w = src.Width, h = src.Height;
        Bitmap bmp = null;
        try {
            bmp = src.Clone(new Rectangle(0, 0, w, h), PixelFormat.Format24bppRgb);
            var d = bmp.LockBits(new Rectangle(0, 0, w, h), ImageLockMode.ReadOnly, PixelFormat.Format24bppRgb);
            int stride = d.Stride;
            byte[] buf = new byte[stride * h];
            Marshal.Copy(d.Scan0, buf, 0, buf.Length);
            bmp.UnlockBits(d);
            int minx = w, miny = h, maxx = -1, maxy = -1;
            for (int y = 0; y < h; y++) {
                int row = y * stride;
                for (int x = 0; x < w; x++) {
                    int i = row + x * 3;
                    int b = buf[i], g = buf[i + 1], r = buf[i + 2];
                    if (!(r >= 250 && g >= 250 && b >= 250)) {
                        if (x < minx) minx = x;
                        if (x > maxx) maxx = x;
                        if (y < miny) miny = y;
                        if (y > maxy) maxy = y;
                    }
                }
            }
            if (maxx < minx) return new Bitmap(src);
            minx = Math.Max(0, minx - pad);
            miny = Math.Max(0, miny - pad);
            maxx = Math.Min(w - 1, maxx + pad);
            maxy = Math.Min(h - 1, maxy + pad);
            return bmp.Clone(new Rectangle(minx, miny, maxx - minx + 1, maxy - miny + 1), PixelFormat.Format24bppRgb);
        } catch {
            return new Bitmap(src);
        } finally {
            if (bmp != null) bmp.Dispose();
        }
    }
}
"@

[UgMapNative]::SetProcessDpiAwareness(2) | Out-Null

function Fail([string]$Message) {
    throw $Message
}

function Get-Root([IntPtr]$Hwnd) {
    return [System.Windows.Automation.AutomationElement]::FromHandle($Hwnd)
}

function Get-All($Root) {
    return $Root.FindAll(
        [System.Windows.Automation.TreeScope]::Descendants,
        [System.Windows.Automation.Condition]::TrueCondition
    )
}

function Click-Rect($Rect) {
    $x = [int]($Rect.X + $Rect.Width / 2)
    $y = [int]($Rect.Y + $Rect.Height / 2)
    [UgMapNative]::Click($x, $y)
}

function Set-Spinner($Element, [double]$Value) {
    $pat = $Element.GetCurrentPattern([System.Windows.Automation.RangeValuePattern]::Pattern)
    if ([math]::Abs($pat.Current.Value - $Value) -gt 0.001) {
        $pat.SetValue($Value)
    }
    Start-Sleep -Milliseconds 120
}

function Read-Spinner($Element) {
    $pat = $Element.GetCurrentPattern([System.Windows.Automation.RangeValuePattern]::Pattern)
    return [double]$pat.Current.Value
}

function Read-Combo($Element) {
    try {
        $pat = $Element.GetCurrentPattern([System.Windows.Automation.ValuePattern]::Pattern)
        return [string]$pat.Current.Value
    } catch {
        return ""
    }
}

function Get-PanelSpinners([IntPtr]$Hwnd) {
    $root = Get-Root $Hwnd
    $rr = $root.Current.BoundingRectangle
    $res = @()
    foreach ($e in (Get-All $root)) {
        if ($e.Current.ControlType -ne [System.Windows.Automation.ControlType]::Spinner) { continue }
        $r = $e.Current.BoundingRectangle
        if ($r.Width -gt 100 -and $r.Height -gt 10 -and $r.X -gt ($rr.Right - 450) -and $r.Y -gt ($rr.Top + 50)) {
            $res += $e
        }
    }
    return $res
}

function Get-PanelCombos([IntPtr]$Hwnd) {
    $root = Get-Root $Hwnd
    $rr = $root.Current.BoundingRectangle
    $res = @()
    foreach ($e in (Get-All $root)) {
        if ($e.Current.ControlType -ne [System.Windows.Automation.ControlType]::ComboBox) { continue }
        $r = $e.Current.BoundingRectangle
        if ($r.Width -gt 100 -and $r.Height -gt 10 -and $r.X -gt ($rr.Right - 450) -and $r.Y -gt ($rr.Top + 50)) {
            $res += $e
        }
    }
    return $res
}

function Get-RotationBar([IntPtr]$Hwnd) {
    $root = Get-Root $Hwnd
    foreach ($e in (Get-All $root)) {
        if ($e.Current.ControlType -ne [System.Windows.Automation.ControlType]::ScrollBar) { continue }
        $r = $e.Current.BoundingRectangle
        if ($r.Width -lt 400 -or $r.Height -gt 30) { continue }
        try {
            $pat = $e.GetCurrentPattern([System.Windows.Automation.RangeValuePattern]::Pattern)
            if ($pat.Current.Maximum -gt 300 -and $pat.Current.Maximum -lt 400) { return $e }
        } catch {}
    }
    return $null
}

function Wait-RotationBar([IntPtr]$Hwnd, [int]$Seconds) {
    $deadline = (Get-Date).AddSeconds($Seconds)
    while ((Get-Date) -lt $deadline) {
        $bar = Get-RotationBar $Hwnd
        if ($bar -ne $null) { return $bar }
        Start-Sleep -Milliseconds 400
    }
    return $null
}

function Ensure-SettingsPanel([IntPtr]$Hwnd) {
    $spinners = @(Get-PanelSpinners $Hwnd)
    if ($spinners.Count -ge 3) { return }

    $root = Get-Root $Hwnd
    $rr = $root.Current.BoundingRectangle
    $images = @()
    foreach ($e in (Get-All $root)) {
        if ($e.Current.ControlType -ne [System.Windows.Automation.ControlType]::Image) { continue }
        $r = $e.Current.BoundingRectangle
        if ($r.Width -ge 20 -and $r.Width -le 50 -and $r.Height -ge 20 -and $r.Height -le 50 `
            -and $r.X -gt ($rr.Right - 80) -and $r.Y -gt ($rr.Top + 100) -and $r.Y -lt ($rr.Bottom - 200)) {
            $images += $e
        }
    }
    if ($images.Count -eq 0) { Fail "Cannot find the Circular View Settings tab in UGENE." }
    $sorted = @($images | Sort-Object { $_.Current.BoundingRectangle.Y })
    $tab = $sorted[$sorted.Count - 1]
    Click-Rect $tab.Current.BoundingRectangle
    $deadline = (Get-Date).AddSeconds(5)
    while ((Get-Date) -lt $deadline) {
        Start-Sleep -Milliseconds 200
        if (@(Get-PanelSpinners $Hwnd).Count -ge 3) { return }
    }
    Fail "Circular View Settings panel did not open."
}

function Set-LabelPosition([IntPtr]$Hwnd, [string]$Position) {
    $combo = $null
    foreach ($c in @(Get-PanelCombos $Hwnd)) {
        $v = Read-Combo $c
        if ($v -eq "Inside" -or $v -eq "Outside" -or $v -eq "Inside/Outside" -or $v -eq "None") {
            $combo = $c
            break
        }
    }
    if ($combo -eq $null) {
        $combos = @(Get-PanelCombos $Hwnd | Sort-Object { $_.Current.BoundingRectangle.Y })
        if ($combos.Count -lt 2) { Fail "Label position combo box not found." }
        $combo = $combos[$combos.Count - 1]
    }
    if ((Read-Combo $combo) -eq $Position) { return }

    Click-Rect $combo.Current.BoundingRectangle
    Start-Sleep -Milliseconds 300
    $root = Get-Root $Hwnd
    $item = $null
    foreach ($e in (Get-All $root)) {
        if ($e.Current.ControlType -ne [System.Windows.Automation.ControlType]::ListItem) { continue }
        if ($e.Current.Name -ne $Position) { continue }
        $r = $e.Current.BoundingRectangle
        if ($r.Width -gt 0 -and $r.Height -gt 0) { $item = $e; break }
    }
    if ($item -eq $null) { Fail "Label position option '$Position' not found." }
    Click-Rect $item.Current.BoundingRectangle
    Start-Sleep -Milliseconds 250

    foreach ($c in @(Get-PanelCombos $Hwnd)) {
        $v = Read-Combo $c
        if ($v -eq $Position) { return }
    }
    Fail "Could not switch label position to '$Position' (current: '$(Read-Combo $combo)')."
}

$InputGb = [System.IO.Path]::GetFullPath($InputGb)
$Output = [System.IO.Path]::GetFullPath($Output)
if (-not (Test-Path -LiteralPath $InputGb)) { Fail "Input GenBank not found: $InputGb" }
$outDir = [System.IO.Path]::GetDirectoryName($Output)
if (-not (Test-Path -LiteralPath $outDir)) { New-Item -ItemType Directory -Force -Path $outDir | Out-Null }

$fmts = @{
    "png" = "PNG"; "jpg" = "JPG"; "jpeg" = "JPG"; "bmp" = "BMP";
    "pdf" = "PDF"; "svg" = "SVG"; "ps" = "PS"; "tiff" = "TIFF"; "tif" = "TIFF"
}
$fmtLower = $Format.Trim().TrimStart(".").ToLower()
if (-not $fmts.ContainsKey($fmtLower)) { Fail "Unsupported output format: $Format (use png/svg/pdf/jpg/bmp/tiff/ps)" }
$fmtUpper = $fmts[$fmtLower]

# Locate portable UGENE next to the skill, or via environment / default location.
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$candidates = @()
if ($env:UGENE_OPENCLONING_PORTABLE) { $candidates += $env:UGENE_OPENCLONING_PORTABLE }
# .../<portable>/UGENE/opencloning/skill/plasmid-map/scripts -> walk up to portable
$p = $scriptDir
for ($i = 0; $i -lt 8; $i++) {
    if (Test-Path -LiteralPath (Join-Path $p "UGENE\ugeneui.exe")) { $candidates += $p; break }
    $parent = Split-Path -Parent $p
    if (-not $parent -or $parent -eq $p) { break }
    $p = $parent
}
$candidates += "D:\bin\ugene\ugene-opencloning\dist\UGENE-OpenCloning-Portable"
$portable = $null
foreach ($c in $candidates) {
    if ($c -and (Test-Path -LiteralPath (Join-Path $c "UGENE\ugeneui.exe"))) { $portable = (Resolve-Path -LiteralPath $c).Path; break }
}
if (-not $portable) { Fail "Portable UGENE not found. Set UGENE_OPENCLONING_PORTABLE." }
$ugeneDir = Join-Path $portable "UGENE"
$ugeneExe = Join-Path $ugeneDir "ugeneui.exe"

if (Get-Process -Name "ugeneui" -ErrorAction SilentlyContinue) {
    Fail "A UGENE GUI window is already running. Close it before rendering a map (UGENE shares one configuration/window state)."
}

$tmpOut = Join-Path $outDir ("." + [System.IO.Path]::GetFileNameWithoutExtension($Output) + ".tmp_ugene_export." + $fmtLower)
if (Test-Path -LiteralPath $tmpOut) { Remove-Item -LiteralPath $tmpOut -Force }
if (Test-Path -LiteralPath $Output) { Remove-Item -LiteralPath $Output -Force }

$proc = $null
try {
    $env:QT_FONT_DPI = "96"
    $psi = New-Object System.Diagnostics.ProcessStartInfo
    $psi.FileName = $ugeneExe
    $psi.WorkingDirectory = $ugeneDir
    $psi.Arguments = '"' + $InputGb + '"'
    $psi.UseShellExecute = $false
    $proc = [System.Diagnostics.Process]::Start($psi)
    if ($proc -eq $null) { Fail "Failed to start UGENE: $ugeneExe" }
    $pid32 = [uint32]$proc.Id

    $hwnd = [IntPtr]::Zero
    $deadline = (Get-Date).AddSeconds($TimeoutSec)
    while ((Get-Date) -lt $deadline -and $hwnd -eq [IntPtr]::Zero) {
        $hwnd = [UgMapNative]::FindWindowContains($pid32, "UGENE", 600)
        if ($hwnd -eq [IntPtr]::Zero) { Start-Sleep -Milliseconds 300 }
    }
    if ($hwnd -eq [IntPtr]::Zero) { Fail "UGENE main window did not appear within $TimeoutSec s." }

    if (-not $NoMaximize) {
        [UgMapNative]::ShowWindow($hwnd, 3) | Out-Null
        Start-Sleep -Milliseconds 400
    }
    [UgMapNative]::Activate($hwnd)
    Start-Sleep -Milliseconds 300

    $rotBar = Wait-RotationBar $hwnd $TimeoutSec
    if ($rotBar -eq $null) {
        Fail "UGENE Circular View did not appear. The input sequence may be linear (only circular DNA gets a circular view)."
    }

    Ensure-SettingsPanel $hwnd
    $spinners = @(Get-PanelSpinners $hwnd | Sort-Object { $_.Current.BoundingRectangle.Y })
    if ($spinners.Count -lt 3) { Fail "Circular View Settings spinners not found." }
    Set-Spinner $spinners[0] $TitleFontSize
    Set-Spinner $spinners[1] $RulerFontSize
    Set-Spinner $spinners[2] $LabelFontSize
    Start-Sleep -Milliseconds 200

    Set-LabelPosition $hwnd $LabelPosition
    Start-Sleep -Milliseconds 200

    $rotBar = Get-RotationBar $hwnd
    if ($rotBar -eq $null) { Fail "Circular view rotation control not found." }
    $rotPat = $rotBar.GetCurrentPattern([System.Windows.Automation.RangeValuePattern]::Pattern)
    $rotPat.SetValue([double]$Rotation)
    Start-Sleep -Milliseconds 500

    # Click "Save circular view as image..."
    $root = Get-Root $hwnd
    $saveBtn = $null
    foreach ($e in (Get-All $root)) {
        if ($e.Current.ControlType -eq [System.Windows.Automation.ControlType]::Button -and $e.Current.Name -eq "Save circular view as image") {
            $r = $e.Current.BoundingRectangle
            if ($r.Width -gt 0) { $saveBtn = $e; break }
        }
    }
    if ($saveBtn -eq $null) { Fail "Save circular view as image button not found." }
    [UgMapNative]::Activate($hwnd)
    Start-Sleep -Milliseconds 150
    Click-Rect $saveBtn.Current.BoundingRectangle

    $dlgHwnd = [IntPtr]::Zero
    $deadline = (Get-Date).AddSeconds(8)
    while ((Get-Date) -lt $deadline -and $dlgHwnd -eq [IntPtr]::Zero) {
        $dlgHwnd = [UgMapNative]::FindWindowExact($pid32, "Export Image")
        if ($dlgHwnd -eq [IntPtr]::Zero) { Start-Sleep -Milliseconds 200 }
    }
    if ($dlgHwnd -eq [IntPtr]::Zero) { Fail "Export Image dialog did not open." }
    [UgMapNative]::Activate($dlgHwnd)
    Start-Sleep -Milliseconds 150

    $droot = Get-Root $dlgHwnd
    $edit = $null
    $fmtCombo = $null
    $dialogSpinners = @()
    $exportBtn = $null
    foreach ($e in (Get-All $droot)) {
        $ct = $e.Current.ControlType
        $nm = $e.Current.Name
        $r = $e.Current.BoundingRectangle
        if ($ct -eq [System.Windows.Automation.ControlType]::Edit -and $nm -eq "Export to file") { $edit = $e }
        if ($ct -eq [System.Windows.Automation.ControlType]::ComboBox -and $nm -eq "Export to file") { $fmtCombo = $e }
        if ($ct -eq [System.Windows.Automation.ControlType]::Spinner -and $r.Width -gt 40) { $dialogSpinners += $e }
        if ($ct -eq [System.Windows.Automation.ControlType]::Button -and $nm -eq "Export") { $exportBtn = $e }
    }
    if ($edit -eq $null -or $exportBtn -eq $null) { Fail "Export dialog controls not found." }

    $vp = $edit.GetCurrentPattern([System.Windows.Automation.ValuePattern]::Pattern)
    try { $vp.SetValue($tmpOut) } catch { Fail "Cannot set export file name: $($_.Exception.Message)" }
    Start-Sleep -Milliseconds 120

    if ($fmtCombo -ne $null) {
        $curFmt = (Read-Combo $fmtCombo).ToUpper()
        if ($curFmt -ne $fmtUpper) {
            Click-Rect $fmtCombo.Current.BoundingRectangle
            Start-Sleep -Milliseconds 250
            $droot2 = Get-Root $dlgHwnd
            $fmtItem = $null
            foreach ($e in (Get-All $droot2)) {
                if ($e.Current.ControlType -ne [System.Windows.Automation.ControlType]::ListItem) { continue }
                if ($e.Current.Name -ne $fmtUpper) { continue }
                $r = $e.Current.BoundingRectangle
                if ($r.Width -gt 0 -and $r.Height -gt 0) { $fmtItem = $e; break }
            }
            if ($fmtItem -eq $null) { Fail "Export format '$fmtUpper' not found." }
            Click-Rect $fmtItem.Current.BoundingRectangle
            Start-Sleep -Milliseconds 200
        }
    }

    $dialogSpinners = @($dialogSpinners | Sort-Object { $_.Current.BoundingRectangle.X })
    if ($dialogSpinners.Count -ge 2) {
        $wSpin = $dialogSpinners[0]
        $hSpin = $dialogSpinners[1]
        $curW = Read-Spinner $wSpin
        $curH = Read-Spinner $hSpin
        $newW = 0.0
        $newH = 0.0
        if ($Width -gt 0 -and $Height -gt 0) {
            $newW = [double]$Width; $newH = [double]$Height
        } elseif ($Width -gt 0) {
            $newW = [double]$Width; $newH = [math]::Round($curH * $newW / $curW)
        } elseif ($Height -gt 0) {
            $newH = [double]$Height; $newW = [math]::Round($curW * $newH / $curH)
        } else {
            $sc = $Scale
            if ($sc -le 0) { $sc = 1.0 }
            $newW = [math]::Round($curW * $sc)
            $newH = [math]::Round($curH * $sc)
        }
        if ($newW -lt 1 -or $newH -lt 1) { $newW = $curW; $newH = $curH }
        Set-Spinner $wSpin $newW
        Set-Spinner $hSpin $newH
        Start-Sleep -Milliseconds 150
        $gotW = Read-Spinner $wSpin
        $gotH = Read-Spinner $hSpin
        if ([math]::Abs($gotW - $newW) -gt 0.6 -or [math]::Abs($gotH - $newH) -gt 0.6) {
            # try once more (some Qt spin boxes need focus-out / delayed update)
            Set-Spinner $wSpin $newW
            Set-Spinner $hSpin $newH
            Start-Sleep -Milliseconds 200
        }
    }

    Click-Rect $exportBtn.Current.BoundingRectangle
    $deadline = (Get-Date).AddSeconds(30)
    $ok = $false
    while ((Get-Date) -lt $deadline) {
        $dlgStill = [UgMapNative]::FindWindowExact($pid32, "Export Image")
        if ($dlgStill -eq [IntPtr]::Zero -and (Test-Path -LiteralPath $tmpOut) -and ((Get-Item -LiteralPath $tmpOut).Length -gt 0)) {
            Start-Sleep -Milliseconds 300
            $ok = $true
            break
        }
        Start-Sleep -Milliseconds 250
    }
    if (-not $ok) {
        $still = [UgMapNative]::FindWindowExact($pid32, "Export Image")
        Fail "UGENE did not write the export file ($tmpOut). Dialog open: $($still -ne [IntPtr]::Zero)"
    }

    if (($fmtLower -in @("png", "jpg", "jpeg", "bmp", "tiff", "tif")) -and (-not $NoCrop)) {
        $src = [System.Drawing.Bitmap]::FromFile($tmpOut)
        try {
            $cropped = [UgMapNative]::CropWhite($src, 24)
            try {
                if ($fmtLower -eq "jpg" -or $fmtLower -eq "jpeg") {
                    $cropped.Save($Output, [System.Drawing.Imaging.ImageFormat]::Jpeg)
                } elseif ($fmtLower -eq "bmp") {
                    $cropped.Save($Output, [System.Drawing.Imaging.ImageFormat]::Bmp)
                } elseif ($fmtLower -eq "tiff" -or $fmtLower -eq "tif") {
                    $cropped.Save($Output, [System.Drawing.Imaging.ImageFormat]::Tiff)
                } else {
                    $cropped.Save($Output, [System.Drawing.Imaging.ImageFormat]::Png)
                }
            } finally { $cropped.Dispose() }
        } finally { $src.Dispose() }
        Remove-Item -LiteralPath $tmpOut -Force
    } else {
        if (Test-Path -LiteralPath $Output) { Remove-Item -LiteralPath $Output -Force }
        Move-Item -LiteralPath $tmpOut -Destination $Output -Force
    }

    Write-Output ("UGENE_MAP_OK " + $Output)
} finally {
    if ($proc -ne $null) {
        if (-not $KeepOpen) {
            try {
                if (-not $proc.HasExited) {
                    $proc.CloseMainWindow() | Out-Null
                    if (-not $proc.WaitForExit(2500)) { $proc.Kill() }
                }
            } catch {}
        }
    }
    if (Test-Path -LiteralPath $tmpOut) { Remove-Item -LiteralPath $tmpOut -Force -ErrorAction SilentlyContinue }
}
