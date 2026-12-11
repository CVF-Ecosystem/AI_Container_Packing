param([string]$Seed=(Join-Path $PSScriptRoot 'worker-seed.json'))
$ErrorActionPreference='Stop'
. (Join-Path $PSScriptRoot 'installed-result-window.ps1')
Add-Type -AssemblyName System.Drawing
Add-Type -TypeDefinition @"
using System;
using System.Collections.Generic;
using System.Drawing;
using System.Runtime.InteropServices;
public static class CompactNative {
    [StructLayout(LayoutKind.Sequential)] public struct Rect { public int Left,Top,Right,Bottom; }
    [DllImport("user32.dll")] public static extern uint GetDpiForWindow(IntPtr window);
    [DllImport("user32.dll")] public static extern bool GetClientRect(IntPtr h,out Rect r);
    [DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr h,IntPtr after,int x,int y,int w,int height,uint flags);
    [DllImport("user32.dll",CharSet=CharSet.Unicode)] public static extern IntPtr SendMessage(IntPtr h,uint m,IntPtr wp,string text);
    [DllImport("user32.dll")] public static extern bool PostMessage(IntPtr h,uint m,IntPtr wp,IntPtr lp);
    [DllImport("user32.dll",CharSet=CharSet.Unicode,EntryPoint="SendMessageW")] public static extern IntPtr Edit(IntPtr h,uint m,IntPtr wp,IntPtr lp);
    [DllImport("user32.dll",CharSet=CharSet.Unicode,EntryPoint="SendMessageW")] public static extern IntPtr Read(IntPtr h,uint m,IntPtr wp,System.Text.StringBuilder text);
    public static int CartonPixels(Bitmap image) {
        var faces=new HashSet<int> {Color.CadetBlue.ToArgb(),Color.SteelBlue.ToArgb(),Color.LightSeaGreen.ToArgb()};
        int count=0;
        for (int y=0;y<image.Height;y++)
            for (int x=0;x<image.Width;x++)
                if (faces.Contains(image.GetPixel(x,y).ToArgb())) count++;
        return count;
    }
}
"@ -ReferencedAssemblies System.Drawing.Common,System.Drawing.Primitives,System.Collections
$fixture=Get-Content -Raw -LiteralPath $Seed | ConvertFrom-Json
$shell=New-Object -ComObject WScript.Shell
$automation=[Windows.Automation.AutomationElement]
$scope=[Windows.Automation.TreeScope]::Descendants
$any=[Windows.Automation.Condition]::TrueCondition
$shortcut='Container Lab - Kiem tra RC2'

function Focus-Key([string]$Key) {
    if([ResultInput]::GetForegroundWindow() -ne $proc.MainWindowHandle){throw 'Result lacks foreground focus'}
    [Windows.Forms.SendKeys]::SendWait($Key)
}
function Save-Screen([Windows.Rect]$Bounds,[string]$File) {
    $size=[Drawing.Size]::new([int]$Bounds.Width,[int]$Bounds.Height)
    $bitmap=[Drawing.Bitmap]::new($size.Width,$size.Height)
    $graphics=[Drawing.Graphics]::FromImage($bitmap)
    try {
        $graphics.CopyFromScreen([int]$Bounds.Left,[int]$Bounds.Top,0,0,$size)
        if($File){$bitmap.Save($File,[Drawing.Imaging.ImageFormat]::Png)}
        [CompactNative]::CartonPixels($bitmap)
    } finally { $graphics.Dispose();$bitmap.Dispose() }
}
$cases=[Collections.Generic.List[object]]::new()
foreach($mode in 'compact','wide') {
    $cases.Add((Invoke-InstalledResult $Seed $shortcut {
        [void]$shell.AppActivate($proc.Id)
        WaitFor { [ResultInput]::GetForegroundWindow() -eq $proc.MainWindowHandle } 'foreground exact Start window' | Out-Null
        Start-Sleep -Milliseconds 450
        $dpi=[CompactNative]::GetDpiForWindow($proc.MainWindowHandle)
        $client=[CompactNative+Rect]::new()
        if(![CompactNative]::GetClientRect($proc.MainWindowHandle,[ref]$client)){throw 'Client unreadable'}
        $dip=@([Math]::Round($client.Right*96/$dpi,2),[Math]::Round($client.Bottom*96/$dpi,2))

        $search=Ready ResultSearch
        $bounds=$window.Current.BoundingRectangle
        $screen=Join-Path $PSScriptRoot "worker-$mode-opening.png"
        $pixels=Save-Screen $bounds $screen
        if($pixels -lt 250){throw "Only $pixels visible carton fill pixels in opening $mode view"}
        if($mode -eq 'compact' -and ($dip[1] -lt 430 -or $dip[1] -gt 460)){throw "Wrong compact client height $($dip[1]) DIP"}
        if($mode -eq 'wide' -and ($search.Current.BoundingRectangle.Left-$bounds.Left -lt $client.Right/2)){throw 'Wide opening inspector did not split right'}
        $result=[ordered]@{mode=$mode; dpi=$dpi; client_px=@($client.Right,$client.Bottom); client_dip=$dip;
            launch_to_result_grid_seconds=$selectable; summary=$summary; cartoned_pixels_in_scene=$pixels; screenshot=[IO.Path]::GetFileName($screen);
            playback=(Ready D7Play).Current.Name; source=(Ready D7Notice).Current.Name}
        if((Ready D7Play).Current.IsOffscreen){throw 'Playback offscreen at first open'}
        if($result.source -notmatch [regex]::Escape($fixture.run)){throw 'Wrong saved run'}
        if($mode -eq 'compact') {
            $tab=[Collections.Generic.List[string]]::new()
            (Ready D7Play).SetFocus()
            for($i=0;$i -lt 40 -and $automation::FocusedElement.Current.AutomationId -ne 'ResultSearch';$i++){
                Focus-Key '{TAB}'
                $tab.Add($automation::FocusedElement.Current.AutomationId)
            }
            if($tab -notcontains 'CameraDoor' -or $tab[-1] -ne 'ResultSearch'){throw "Incomplete compact forward path: $tab"}
            $reverse=[Collections.Generic.List[string]]::new()
            for($i=0;$i -lt 30 -and $automation::FocusedElement.Current.AutomationId -ne 'D7Play';$i++){
                Focus-Key '+{TAB}'
                $reverse.Add($automation::FocusedElement.Current.AutomationId)
            }
            if($reverse -notcontains 'CameraDoor' -or $reverse[-1] -ne 'D7Play'){throw "Incomplete compact reverse path: $reverse"}
            $result.forward_tab=$tab
            $result.reverse_tab=$reverse
            $search.GetCurrentPattern([Windows.Automation.ValuePattern]::Pattern).SetValue('STACK-B-002')
            $grid=WaitFor {
                $g=(Ready D7Parts).GetCurrentPattern([Windows.Automation.GridPattern]::Pattern)
                if($g.Current.RowCount -eq 1){$g}
            } 'single stacked carton'
            SelectNode ([Windows.Automation.TreeWalker]::ControlViewWalker.GetParent($grid.GetItem(0,0)))
            $result.detail=WaitFor {
                $detail=(Ready D7Detail).Current.Name
                if($detail -match 'STACK-B-002' -and $detail -match '300 mm' -and $detail -match 'STACK-A-001' -and $detail -match '580 × 430 × 300'){$detail}
            } 'stacked carton support and dimensions'
            Click CameraTop
            $result.projected=WaitFor { $value=(Ready CameraStatus).Current.Name; if($value -match 'X/Y'){$value} } 'top projection'
            Click D7Compare
            Click CompareBack
            if((Ready D7Detail).Current.Name -ne $result.detail -or (Ready D7Notice).Current.Name -ne $result.source){throw 'Comparison return changed selection or source'}
            Click D7Export
            $dialog=WaitFor {
                @($automation::RootElement.FindAll([Windows.Automation.TreeScope]::Children,$any))+@($window.FindAll($scope,$any)) |
                    Where-Object {$_.Current.ProcessId -eq $proc.Id -and $_.Current.ClassName -eq '#32770'} | Select-Object -First 1
            } 'export native dialog'
            $file=Join-Path $PSScriptRoot ("worker-20DC-{0}.xlsx" -f [Guid]::NewGuid().ToString('N').Substring(0,8))
            $edit=$dialog.FindAll($scope,$any) | Where-Object {$_.Current.ClassName -eq 'Edit' -and $_.Current.AutomationId -in @('1001','1148')} | Select-Object -First 1
            if(!$edit){throw 'Native filename field missing'}
            $handle=[IntPtr]$edit.Current.NativeWindowHandle
            [void][CompactNative]::SendMessage($handle,0xC,[IntPtr]::Zero,'')
            foreach($character in $file.ToCharArray()){
                [void][CompactNative]::Edit($handle,0x102,[IntPtr][int]$character,[IntPtr]::Zero)
            }
            $entered=[Text.StringBuilder]::new(1024)
            [void][CompactNative]::Read($handle,0xD,[IntPtr]$entered.Capacity,$entered)
            if($entered.ToString() -cne $file){throw 'Native dialog contains the wrong filename'}
            $submit=$dialog.FindAll($scope,$any) | Where-Object {$_.Current.AutomationId -eq '1' -and $_.Current.ClassName -eq 'Button'} | Select-Object -First 1
            if(!$submit -or ![CompactNative]::PostMessage([IntPtr]$submit.Current.NativeWindowHandle,0xF5,[IntPtr]::Zero,[IntPtr]::Zero)){throw 'Native save could not be submitted'}
            WaitFor { Test-Path -LiteralPath $file } 'native workbook' | Out-Null
            $result.workbook=[IO.Path]::GetFileName($file)
            $result.workbook_sha256=(Get-FileHash -LiteralPath $file).Hash.ToLowerInvariant()

        }
        $result
    } {
        $pattern=$window.GetCurrentPattern([Windows.Automation.WindowPattern]::Pattern)
        if($mode -eq 'compact'){
            $pattern.SetWindowVisualState([Windows.Automation.WindowVisualState]::Normal)
            $dpi=[CompactNative]::GetDpiForWindow($proc.MainWindowHandle)
            $width=[int](905*$dpi/96)
            $height=[int](485*$dpi/96)
            if(![CompactNative]::SetWindowPos($proc.MainWindowHandle,[IntPtr]::Zero,40,40,$width,$height,0x14)){throw 'Native resize failed'}
            WaitFor { [Math]::Abs($window.Current.BoundingRectangle.Width-$width) -le 24 } 'compact set before opening results' | Out-Null
        } else {
            $pattern.SetWindowVisualState([Windows.Automation.WindowVisualState]::Maximized)
            WaitFor { $pattern.Current.WindowVisualState -eq [Windows.Automation.WindowVisualState]::Maximized } 'maximized before opening results' | Out-Null
        }
    }))
}
[ordered]@{app_sha256=$fixture.app_sha256; test_library=$fixture.library; run=$fixture.run; cases=$cases} |
    ConvertTo-Json -Depth 8 | Set-Content -LiteralPath (Join-Path $PSScriptRoot 'worker-display.json') -Encoding utf8NoBOM
