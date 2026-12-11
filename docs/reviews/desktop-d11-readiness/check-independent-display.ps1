param(
    [Parameter(Mandatory)][string]$Seed,
    [string]$Shortcut='Container Lab - Kiem tra',
    [switch]$Small150Retry,
    [switch]$Window150,
    [switch]$WorkArea150
)

$ErrorActionPreference='Stop'
. (Join-Path $PSScriptRoot '../desktop-d10-comparison/installed-result-window.ps1')
Add-Type -AssemblyName System.Drawing

Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
public static class ReviewDisplay {
    [StructLayout(LayoutKind.Sequential, CharSet=CharSet.Unicode)] public struct Mode {
        [MarshalAs(UnmanagedType.ByValTStr, SizeConst=32)] public string device;
        public short spec,driver,size,extra;
        public int fields,x,y,orientation,fixedOutput;
        public short color,duplex,resolution,tt,collate;
        [MarshalAs(UnmanagedType.ByValTStr, SizeConst=32)] public string form;
        public short logPixels;
        public int bits,width,height,flags,frequency,icmMethod,icmIntent,media,dither,reserved1,reserved2,panningWidth,panningHeight;
    }
    [StructLayout(LayoutKind.Sequential)] public struct Rect { public int Left,Top,Right,Bottom; }
    [StructLayout(LayoutKind.Sequential)] public struct Contrast { public uint Size,Flags; public IntPtr Scheme; }
    [DllImport("user32.dll", CharSet=CharSet.Unicode)] private static extern bool EnumDisplaySettings(string device,int index,ref Mode mode);
    [DllImport("user32.dll", CharSet=CharSet.Unicode)] private static extern int ChangeDisplaySettings(ref Mode mode,uint flags);
    [DllImport("user32.dll")] public static extern uint GetDpiForWindow(IntPtr window);
    [DllImport("user32.dll")] public static extern bool GetClientRect(IntPtr h,out Rect r);
    [DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr window,IntPtr after,int x,int y,int w,int h,uint flags);
    [DllImport("user32.dll", CharSet=CharSet.Unicode, EntryPoint="SystemParametersInfoW")] private static extern bool SetWork(uint action,uint argument,ref Rect area,uint flags);
    [DllImport("user32.dll", CharSet=CharSet.Unicode, EntryPoint="SystemParametersInfoW")] private static extern bool ContrastInfo(uint action,uint argument,ref Contrast contrast,uint flags);
    public static Mode Read(int index) {
        var result = new Mode(); result.size=(short)Marshal.SizeOf(typeof(Mode));
        if(!EnumDisplaySettings(null,index,ref result)) return new Mode();
        return result;
    }
    public static Mode Find(int width,int height,int frequency) {
        for(int i=0;;i++) {
            var mode=Read(i); if(mode.size==0) throw new Exception("Display mode is not supported");
            if(mode.bits==32 && mode.width==width && mode.height==height && mode.frequency==frequency) return mode;
        }
    }
    public static void Change(Mode mode) {
        int test=ChangeDisplaySettings(ref mode,2);
        if(test!=0) throw new Exception("Display mode failed CDS_TEST: "+test);
        int result=ChangeDisplaySettings(ref mode,0);
        if(result!=0) throw new Exception("Temporary display mode failed: "+result);
    }
    public static Rect WorkArea() {
        Rect area=new Rect();
        if(!SetWork(0x30,0,ref area,0)) throw new Exception("Cannot read system work area");
        return area;
    }
    public static void UseWorkArea(Rect area) {
        if(!SetWork(0x2f,0,ref area,2)) throw new Exception("Cannot set temporary work area");
    }
    public static Contrast GetContrast() {
        Contrast status=new Contrast();status.Size=(uint)Marshal.SizeOf(typeof(Contrast));
        if(!ContrastInfo(0x42,status.Size,ref status,0)) throw new Exception("Cannot read high contrast");
        return status;
    }
    public static string GetScheme() {
        var status = GetContrast();
        return status.Scheme == IntPtr.Zero ? "" : Marshal.PtrToStringUni(status.Scheme);
    }
    public static void SetContrast(uint flags,string scheme) {
        Contrast status=new Contrast();status.Size=(uint)Marshal.SizeOf(typeof(Contrast));
        var allocated=Marshal.StringToHGlobalUni(scheme);
        status.Flags=flags; status.Scheme=allocated;
        try { if(!ContrastInfo(0x43,status.Size,ref status,2)) throw new Exception("Temporary high contrast change failed"); }
        finally { if(allocated!=IntPtr.Zero) Marshal.FreeHGlobal(allocated); }
    }
}
'@

$evidenceDirectory=Split-Path -Parent (Resolve-Path -LiteralPath $Seed)
$reviewSeed=Get-Content -Raw -LiteralPath $Seed|ConvertFrom-Json
$settingsId='SystemSettings_Display_Scaling_ItemSizeOverride_ComboBox'
$shell=New-Object -ComObject WScript.Shell
$auto=[Windows.Automation.AutomationElement]
$allNodes=[Windows.Automation.Condition]::TrueCondition
$treeTop=[Windows.Automation.TreeScope]::Children
$treeDesc=[Windows.Automation.TreeScope]::Descendants
$oldContext=[ResultInput]::SetThreadDpiAwarenessContext([IntPtr](-4))

function Wait-Until([scriptblock]$Read,[string]$Label,[int]$Seconds=8) {
    $deadline=[DateTime]::UtcNow.AddSeconds($Seconds)
    do { $value=& $Read; if($value){return $value}; Start-Sleep -Milliseconds 100 } while([DateTime]::UtcNow -lt $deadline)
    throw "Timed out: $Label"
}
function With-Scale([scriptblock]$Use) {
    $existing=Get-Process SystemSettings -ErrorAction SilentlyContinue|Where-Object MainWindowHandle -ne 0
    Start-Process 'ms-settings:display'
    $filter=[Windows.Automation.PropertyCondition]::new($auto::AutomationIdProperty,$settingsId)
    $settings=Wait-Until {
        $auto::RootElement.FindAll($treeTop,$allNodes)|Where-Object {
            $_.Current.Name -in @('Settings','Cài đặt') -and $_.FindFirst($treeDesc,$filter)
        }|Select-Object -First 1
    } 'Windows display scale control'
    try { & $Use ($settings.FindFirst($treeDesc,$filter)) }
    finally {
        if(!$existing) {
            $pattern=$null
            if($settings.TryGetCurrentPattern([Windows.Automation.WindowPattern]::Pattern,[ref]$pattern)){
                $settingsHandle=$settings.Current.NativeWindowHandle
                $pattern.Close()
                Wait-Until {
                    !($auto::RootElement.FindAll($treeTop,$allNodes)|Where-Object {$_.Current.NativeWindowHandle -eq $settingsHandle})
                } 'Windows Settings window closed'|Out-Null
            }
        }
    }
}
function Selected-Scale($Control) {
    $selection=$Control.GetCurrentPattern([Windows.Automation.SelectionPattern]::Pattern)
    ($selection.Current.GetSelection()|Select-Object -First 1).Current.Name
}
function Set-Scale([int]$Value) {
    With-Scale {
        param($Control)
        if((Selected-Scale $Control) -match "^$Value%"){return}
        $expansion=$Control.GetCurrentPattern([Windows.Automation.ExpandCollapsePattern]::Pattern)
        $expansion.Expand()
        $item=Wait-Until {
            $Control.FindAll($treeDesc,$allNodes)|Where-Object {$_.Current.Name -match "^$Value%" -and $_.Current.ClassName -eq 'ComboBoxItem'}|Select-Object -First 1
        } "actual Windows scale option $Value%"
        $item.GetCurrentPattern([Windows.Automation.SelectionItemPattern]::Pattern).Select()
        Wait-Until {(Selected-Scale $Control) -match "^$Value%"} "configured Windows scale $Value%"|Out-Null
    }
}
function Format-Display($Mode) {
    [ordered]@{width=$Mode.width;height=$Mode.height;frequency=$Mode.frequency;bits=$Mode.bits}
}
function Focus-Key($Control,[string]$Key) {
    [void]$shell.AppActivate($proc.Id)
    if([ResultInput]::GetForegroundWindow() -ne $proc.MainWindowHandle){throw 'Exact result window lacks foreground keyboard focus'}
    if($Control){$Control.SetFocus()}
    [Windows.Forms.SendKeys]::SendWait($Key)
}
function Focused-Within([string]$Id) {
    $node=$auto::FocusedElement
    $walker=[Windows.Automation.TreeWalker]::RawViewWalker
    while($node){
        if($node.Current.AutomationId -eq $Id){return $true}
        $node=$walker.GetParent($node)
    }
    return $false
}
function Scroll-ResultBody($Child,[double]$Percent) {
    $node=$Child
    $walker=[Windows.Automation.TreeWalker]::RawViewWalker
    while($node){
        if($node.Current.ClassName -eq 'ScrollViewer'){
            $scroll=$null
            if($node.TryGetCurrentPattern([Windows.Automation.ScrollPattern]::Pattern,[ref]$scroll) -and $scroll.Current.VerticallyScrollable){
                $scroll.SetScrollPercent([Windows.Automation.ScrollPattern]::NoScroll,$Percent)
                return $true
            }
        }
        $node=$walker.GetParent($node)
    }
    return $false
}
function Choose-ListRow([string]$UID) {
    $list=(Ready D7Parts).GetCurrentPattern([Windows.Automation.GridPattern]::Pattern)
    for($i=0;$i -lt $list.Current.RowCount;$i++) {
        $cell=$list.GetItem($i,0)
        if($cell.Current.Name -ne $UID){continue}
        SelectNode ([Windows.Automation.TreeWalker]::ControlViewWalker.GetParent($cell))
        return
    }
    throw "Expected result row missing for $UID"
}
function Save-CaseImage([string]$Case) {
    [void]$shell.AppActivate($proc.Id)
    if([ResultInput]::GetForegroundWindow() -ne $proc.MainWindowHandle){throw 'Exact result window not foreground for capture'}
    Start-Sleep -Milliseconds 350
    $area=[ReviewDisplay]::WorkArea()
    $rectangle=$window.Current.BoundingRectangle
    $left=[Math]::Max($area.Left,[int]$rectangle.Left)
    $top=[Math]::Max($area.Top,[int]$rectangle.Top)
    $size=[Drawing.Size]::new([Math]::Min($area.Right,[int]$rectangle.Right)-$left,[Math]::Min($area.Bottom,[int]$rectangle.Bottom)-$top)
    $bitmap=[Drawing.Bitmap]::new($size.Width,$size.Height)
    $graphics=[Drawing.Graphics]::FromImage($bitmap)
    try {
        $graphics.CopyFromScreen($left,$top,0,0,$size)
        $file="matrix-$Case.png"
        $bitmap.Save((Join-Path $evidenceDirectory $file),[Drawing.Imaging.ImageFormat]::Png)
        return $file
    } finally { $graphics.Dispose();$bitmap.Dispose() }
}
function Observe-Display([int]$Width,[int]$Height,[int]$Percent,[bool]$Contrast,[bool]$Compact) {
    $rowName='{0}x{1}-{2}' -f $Width,$Height,$Percent
    if($Window150){$rowName='window-1366x768-150'}
    if($WorkArea150){$rowName='workarea-1366x768-150'}
    if($Contrast){$rowName+='-contrast'}
    if($Compact){$rowName+='-compact'}
    $expectedDpi=96*$Percent/100
    $setup=[ReviewDisplay]::Read(-1)
    if($setup.width -ne $Width -or $setup.height -ne $Height){throw 'Operating system display mode differs from requested physical mode'}
    Invoke-InstalledResult $Seed $Shortcut {
        $windowPattern=$window.GetCurrentPattern([Windows.Automation.WindowPattern]::Pattern)
        if($Window150){
            # Match the maximized client. Measure the current taskbar and title bar at 144 DPI.
            $windowPattern.SetWindowVisualState([Windows.Automation.WindowVisualState]::Maximized)
            $full=Wait-Until {
                $r=[ReviewDisplay+Rect]::new()
                if([ReviewDisplay]::GetClientRect($proc.MainWindowHandle,[ref]$r) -and $r.Right -eq $Width){$r}
            } 'maximized reference client'
            $targetClientHeight=768-($Height-$full.Bottom)
            $windowPattern.SetWindowVisualState([Windows.Automation.WindowVisualState]::Normal)
            $normal=Wait-Until {$r=$window.Current.BoundingRectangle; if($r.Width -lt $Width){$r}} 'restored window frame'
            $client=[ReviewDisplay+Rect]::new()
            if(![ReviewDisplay]::GetClientRect($proc.MainWindowHandle,[ref]$client)){throw 'Cannot measure restored client'}
            $w=1366+$normal.Width-$client.Right
            $h=$targetClientHeight+$normal.Height-$client.Bottom
            if(![ReviewDisplay]::SetWindowPos($proc.MainWindowHandle,[IntPtr]::Zero,40,40,$w,$h,0x14)){throw 'Window resize failed'}
            Wait-Until {
                $r=[ReviewDisplay+Rect]::new()
                [ReviewDisplay]::GetClientRect($proc.MainWindowHandle,[ref]$r) -and $r.Right -eq 1366 -and $r.Bottom -eq $targetClientHeight
            } 'exact equivalent client pixels'|Out-Null
        } elseif($Compact){
            $windowPattern.SetWindowVisualState([Windows.Automation.WindowVisualState]::Normal)
            $targetWidth=[int](905*$expectedDpi/96)
            $targetHeight=[int](485*$expectedDpi/96)
            if(![ReviewDisplay]::SetWindowPos($proc.MainWindowHandle,[IntPtr]::Zero,40,40,$targetWidth,$targetHeight,0x14)){
                throw 'Cannot request compact genuine foreground window'
            }
            Wait-Until { $rect=$window.Current.BoundingRectangle; [Math]::Abs($rect.Width-$targetWidth) -le 24 } 'compact foreground width'|Out-Null
        } else {
            $windowPattern.SetWindowVisualState([Windows.Automation.WindowVisualState]::Maximized)
            $maximizeWidth=if($WorkArea150){1366}else{$Width}
            Wait-Until { $rect=$window.Current.BoundingRectangle; $rect.Width -ge ($maximizeWidth-20) } 'app maximized in actual work area'|Out-Null
        }
        $dpi=[ReviewDisplay]::GetDpiForWindow($proc.MainWindowHandle)
        if($dpi -ne $expectedDpi){throw "Actual window DPI $dpi differs from $expectedDpi; no sign-out will be performed"}
        $area=[ReviewDisplay]::WorkArea()
        $client=[ReviewDisplay+Rect]::new()
        if(![ReviewDisplay]::GetClientRect($proc.MainWindowHandle,[ref]$client)){throw 'Client area unreadable'}
        $case=[ordered]@{id=$rowName;physical_screen=(Format-Display $setup);dpi=$dpi;
             work_area_px=@(($area.Right-$area.Left),($area.Bottom-$area.Top));
             client_px=@($client.Right,$client.Bottom);
             client_dip=@([Math]::Round($client.Right*96/$dpi,2),[Math]::Round($client.Bottom*96/$dpi,2));
             non_client_height_px=[Math]::Round($window.Current.BoundingRectangle.Height-$client.Bottom,1);
             window_visual_state=$windowPattern.Current.WindowVisualState.ToString();
             contrast_enabled=([ReviewDisplay]::GetContrast().Flags -band 1) -ne 0}
        if($case.contrast_enabled -ne $Contrast){throw 'System high-contrast flag does not match this case'}
        if($WorkArea150 -and ($case.work_area_px[0] -ne 1366 -or $case.work_area_px[1] -ne $reducedArea.Bottom -or $client.Right -ne 1366 -or $client.Bottom -ne 662)){
            throw "Requested work area 1366 x $($reducedArea.Bottom); measured work area $($case.work_area_px -join ' x '), maximized client $($case.client_px -join ' x ')"
        }
        $case.primary_ids=@('D7Back','D7Compare','D7Export','D7Play','D7Next','ResultSearch','ResultFilter')|ForEach-Object {
            $node=Ready $_
            $bounds=$node.Current.BoundingRectangle
            $visible=[Windows.Rect]::Intersect($bounds,$window.Current.BoundingRectangle)
            [ordered]@{id=$_;name=$node.Current.Name;initially_on_screen=(!$node.Current.IsOffscreen -and !$visible.IsEmpty -and $visible.Width -gt 0 -and $visible.Height -gt 0);
                       screen_bounds_px=@($bounds.X,$bounds.Y,$bounds.Width,$bounds.Height)}
        }
        $case.initial_capture=Save-CaseImage "$rowName-initial"
        if($Window150 -or $WorkArea150){
            $scrollChild=Ready ResultSearch
            if(!(Scroll-ResultBody $scrollChild 33)){throw 'Cannot scroll compact result to its 3D scene'}
            $case.orbit_capture=Save-CaseImage "$rowName-orbit"
            [void](Scroll-ResultBody $scrollChild 0)
            $path=[Collections.Generic.List[string]]::new()
            $path.Add($auto::FocusedElement.Current.AutomationId)
            while(!(Focused-Within ResultSearch) -and $path.Count -lt 60){
                Focus-Key $null '{TAB}'
                $path.Add($auto::FocusedElement.Current.AutomationId)
            }
            if(!(Focused-Within ResultSearch)){throw 'Tab from the opening did not reach search'}
            Focus-Key $null 'STACK-B-002'
            Wait-Until {(Ready D7Parts).GetCurrentPattern([Windows.Automation.GridPattern]::Pattern).Current.RowCount -eq 1} 'typed UID reduced rows to one'|Out-Null
            Focus-Key $null '^a{BACKSPACE}'
            Wait-Until {(Ready D7Parts).GetCurrentPattern([Windows.Automation.GridPattern]::Pattern).Current.RowCount -eq 5} 'keyboard clearing search restored all cartons'|Out-Null
            $case.opening_to_search_tab_path=$path
        }
        $focuses=[Collections.Generic.List[string]]::new()
        Focus-Key (Ready D7Back) '{TAB}'
        for($i=0;$i -lt 5;$i++){
            $focuses.Add($auto::FocusedElement.Current.AutomationId)
            Focus-Key $null '{TAB}'
        }
        $case.keyboard_focus=$focuses
        if($focuses -notcontains 'D7Compare' -or $focuses -notcontains 'D7Export'){throw 'Keyboard order does not reach Compare and Excel from Back'}
        $searchNode=Ready ResultSearch
        $searchLeft=$searchNode.Current.BoundingRectangle.X-$window.Current.BoundingRectangle.X
        $case.layout=if($searchLeft -gt $client.Right*0.5){'split'}else{'stacked'}
        $expectedLayout=if($case.client_dip[0] -ge 1120){'split'}else{'stacked'}
        if($case.layout -ne $expectedLayout){throw "Expected $expectedLayout inspector at this client width, observed $($case.layout)"}
        Focus-Key $searchNode '+{TAB}'
        $case.reverse_search_focus=[ordered]@{automation_id=$auto::FocusedElement.Current.AutomationId;name=$auto::FocusedElement.Current.Name;
                                              canvas_peer=Focused-Within D7Scene}
        Focus-Key $searchNode '{TAB}'
        $case.search_to_filter_focus=$auto::FocusedElement.Current.AutomationId
        if($case.search_to_filter_focus -ne 'ResultFilter'){throw 'Tab did not advance from cargo search to filter'}
        Focus-Key $null '{TAB}'
        $case.keyboard_grid=Focused-Within D7Parts
        if(!$case.keyboard_grid){throw 'Tab did not enter the cargo grid from the filter'}
        $search=$searchNode.GetCurrentPattern([Windows.Automation.ValuePattern]::Pattern)
        $search.SetValue('STACK-B-002')
        Wait-Until { $g=(Ready D7Parts).GetCurrentPattern([Windows.Automation.GridPattern]::Pattern); $g.Current.RowCount -eq 1 } 'UID search reduces the grid to one result'|Out-Null
        Choose-ListRow 'STACK-B-002'
        $detail=Wait-Until { $value=(Ready D7Detail).Current.Name; if($value -match 'STACK-B-002' -and $value -match '300 mm' -and $value -match 'STACK-A-001'){$value} } 'selected stacked cargo inspector'
        $case.selected_detail=$detail
        if($detail -notmatch 'Hướng: XYZ' -or $detail -notmatch 'Khối lượng: .* kg' -or $detail -notmatch 'Bắt buộc: Có' -or $detail -notmatch 'Kích thước xếp'){
            throw 'Inspector omitted orientation, mass, required status or dimensions'
        }
        $search.SetValue('CARTON-STACK-DEMO')
        Wait-Until { $g=(Ready D7Parts).GetCurrentPattern([Windows.Automation.GridPattern]::Pattern); $g.Current.RowCount -eq 5 } 'SKU search finds all five cartons'|Out-Null
        Focus-Key (Ready ResultFilter) '{HOME}{DOWN 2}'
        $case.filtered_detail=Wait-Until { $text=(Ready ResultDetailNotice).Current.Name; if($text -match 'ẩn bởi bộ lọc'){$text} } 'observable filtered selected UID remains in plan'
        if((Ready D7Summary).Current.Name -notmatch '5/5' -or (Ready D7Detail).Current.Name -ne $detail){throw 'Filter changed selected carton or placed count'}
        Focus-Key (Ready ResultFilter) '{HOME}'
        $search.SetValue('')
        $case.camera_warning=@($window.FindAll($treeDesc,$allNodes)|ForEach-Object {$_.Current.Name}|Where-Object {$_ -match 'đường đưa hàng chưa được kiểm tra'}|Select-Object -Unique)|Select-Object -First 1
        if(!$case.camera_warning){throw 'Route disclosure is not exposed'}
        Focus-Key (Ready CameraDoor) '{TAB}'
        $case.keyboard_scene=Focused-Within CameraTop
        if(!$case.keyboard_scene){throw 'Tab did not reach the top projection scene action from the door projection action'}
        Focus-Key $null '{ENTER}'
        $case.projection=Wait-Until {$value=(Ready CameraStatus).Current.Name; if($value -match 'X/Y'){$value}} '2D top projection'
        if((Ready D7Detail).Current.Name -ne $detail){throw 'Projection changed the selected source UID'}
        $case.source_before=(Ready D7Notice).Current.Name
        if($case.source_before -notmatch [regex]::Escape($reviewSeed.run)){throw 'Projection altered selected run'}
        $case.capture=Save-CaseImage $rowName
        if($case.layout -eq 'stacked'){
            $case.detail_scrolled=Scroll-ResultBody $searchNode 100
            if($case.detail_scrolled){
                Start-Sleep -Milliseconds 150
                $case.detail_capture=Save-CaseImage "$rowName-detail"
            }
        }
        Click D7Compare
        if($Contrast){
            Wait-Until {
                $summary=(Ready CompareSummaryA).Current.Name
                if($summary -match [regex]::Escape($reviewSeed.run)){$summary}
            } 'high contrast comparison reads chosen run'|Out-Null
            $case.compare_capture=Save-CaseImage "$rowName-comparison"
        }
        Click CompareBack
        $case.focus_restored=Wait-Until {$node=$auto::FocusedElement; if($node.Current.AutomationId -eq 'D7Compare'){$node.Current.AutomationId}} 'focus returns to comparison action'
        if((Ready D7Detail).Current.Name -ne $detail){throw 'Comparison return changed selected source UID'}
        return $case
    }
}

$initialMode=[ReviewDisplay]::Read(-1)
$initialScale=With-Scale { param($Control) Selected-Scale $Control }
if($initialScale -notmatch '^(\d+)%'){throw 'No standard original scale selected'}
$initialPercent=[int]$Matches[1]
$initialContrast=[ReviewDisplay]::GetContrast()
$initialTheme=[ReviewDisplay]::GetScheme()
$evidence=[ordered]@{
    app_sha256=$reviewSeed.app_sha256;fixture=$reviewSeed.run;library_id=$reviewSeed.library;
    original=[ordered]@{display=(Format-Display $initialMode);scale=$initialScale;contrast_flags=$initialContrast.Flags;contrast_scheme=$initialTheme};
    cases=[Collections.Generic.List[object]]::new()
}
$matrix=@()
foreach($resolution in @((1366,768),(1920,1080))){
    foreach($scale in @(100,125,150)){$matrix+=,[pscustomobject]@{Width=$resolution[0];Height=$resolution[1];Scale=$scale;Contrast=$false;Compact=$false}}
}
$matrix+=,[pscustomobject]@{Width=1920;Height=1080;Scale=125;Contrast=$false;Compact=$true}
$matrix+=,[pscustomobject]@{Width=1366;Height=768;Scale=125;Contrast=$true;Compact=$false}
$evidenceFile='independent-display-matrix.json'
if($Small150Retry){
    $matrix=@([pscustomobject]@{Width=1366;Height=768;Scale=150;Contrast=$false;Compact=$false})
    $evidenceFile='independent-display-150-retry.json'
}
if($Window150){
    $matrix=@([pscustomobject]@{Width=1920;Height=1080;Scale=150;Contrast=$false;Compact=$false})
    $evidenceFile='window-1366x768-150.json'
}
if($WorkArea150){
    $matrix=@([pscustomobject]@{Width=1920;Height=1080;Scale=150;Contrast=$false;Compact=$false})
    $evidenceFile='workarea-1366x768-150.json'
}
try {
    foreach($case in $matrix){
        $message="$($case.Width)x$($case.Height) at $($case.Scale)%, high contrast = $($case.Contrast), compact = $($case.Compact)"
        Write-Output "Checking $message"
        try {
            $mode=[ReviewDisplay]::Find($case.Width,$case.Height,$initialMode.frequency)
            if($Small150Retry){
                [ReviewDisplay]::Change([ReviewDisplay]::Find(1920,1080,$initialMode.frequency))
                Set-Scale 150
            }
            [ReviewDisplay]::Change($mode)
            if(!$Small150Retry){
                try { Set-Scale $case.Scale }
                catch {
                    if($case.Width -ne 1366 -or $case.Scale -ne 150){throw}
                    Write-Output '150% unavailable directly at 1366x768; trying 150% at 1920x1080 then lowering physical resolution'
                    [ReviewDisplay]::Change([ReviewDisplay]::Find(1920,1080,$initialMode.frequency))
                    Set-Scale 150
                    [ReviewDisplay]::Change($mode)
                }
            }
            $flags=if($case.Contrast){$initialContrast.Flags -bor 1}else{$initialContrast.Flags -band 0xFFFFFFFE}
            if((([ReviewDisplay]::GetContrast()).Flags -band 1) -ne ($flags -band 1)){[ReviewDisplay]::SetContrast($flags,$initialTheme)}
            Start-Sleep -Milliseconds 500
            if($WorkArea150){
                $priorArea=[ReviewDisplay]::WorkArea()
                $reducedArea=[ReviewDisplay]::WorkArea()
                $reducedArea.Right=1366
                $reducedArea.Bottom=768-($case.Height-$priorArea.Bottom)
                [ReviewDisplay]::UseWorkArea($reducedArea)
            }
            $value=Observe-Display $case.Width $case.Height $case.Scale $case.Contrast $case.Compact
            $value.status='PASS'
            $evidence.cases.Add($value)
        } catch {
            Write-Output ($_.Exception.Message)
            $evidence.cases.Add([ordered]@{requested=$message;status='OPEN';reason=$_.Exception.Message})
        }
    }
} finally {
    $restoreErrors=[Collections.Generic.List[string]]::new()
    if($WorkArea150 -and $priorArea){
        try{
            [ReviewDisplay]::UseWorkArea($priorArea)
            if(![ReviewDisplay]::WorkArea().Equals($priorArea)){throw 'Work area was not restored'}
            $evidence.work_area_restored=$true
        }catch{$restoreErrors.Add($_.Exception.Message)}
    }
    try{
        $contrast=[ReviewDisplay]::GetContrast()
        if($contrast.Flags -ne $initialContrast.Flags -or [ReviewDisplay]::GetScheme() -cne $initialTheme){[ReviewDisplay]::SetContrast($initialContrast.Flags,$initialTheme)}
    }catch{$restoreErrors.Add($_.Exception.Message)}
    try{[ReviewDisplay]::Change($initialMode)}catch{$restoreErrors.Add($_.Exception.Message)}
    try{Set-Scale $initialPercent}catch{$restoreErrors.Add($_.Exception.Message)}
    try{
        $observed=[ordered]@{display=(Format-Display ([ReviewDisplay]::Read(-1)));
            scale=(With-Scale { param($Control) Selected-Scale $Control });
            contrast_flags=([ReviewDisplay]::GetContrast()).Flags;
            contrast_scheme=[ReviewDisplay]::GetScheme()}
        $matched=(ConvertTo-Json $evidence.original -Depth 5 -Compress) -ceq (ConvertTo-Json $observed -Depth 5 -Compress)
        $evidence.restored=$observed
        $evidence.restored.matches_original=$matched
    }catch{$restoreErrors.Add($_.Exception.Message)}
    $evidence.restore_errors=$restoreErrors
    ConvertTo-Json $evidence -Depth 9|Set-Content -LiteralPath (Join-Path $evidenceDirectory $evidenceFile) -Encoding utf8NoBOM
    if($oldContext -ne [IntPtr]::Zero){[void][ResultInput]::SetThreadDpiAwarenessContext($oldContext)}
}
if($evidence.restore_errors.Count -or !$evidence.restored.matches_original){throw 'The independent display test could not prove original system preferences restored'}
if(@($evidence.cases|Where-Object status -ne 'PASS').Count){exit 2}
