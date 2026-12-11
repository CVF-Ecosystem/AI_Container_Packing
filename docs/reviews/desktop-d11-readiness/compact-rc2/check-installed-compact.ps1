param(
    [Parameter(Mandatory)][string]$Seed,
    [Parameter(Mandatory)][string]$Shortcut
)

$ErrorActionPreference='Stop'
. (Join-Path $PSScriptRoot 'installed-result-window.ps1')
Add-Type -AssemblyName System.Drawing
Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
public static class CompactDisplay {
    [StructLayout(LayoutKind.Sequential)] public struct Rect { public int Left, Top, Right, Bottom; }
    [StructLayout(LayoutKind.Sequential)] private struct Contrast { public uint Size, Flags; public IntPtr Scheme; }
    [DllImport("user32.dll")] public static extern uint GetDpiForWindow(IntPtr window);
    [DllImport("user32.dll")] public static extern bool GetClientRect(IntPtr window,out Rect rect);
    [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr window,out Rect rect);
    [DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr window,IntPtr after,int x,int y,int w,int h,uint flags);
    [DllImport("user32.dll",EntryPoint="SystemParametersInfoW",CharSet=CharSet.Unicode)]
    private static extern bool SystemParametersInfo(uint action,uint value,ref Contrast data,uint flags);
    public static uint ReadContrast(out string theme) {
        var data=new Contrast { Size=(uint)Marshal.SizeOf(typeof(Contrast)) };
        if(!SystemParametersInfo(0x42,data.Size,ref data,0)) throw new InvalidOperationException("Cannot read Windows contrast");
        theme=data.Scheme==IntPtr.Zero ? "" : Marshal.PtrToStringUni(data.Scheme);
        return data.Flags;
    }
    public static void WriteContrast(uint flags,string theme) {
        var data=new Contrast { Size=(uint)Marshal.SizeOf(typeof(Contrast)), Flags=flags, Scheme=Marshal.StringToHGlobalUni(theme) };
        try {
            if(!SystemParametersInfo(0x43,data.Size,ref data,2)) throw new InvalidOperationException("Cannot change Windows contrast");
        } finally { Marshal.FreeHGlobal(data.Scheme); }
    }
}
'@
$uia=[Windows.Automation.AutomationElement]
$desc=[Windows.Automation.TreeScope]::Descendants
$children=[Windows.Automation.TreeScope]::Children
$all=[Windows.Automation.Condition]::TrueCondition
$shell=New-Object -ComObject WScript.Shell
$fixture=Get-Content -LiteralPath $Seed -Raw|ConvertFrom-Json

function Wait-For([scriptblock]$Probe,[string]$Label) {
    $deadline=[DateTime]::UtcNow.AddSeconds(13)
    do {
        $answer=& $Probe
        if($answer){return $answer}
        Start-Sleep -Milliseconds 75
    } while([DateTime]::UtcNow -lt $deadline)
    throw "Timed out: $Label"
}
function Find-Node($Root,[string]$Id) {
    $byId=[Windows.Automation.PropertyCondition]::new($uia::AutomationIdProperty,$Id)
    $Root.FindFirst($desc,$byId)
}
function Read-Scale($Control) {
    $items=$Control.GetCurrentPattern([Windows.Automation.SelectionPattern]::Pattern).Current.GetSelection()
    ($items|Select-Object -First 1).Current.Name
}
function Use-DisplayScale([int]$Percent=0) {
    $previous=Get-Process SystemSettings -ErrorAction SilentlyContinue|Where-Object MainWindowHandle -ne 0
    Start-Process 'ms-settings:display'
    $id='SystemSettings_Display_Scaling_ItemSizeOverride_ComboBox'
    $settings=Wait-For {
        $uia::RootElement.FindAll($children,$all)|Where-Object {Find-Node $_ $id}|Select-Object -First 1
    } 'Windows Display settings'
    try {
        $control=Find-Node $settings $id
        if($Percent -and (Read-Scale $control) -notmatch "^$Percent%"){
            $control.GetCurrentPattern([Windows.Automation.ExpandCollapsePattern]::Pattern).Expand()
            $setting=Wait-For {
                $control.FindAll($desc,$all)|Where-Object {$_.Current.ClassName -eq 'ComboBoxItem' -and $_.Current.Name -match "^$Percent%"}|Select-Object -First 1
            } "$Percent% system scale option"
            $setting.GetCurrentPattern([Windows.Automation.SelectionItemPattern]::Pattern).Select()
            Wait-For {(Read-Scale $control) -match "^$Percent%"} "$Percent% system scale" | Out-Null
        }
        Read-Scale $control
    } finally {
        if(!$previous){
            $closing=$null
            if($settings.TryGetCurrentPattern([Windows.Automation.WindowPattern]::Pattern,[ref]$closing)){$closing.Close()}
        }
    }
}
function Read-NativeSize($Handle) {
    $client=[CompactDisplay+Rect]::new()
    $outer=[CompactDisplay+Rect]::new()
    if(![CompactDisplay]::GetClientRect($Handle,[ref]$client) -or ![CompactDisplay]::GetWindowRect($Handle,[ref]$outer)){throw 'Cannot read Windows client or outer bounds'}
    $dpi=[CompactDisplay]::GetDpiForWindow($Handle)
    [ordered]@{dpi=$dpi;client_px=@($client.Right,$client.Bottom);
        client_dip=@([Math]::Round(96*$client.Right/$dpi,2),[Math]::Round(96*$client.Bottom/$dpi,2));
        outer=@($outer.Left,$outer.Top,$outer.Right,$outer.Bottom)}
}
function Window-Mode($Profile) {
    $handle=$proc.MainWindowHandle
    $state=$window.GetCurrentPattern([Windows.Automation.WindowPattern]::Pattern)
    if($Profile.Width -eq 0){
        $state.SetWindowVisualState([Windows.Automation.WindowVisualState]::Maximized)
        Wait-For {$state.Current.WindowVisualState -eq 'Maximized'} 'maximized before result open'|Out-Null
    } else {
        $state.SetWindowVisualState([Windows.Automation.WindowVisualState]::Normal)
        $old=Read-NativeSize $handle
        $extraW=$old.outer[2]-$old.outer[0]-$old.client_px[0]
        $extraH=$old.outer[3]-$old.outer[1]-$old.client_px[1]
        if(![CompactDisplay]::SetWindowPos($handle,[IntPtr]::Zero,48,50,$Profile.Width+$extraW,$Profile.Height+$extraH,0x14)){
            throw 'Cannot apply requested native compact bounds'
        }
        Wait-For {
            $actual=Read-NativeSize $handle
            [Math]::Abs($actual.client_px[0]-$Profile.Width) -le 2 -and [Math]::Abs($actual.client_px[1]-$Profile.Height) -le 2
        } 'real preset client bounds before result open'|Out-Null
    }
    $size=Read-NativeSize $handle
    if($size.dpi -ne $Profile.Scale*0.96){throw "Actual DPI $($size.dpi) differs from target"}
    $size.state=$state.Current.WindowVisualState.ToString()
    $screen=[Windows.Forms.Screen]::PrimaryScreen
    $size.display_px=@($screen.Bounds.Width,$screen.Bounds.Height)
    $size.work_area_px=@($screen.WorkingArea.Width,$screen.WorkingArea.Height)
    return $size
}
function Capture-Window([string]$Name) {
    [void]$shell.AppActivate($proc.Id)
    if([ResultInput]::GetForegroundWindow() -ne $proc.MainWindowHandle){throw 'Exact result lost foreground'}
    Start-Sleep -Milliseconds 350
    $b=$window.Current.BoundingRectangle
    $work=[Windows.Forms.Screen]::PrimaryScreen.WorkingArea
    $x=[Math]::Max($work.Left,[int]$b.Left); $y=[Math]::Max($work.Top,[int]$b.Top)
    $size=[Drawing.Size]::new([Math]::Min($work.Right,[int]$b.Right)-$x,[Math]::Min($work.Bottom,[int]$b.Bottom)-$y)
    $bitmap=[Drawing.Bitmap]::new($size.Width,$size.Height)
    $graphics=[Drawing.Graphics]::FromImage($bitmap)
    try {
        $graphics.CopyFromScreen($x,$y,0,0,$size)
        $file="$Name.png"
        $bitmap.Save((Join-Path $PSScriptRoot $file),[Drawing.Imaging.ImageFormat]::Png)
        $colors=@([Drawing.Color]::CadetBlue.ToArgb(),[Drawing.Color]::SteelBlue.ToArgb(),[Drawing.Color]::LightSeaGreen.ToArgb())
        $cargo=0
        for($row=140;$row -lt $size.Height-2;$row+=5){
            for($column=12;$column -lt $size.Width-12;$column+=5){
                if($bitmap.GetPixel($column,$row).ToArgb() -in $colors){$cargo++}
            }
        }
        [ordered]@{image=$file;bitmap_px=@($size.Width,$size.Height);sampled_standard_cargo_pixels=$cargo}
    } finally { $graphics.Dispose();$bitmap.Dispose() }
}
function Key($Control,[string]$Stroke) {
    [void]$shell.AppActivate($proc.Id)
    if([ResultInput]::GetForegroundWindow() -ne $proc.MainWindowHandle){throw 'Exact result lacks foreground input focus'}
    if($Control){$Control.SetFocus()}
    [Windows.Forms.SendKeys]::SendWait($Stroke)
}
function Focus-Contains([string]$Id) {
    $node=$uia::FocusedElement
    $walker=[Windows.Automation.TreeWalker]::RawViewWalker
    while($node){
        if($node.Current.AutomationId -eq $Id){return $true}
        $node=$walker.GetParent($node)
    }
    return $false
}
function Result-ScrollPosition($Child) {
    $node=$Child
    $walker=[Windows.Automation.TreeWalker]::RawViewWalker
    while($node){
        $scroll=$null
        if($node.Current.ClassName -eq 'ScrollViewer' -and
           $node.TryGetCurrentPattern([Windows.Automation.ScrollPattern]::Pattern,[ref]$scroll)){
            return $scroll.Current.VerticalScrollPercent
        }
        $node=$walker.GetParent($node)
    }
    throw 'Result scroll container is not observable'
}
function Check-Profile($Profile) {
    $measured=@{}
    Invoke-InstalledResult -Seed $Seed -Shortcut $Shortcut -BeforeOpen {
        $measured.before=Window-Mode $Profile
    } -Probe {
        $preOpen=$measured.before
        $source=(Ready D7Notice).Current.Name
        if($source -notmatch [regex]::Escape($fixture.run)){throw 'Result does not use the archived run'}
        $original=(Capture-Window "$($Profile.Id)-first-open")
        $afterOpen=Read-NativeSize $proc.MainWindowHandle
        if(($preOpen.client_px -join ',') -ne ($afterOpen.client_px -join ',') -or $preOpen.dpi -ne $afterOpen.dpi){throw 'Result opened at changed bounds or DPI'}
        if(!$Profile.Contrast -and $original.sampled_standard_cargo_pixels -lt 15){throw 'No meaningful cargo pixels in unscrolled first viewport'}
        $result=[ordered]@{id=$Profile.Id;before_open=$preOpen;after_open=$afterOpen;summary=$summary;source=$source;first_open=$original}
        $search=Ready ResultSearch
        $result.first_scroll_percent=Result-ScrollPosition $search
        if($Profile.Width -and $result.first_scroll_percent -ne 0){throw 'The compact result opened at a nonzero scroll position'}
        $result.first_view_controls=@('D7Back','D7Compare','D7Export','D7Play','D7Next')|ForEach-Object {
            $control=Ready $_
            if($control.Current.IsOffscreen){throw "Primary first-open control $_ is outside the viewport"}
            [ordered]@{id=$_;name=$control.Current.Name;on_screen=$true}
        }
        $warning=$window.FindAll($desc,$all)|Where-Object {$_.Current.Name -match 'đường đưa hàng chưa được kiểm tra'}|Select-Object -First 1
        if(!$warning -or $warning.Current.IsOffscreen){throw 'Playback warning is absent from the first viewport'}
        $result.first_view_warning=$warning.Current.Name
        Key (Ready D7Back) '{TAB}'
        if(!(Focus-Contains D7Compare)){throw 'Tab did not reach Compare from Back'}
        Key $null '{TAB}'
        if(!(Focus-Contains D7Export)){throw 'Tab did not reach export'}
        Key (Ready D7Previous) '{ENTER}'
        $result.previous_step=Wait-For {$value=(Ready D7Progress).Current.Name;if($value -match '^Bước 4/5'){$value}} 'keyboard previous replay step'
        Key (Ready D7Next) '{ENTER}'
        $result.next_step=Wait-For {$value=(Ready D7Progress).Current.Name;if($value -match '^Bước 5/5'){$value}} 'keyboard next replay step'
        $result.search_px=$search.Current.BoundingRectangle.X-$afterOpen.outer[0]
        $result.layout=if($result.search_px -gt $afterOpen.client_px[0]*0.5){'split'}else{'stacked'}
        if(($Profile.Width -eq 0) -ne ($result.layout -eq 'split')){throw 'Wide and compact result layouts did not differ'}
        Key $search '{TAB}'
        if(!(Focus-Contains ResultFilter)){throw 'Keyboard did not reach the filter from search'}
        Key $null '{TAB}'
        if(!(Focus-Contains D7Parts)){throw 'Keyboard did not reach the cargo grid'}
        $search.GetCurrentPattern([Windows.Automation.ValuePattern]::Pattern).SetValue('STACK-B-002')
        $rows=(Ready D7Parts).GetCurrentPattern([Windows.Automation.GridPattern]::Pattern)
        Wait-For {$rows.Current.RowCount -eq 1} 'single selected UID search'|Out-Null
        $cell=$rows.GetItem(0,0)
        if($cell.Current.Name -ne 'STACK-B-002'){throw 'Unexpected grid UID'}
        [Windows.Automation.TreeWalker]::ControlViewWalker.GetParent($cell).GetCurrentPattern([Windows.Automation.SelectionItemPattern]::Pattern).Select()
        $result.detail=Wait-For {$value=(Ready D7Detail).Current.Name;if($value -match 'STACK-B-002.*' -and $value -match '300 mm' -and $value -match 'STACK-A-001' -and $value -match 'Khối lượng: 12' -and $value -match 'Hướng: XYZ'){$value}} 'archived stack geometry'
        Key (Ready CameraDoor) '{TAB}'
        if(!(Focus-Contains CameraTop)){throw 'Keyboard did not reach secondary top camera from door camera'}
        Key $null '{ENTER}'
        $result.projection=Wait-For {$value=(Ready CameraStatus).Current.Name;if($value -match 'X/Y'){$value}} 'keyboard-activated top projection'
        $result.projected=Capture-Window "$($Profile.Id)-projection"
        Click D7Compare
        $result.compare_source=Wait-For {$value=(Ready CompareSummaryA).Current.Name;if($value -match [regex]::Escape($fixture.run)){$value}} 'comparison side A exact run'
        $result.comparison=Capture-Window "$($Profile.Id)-comparison"
        Click CompareBack
        Wait-For {Focus-Contains D7Compare} 'focus return from comparison'|Out-Null
        if((Ready D7Detail).Current.Name -ne $result.detail){throw 'Comparison return changed selected carton'}
        $result.focus_restored='D7Compare'
        return $result
    }
}

$previous=[ResultInput]::SetThreadDpiAwarenessContext([IntPtr](-4))
$priorLibrary=$env:CONTAINER_LAB_TEST_LIBRARY_ID
$originalTheme=''
$record=[ordered]@{app_sha256=$fixture.app_sha256;shortcut=$Shortcut;fixture=$fixture.run;library=$fixture.library;profiles=@()}
try {
    $env:CONTAINER_LAB_TEST_LIBRARY_ID=$fixture.library
    $originalScale=Use-DisplayScale
    if($originalScale -notmatch '^(\d+)%'){throw 'Current scale is not a standard restorable option'}
    $restoreScale=[int]$Matches[1]
    $restoreContrast=[CompactDisplay]::ReadContrast([ref]$originalTheme)
    $screen=[Windows.Forms.Screen]::PrimaryScreen
    $record.original=[ordered]@{scale=$originalScale;display_px=@($screen.Bounds.Width,$screen.Bounds.Height);contrast_flags=$restoreContrast;contrast_theme=$originalTheme}
    foreach($profile in @(
        @{Id='compact-120dpi';Scale=125;Width=1113;Height=559;Contrast=$false},
        @{Id='compact-144dpi';Scale=150;Width=1366;Height=662;Contrast=$false},
        @{Id='wide-120dpi';Scale=125;Width=0;Height=0;Contrast=$false},
        @{Id='contrast-compact-120dpi';Scale=125;Width=1113;Height=559;Contrast=$true}
    )){
        Write-Output "Checking $($profile.Id)"
        try {
            $scale=Use-DisplayScale $profile.Scale
            $theme=''
            $flags=[CompactDisplay]::ReadContrast([ref]$theme)
            $wanted=if($profile.Contrast){$restoreContrast -bor 1}else{$restoreContrast -band 0xFFFFFFFE}
            if($flags -ne $wanted){[CompactDisplay]::WriteContrast($wanted,$originalTheme)}
            Start-Sleep -Milliseconds 600
            $theme=''
            $actualContrast=([CompactDisplay]::ReadContrast([ref]$theme) -band 1) -ne 0
            if($actualContrast -ne $profile.Contrast){throw 'Windows contrast flag differs from that requested'}
            $result=Check-Profile $profile
            $result.system_scale=$scale
            $result.high_contrast=$actualContrast
            $result.status='PASS'
            $record.profiles+=,$result
        } catch {
            Write-Output $_.Exception.Message
            $record.profiles+=,[ordered]@{id=$profile.Id;status='OPEN';reason=$_.Exception.Message}
        }
    }
} finally {
    $restoreFailures=@()
    if($record.original){
        try {
            $theme=''
            $flags=[CompactDisplay]::ReadContrast([ref]$theme)
            if($flags -ne $restoreContrast -or $theme -cne $originalTheme){[CompactDisplay]::WriteContrast($restoreContrast,$originalTheme)}
            $theme=''
            $flags=[CompactDisplay]::ReadContrast([ref]$theme)
            $record.restored_contrast=@($flags,$theme)
            if($flags -ne $restoreContrast -or $theme -cne $originalTheme){throw 'Windows contrast readback differs from prior state'}
        } catch {$restoreFailures+= $_.Exception.Message}
        try {
            $record.restored_scale=Use-DisplayScale $restoreScale
            if($record.restored_scale -cne $originalScale){throw 'Windows scale readback differs from prior selection'}
        } catch {$restoreFailures+= $_.Exception.Message}
    }
    $record.restore_failures=$restoreFailures
    ConvertTo-Json $record -Depth 10|Set-Content -LiteralPath (Join-Path $PSScriptRoot 'installed-native.json') -Encoding utf8NoBOM
    if($previous -ne [IntPtr]::Zero){[void][ResultInput]::SetThreadDpiAwarenessContext($previous)}
    $env:CONTAINER_LAB_TEST_LIBRARY_ID=$priorLibrary
}
if($record.restore_failures.Count -or @($record.profiles|Where-Object status -ne 'PASS').Count){exit 2}
