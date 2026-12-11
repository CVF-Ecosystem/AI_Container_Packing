param([Parameter(Mandatory)][string]$BuildRecord, [switch]$MotionOnly)

$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes, System.Windows.Forms, System.Drawing
Add-Type -TypeDefinition @'
using System;
using System.Drawing;
using System.Runtime.InteropServices;
using System.Text;
public static class D7IndependentWindow {
    [DllImport("user32.dll")] public static extern IntPtr SetThreadDpiAwarenessContext(IntPtr context);
    [DllImport("user32.dll")] public static extern uint GetDpiForWindow(IntPtr window);
    [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
    [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr window, out int process);
    [DllImport("user32.dll")] public static extern bool SetCursorPos(int x, int y);
    [DllImport("user32.dll")] public static extern void mouse_event(uint flags, uint x, uint y, uint data, UIntPtr extra);
    [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr window, IntPtr target, uint flags);
    [DllImport("user32.dll", CharSet=CharSet.Unicode, EntryPoint="SendMessageW")]
    public static extern IntPtr Edit(IntPtr window, uint message, IntPtr wParam, IntPtr lParam);
    [DllImport("user32.dll", CharSet=CharSet.Unicode, EntryPoint="SendMessageW")]
    public static extern IntPtr SetText(IntPtr window, uint message, IntPtr wParam, string text);
    [DllImport("user32.dll", CharSet=CharSet.Unicode, EntryPoint="SendMessageW")]
    public static extern IntPtr GetText(IntPtr window, uint message, IntPtr wParam, StringBuilder text);
    [DllImport("user32.dll")] public static extern bool PostMessage(IntPtr window, uint message, IntPtr wParam, IntPtr lParam);
    public static string BodyPixels(Bitmap image, out int count) {
        var pixels = new StringBuilder();
        count = 0;
        for (int y=0; y<image.Height; y++) for (int x=0; x<image.Width; x++) {
            int rgb = image.GetPixel(x,y).ToArgb() & 0x00ffffff;
            if (rgb == 0x5f9ea0 || rgb == 0x4682b4 || rgb == 0x20b2aa) {
                count++;
                pixels.Append(y * image.Width + x).Append(':').Append(rgb).Append(';');
            }
        }
        using (var sha = System.Security.Cryptography.SHA256.Create())
            return BitConverter.ToString(sha.ComputeHash(Encoding.UTF8.GetBytes(pixels.ToString()))).Replace("-", "");
    }
    public static int[] SelectedFacePoint(Bitmap image) {
        int minX=image.Width, minY=image.Height, maxX=-1, maxY=-1;
        for (int y=0; y<image.Height; y++) for (int x=0; x<image.Width; x++) {
            if ((image.GetPixel(x,y).ToArgb() & 0x00ffffff) != 0xff4500) continue;
            minX=Math.Min(minX,x); minY=Math.Min(minY,y); maxX=Math.Max(maxX,x); maxY=Math.Max(maxY,y);
        }
        if (maxX<0) throw new InvalidOperationException("Selected carton has no visible outline.");
        int centreX=(minX+maxX)/2, centreY=minY+(maxY-minY)/3;
        for (int distance=0; distance<maxX-minX; distance++) for (int direction=-1; direction<=1; direction+=2) {
            int x=centreX+distance*direction;
            if (x>minX && x<maxX && (image.GetPixel(x,centreY).ToArgb() & 0x00ffffff)==0x20b2aa)
                return new int[] { x, centreY };
        }
        throw new InvalidOperationException("Selected carton has no exposed top-face pixel near its outline centre.");
    }
}
'@ -ReferencedAssemblies @([Drawing.Bitmap].Assembly.Location, [Drawing.Color].Assembly.Location, [System.Security.Cryptography.SHA256].Assembly.Location, [System.Runtime.InteropServices.DllImportAttribute].Assembly.Location, [Runtime.GCSettings].Assembly.Location)

$oldContext = [D7IndependentWindow]::SetThreadDpiAwarenessContext([IntPtr](-4))
$uia = [Windows.Automation.AutomationElement]
$scope = [Windows.Automation.TreeScope]::Descendants
$condition = [Windows.Automation.Condition]::TrueCondition
$shell = New-Object -ComObject WScript.Shell
$programs = [Environment]::GetFolderPath('Programs')
$shortcut = Join-Path $programs 'Container Lab - Phuong an xep.lnk'
$app = $shell.CreateShortcut($shortcut).TargetPath
$build = Get-Content -Raw -LiteralPath $BuildRecord | ConvertFrom-Json
$run = 'PACK-dbca16c9281340e28328ada7c12d9909'
$fixture = (Resolve-Path -LiteralPath 'release/desktop-d7/Mau-20DC').Path
$fixtureSha = (Get-FileHash -LiteralPath (Join-Path $fixture '20DC.json')).Hash.ToLowerInvariant()
if ($fixtureSha -ne 'ba6a61ab0be08f42f1b86d8acab7cf64f882afbcb892cc604df972f06e8a10cd') { throw 'Unexpected fixture SHA.' }
if ((Get-FileHash -LiteralPath $app).Hash -ne $build.app_sha256) { throw 'D7 shortcut does not point to the exact candidate.' }
if ($app -notlike (Join-Path $env:LOCALAPPDATA 'ContainerLabDesktop-D7/app/*')) { throw 'D7 shortcut is outside its separate app directory.' }
$testId = if ($MotionOnly) { (Get-Content -Raw -LiteralPath (Join-Path $PSScriptRoot 'independent-window.json') | ConvertFrom-Json).library_id } else { [Guid]::NewGuid().ToString('N') }
$previousId = $env:CONTAINER_LAB_TEST_LIBRARY_ID
$evidence = [ordered]@{app_sha256=$build.app_sha256; fixture_sha256=$fixtureSha; library_id=$testId}

function Wait-Value([scriptblock]$Read, [string]$Activity, [int]$Seconds=12) {
    $until = [DateTime]::UtcNow.AddSeconds($Seconds)
    do {
        $value = & $Read
        if ($value) { return $value }
        Start-Sleep -Milliseconds 80
    } while ([DateTime]::UtcNow -lt $until)
    throw "Observation timed out: $Activity"
}
function Find-Control([string]$Id) {
    $filter = [Windows.Automation.PropertyCondition]::new($uia::AutomationIdProperty, $Id)
    $script:window.FindFirst($scope, $filter)
}
function Find-Required([string]$Id) { Wait-Value { Find-Control $Id } $Id }
function Find-Enabled([string]$Id) {
    Wait-Value { $node = Find-Control $Id; if ($node -and $node.Current.IsEnabled) { $node } } ("enabled $Id")
}
function Get-Name([string]$Id) { (Find-Required $Id).Current.Name }
function Get-Field([string]$Id) {
    (Find-Required $Id).GetCurrentPattern([Windows.Automation.ValuePattern]::Pattern).Current.Value
}
function Set-Field([string]$Id, [string]$Value) {
    (Find-Enabled $Id).GetCurrentPattern([Windows.Automation.ValuePattern]::Pattern).SetValue($Value)
}
function Invoke-Control([string]$Id) {
    $node = Find-Enabled $Id
    $node.GetCurrentPattern([Windows.Automation.InvokePattern]::Pattern).Invoke()
}
function Set-Range([string]$Id, [double]$Value) {
    (Find-Required $Id).GetCurrentPattern([Windows.Automation.RangeValuePattern]::Pattern).SetValue($Value)
}
function Find-ListItem([string]$Id, [string]$Needle) {
    $listItem = [Windows.Automation.PropertyCondition]::new($uia::ControlTypeProperty, [Windows.Automation.ControlType]::ListItem)
    $text = [Windows.Automation.PropertyCondition]::new($uia::ControlTypeProperty, [Windows.Automation.ControlType]::Text)
    (Find-Required $Id).FindAll($scope, $listItem) | Where-Object {
        $_.Current.Name.Contains($Needle) -or ($_.FindAll($scope, $text) | Where-Object { $_.Current.Name.Contains($Needle) })
    } | Select-Object -First 1
}
function Select-Item($Item) {
    $Item.GetCurrentPattern([Windows.Automation.SelectionItemPattern]::Pattern).Select()
}
function Open-App {
    if (Get-Process ContainerLab -ErrorAction SilentlyContinue | Where-Object Path -eq $app) { throw 'Exact D7 already running' }
    Start-Process -FilePath $shortcut
    $script:proc = Wait-Value {
        Get-Process ContainerLab -ErrorAction SilentlyContinue | Where-Object {
            $_.Path -eq $app -and $_.MainWindowHandle -ne [IntPtr]::Zero
        } | Select-Object -First 1
    } 'installed Start window'
    $script:window = $uia::FromHandle($script:proc.MainWindowHandle)
}
function Close-App {
    if ($script:proc -and !$script:proc.HasExited) {
        if (!$script:proc.CloseMainWindow() -or !$script:proc.WaitForExit(10000)) { throw 'D7 did not close normally' }
    }
}
function Expand-History {
    $history = Wait-Value {
        $window.FindAll($scope,$condition) | Where-Object { $_.Current.Name -like 'Lịch sử*' -and $_.Current.ClassName -eq 'Expander' } | Select-Object -First 1
    } 'history expander'
    $pattern = $history.GetCurrentPattern([Windows.Automation.ExpandCollapsePattern]::Pattern)
    if ($pattern.Current.ExpandCollapseState -eq 'Collapsed') { $pattern.Expand() }
}
function Open-Run {
    Expand-History
    Select-Item (Wait-Value { Find-ListItem RunList ($run.Substring(0,8)) } 'archived selected run')
    Invoke-Control OpenResults
    Wait-Value { $text = Get-Name 'D7Summary'; if ($text -match '5\s*/\s*5') { $text } } '5/5 summary' | Out-Null
    $allWindows = $uia::RootElement.FindAll([Windows.Automation.TreeScope]::Children,$condition)
    if (@($allWindows | Where-Object { $_.Current.ProcessId -eq $proc.Id }).Count -ne 1) { throw 'Result opened in a separate top-level window.' }
    $notice = Get-Name 'D7Notice'
    if ($notice -notmatch 'phiên bản đã lưu') { throw "Saved revision not shown: $notice" }
    return $notice
}
function Focus-App {
    [void]$shell.AppActivate($proc.Id)
    $pidOwner = 0
    [void][D7IndependentWindow]::GetWindowThreadProcessId([D7IndependentWindow]::GetForegroundWindow(), [ref]$pidOwner)
    if ($pidOwner -ne $proc.Id) { throw 'Exact installed D7 window lacks focus.' }
}
function Select-StackRow([int]$Index) {
    $grid = Find-Required D7Parts
    $row = $grid.GetCurrentPattern([Windows.Automation.GridPattern]::Pattern).GetItem($Index,0)
    Focus-App
    $row.SetFocus()
    $keys = if ($Index -eq 4) { '{UP}{DOWN}' } else { '{DOWN}{UP}' }
    [Windows.Forms.SendKeys]::SendWait($keys)
}
function Read-Shapes {
    $bitmap = Window-Bitmap
    try {
        $count = 0
        $hash = [D7IndependentWindow]::BodyPixels($bitmap,[ref]$count)
        return [ordered]@{progress = Get-Name D7Progress; body_pixels=$count; body_image_hash=$hash}
    } finally { $bitmap.Dispose() }
}
function Window-Bitmap {
    $rect = $window.Current.BoundingRectangle
    $bitmap = [Drawing.Bitmap]::new([int]$rect.Width,[int]$rect.Height)
    $graphics = [Drawing.Graphics]::FromImage($bitmap)
    $surface = $graphics.GetHdc()
    try { $captured = [D7IndependentWindow]::PrintWindow($proc.MainWindowHandle,$surface,2) }
    finally { $graphics.ReleaseHdc($surface); $graphics.Dispose() }
    if (!$captured) { $bitmap.Dispose(); throw 'Window capture failed.' }
    return $bitmap
}
function Capture([string]$File) {
    $bitmap = Window-Bitmap
    try { $bitmap.Save((Join-Path $PSScriptRoot $File),[Drawing.Imaging.ImageFormat]::Png) }
    finally { $bitmap.Dispose() }
}
function Save-Workbook([string]$File) {
    $path = Join-Path $PSScriptRoot $File
    if (Test-Path -LiteralPath $path) { throw "Previous workbook exists: $File" }
    Invoke-Control D7Export
    $dialog = Wait-Value {
        $candidates = @($window.FindAll($scope,$condition)) + @($uia::RootElement.FindAll([Windows.Automation.TreeScope]::Children,$condition))
        $candidates | Where-Object { $_.Current.ProcessId -eq $proc.Id -and $_.Current.ClassName -eq '#32770' } | Select-Object -First 1
    } 'owned file or folder dialog'
    $entry = $dialog.FindAll($scope,$condition) | Where-Object { $_.Current.ClassName -eq 'Edit' -and $_.Current.AutomationId -in @('1001','1148') } | Select-Object -First 1
    if (!$entry) { throw 'Could not find file name edit box.' }
    $handle = [IntPtr]$entry.Current.NativeWindowHandle
    [void][D7IndependentWindow]::SetText($handle, 0xC, [IntPtr]::Zero, '')
    foreach ($char in $path.ToCharArray()) {
        [void][D7IndependentWindow]::Edit($handle, 0x102, [IntPtr][int]$char, [IntPtr]::Zero)
    }
    $entered = [Text.StringBuilder]::new(1024)
    [void][D7IndependentWindow]::GetText($handle, 0xD, [IntPtr]$entered.Capacity, $entered)
    if ($entered.ToString() -ne $path) { throw 'File or folder path was not entered correctly.' }
    $submit = $dialog.FindAll($scope,$condition) | Where-Object { $_.Current.ClassName -eq 'Button' -and $_.Current.AutomationId -eq '1' } | Select-Object -First 1
    if (!$submit -or ![D7IndependentWindow]::PostMessage([IntPtr]$submit.Current.NativeWindowHandle,0xF5,[IntPtr]::Zero,[IntPtr]::Zero)) { throw 'Could not submit the owned dialog.' }
    Wait-Value { Test-Path -LiteralPath $path -PathType Leaf } ('Excel file ' + $File) | Out-Null
    return $File
}

try {
    $env:CONTAINER_LAB_TEST_LIBRARY_ID = $testId
    Open-App
    if ($MotionOnly) {
        Select-Item (Wait-Value { Find-ListItem LotList '20DC' } 'previously imported 20DC library row')
        Wait-Value { (Get-Field DraftName) -eq '20DC' } 'selected saved lot' | Out-Null
        Open-Run | Out-Null
        Invoke-Control D7FitCargo
        Select-StackRow 4
        Wait-Value { (Get-Name D7Detail) -match 'STACK-B-002' } 'upper carton selected before locating its exposed face' | Out-Null
        $bitmap = Window-Bitmap
        try { $face = [D7IndependentWindow]::SelectedFacePoint($bitmap) } finally { $bitmap.Dispose() }
        Select-StackRow 2
        Wait-Value { (Get-Name D7Detail) -match 'STACK-A-003' } 'different UID selected before clicking upper carton' | Out-Null
        $rect = $window.Current.BoundingRectangle
        Focus-App
        [void][D7IndependentWindow]::SetCursorPos([int]($rect.X+$face[0]),[int]($rect.Y+$face[1]))
        [D7IndependentWindow]::mouse_event(2,0,0,0,[UIntPtr]::Zero)
        [D7IndependentWindow]::mouse_event(4,0,0,0,[UIntPtr]::Zero)
        $evidence.clicked_detail = Wait-Value { $v=Get-Name D7Detail; if($v -match 'STACK-B-002' -and $v -match '300 mm' -and $v -match 'STACK-A-001') { $v } } 'upper carton selected via exposed scene face'
        $evidence.clicked_face_window_pixels = $face
        $evidence.warnings = @($window.FindAll($scope,$condition) | ForEach-Object { $_.Current.Name } | Where-Object { $_ -match 'đường đưa hàng chưa được kiểm tra' } | Select-Object -Unique)
        if (!$evidence.warnings.Count) { throw 'Unverified loading-path disclosure missing' }

        $speed = Find-Required D7Speed
        Focus-App
        $speed.SetFocus()
        [Windows.Forms.SendKeys]::SendWait('{HOME}')
        $choice = $speed.GetCurrentPattern([Windows.Automation.SelectionPattern]::Pattern).Current.GetSelection()[0].Current.Name
        if ($choice -notmatch '0,5') { throw "Playback speed was not changed: $choice" }
        $evidence.speed = $choice
        Invoke-Control D7FitContainer
        Invoke-Control D7Reset
        Invoke-Control D7Play
        Wait-Value { (Get-Name D7Play) -match 'Tạm dừng' } 'play button in running state' | Out-Null
        Start-Sleep -Milliseconds 380
        $evidence.moving_first = Read-Shapes
        Start-Sleep -Milliseconds 380
        $evidence.moving_second = Read-Shapes
        Invoke-Control D7Play
        Wait-Value { (Get-Name D7Play) -notmatch 'Tạm dừng' } 'paused state' | Out-Null
        $evidence.paused = Read-Shapes
        Start-Sleep -Milliseconds 430
        $evidence.paused_later = Read-Shapes
        if ($evidence.moving_first.body_image_hash -eq $evidence.moving_second.body_image_hash -or $evidence.paused.body_image_hash -ne $evidence.paused_later.body_image_hash) {
            throw 'Rendered cargo did not move while playing and stop changing on pause.'
        }
        ConvertTo-Json $evidence -Depth 8 | Set-Content -LiteralPath (Join-Path $PSScriptRoot 'independent-motion.json') -Encoding utf8NoBOM
        return
    }
    Expand-History
    Set-Field ImportPath $fixture
    Invoke-Control ImportLegacy
    $evidence.import = Wait-Value { $report = Get-Name ImportReport; if ($report -match 'Đã nhập:\s*1') { $report } } 'normal archive import'
    Select-Item (Wait-Value { Find-ListItem LotList '20DC' } '20DC library row')
    Wait-Value { (Get-Field DraftName) -eq '20DC' } 'selected saved lot' | Out-Null
    Set-Field DraftPayloadKg '987'
    $evidence.saved_notice_after_edit = Open-Run
    if ($evidence.saved_notice_after_edit -notmatch 'Bản nháp đã thay đổi') { throw 'Unsaved payload edit displayed as current.' }
    Invoke-Control D7Back
    if ((Get-Field DraftName) -ne '20DC' -or (Get-Field DraftPayloadKg) -ne '987') { throw 'Returning from the result lost the selected lot or unsaved payload.' }

    Open-Run | Out-Null
    Invoke-Control D7FitCargo
    Select-StackRow 4
    $evidence.keyboard_detail = Wait-Value { $value = Get-Name D7Detail; if ($value -match 'STACK-B-002' -and $value -match '300 mm' -and $value -match 'STACK-A-001') { $value } } 'keyboard selection of the upper carton'
    Capture 'independent-selected-stack.png'
    $evidence.full_before_cut = Read-Shapes
    Set-Range D7Cut 299
    $evidence.cut = Read-Shapes
    if ($evidence.cut.body_image_hash -eq $evidence.full_before_cut.body_image_hash -or $evidence.cut.progress -notmatch '5\s*/\s*5') { throw 'Height filtering did not change cropped geometry or changed placed accounting.' }
    Invoke-Control D7Restore
    Invoke-Control D7Reset
    $evidence.reset = Read-Shapes
    if ($evidence.reset.body_pixels -ne 0 -or $evidence.reset.progress -notmatch '0\s*/\s*5') { throw 'Replay reset did not return to the first frame.' }
    Invoke-Control D7Next
    $evidence.first_step = Read-Shapes
    if ($evidence.first_step.body_pixels -le 0 -or $evidence.first_step.progress -notmatch '1\s*/\s*5') { throw 'Replay lacks the first full carton at step one.' }
    Invoke-Control D7Next
    Invoke-Control D7Previous
    $repeated = Read-Shapes
    if ($repeated.body_image_hash -cne $evidence.first_step.body_image_hash) { throw 'Replay returned to a different first pose.' }

    Set-Range D7Yaw 37
    $evidence.replay_export = Save-Workbook ('independent-stack-during-replay-' + $testId + '.xlsx')
    Close-App
    Open-App
    Select-Item (Wait-Value { Find-ListItem LotList '20DC' } '20DC library row after restarting')
    Wait-Value { (Get-Field DraftName) -eq '20DC' } 'reopened lot' | Out-Null
    $evidence.notice_after_restart = Open-Run
    $evidence.final_reopened = Read-Shapes
    if ($evidence.final_reopened.body_pixels -le 0 -or $evidence.final_reopened.progress -notmatch '5\s*/\s*5') { throw 'Wrong saved geometry after reopening.' }
    $evidence.reopened_export = Save-Workbook ('independent-stack-reopened-' + $testId + '.xlsx')
    $rect = $window.Current.BoundingRectangle
    $screen = [Windows.Forms.Screen]::FromHandle($proc.MainWindowHandle)
    $evidence.environment = [ordered]@{
        screen = @($screen.Bounds.Width, $screen.Bounds.Height)
        workArea = @($screen.WorkingArea.Width, $screen.WorkingArea.Height)
        window = @($rect.Width, $rect.Height)
        dpi = [D7IndependentWindow]::GetDpiForWindow($proc.MainWindowHandle)
    }
    ConvertTo-Json $evidence -Depth 8 | Set-Content -LiteralPath (Join-Path $PSScriptRoot 'independent-window.json') -Encoding utf8NoBOM
} finally {
    Close-App
    $env:CONTAINER_LAB_TEST_LIBRARY_ID = $previousId
    if ($oldContext -ne [IntPtr]::Zero) { [void][D7IndependentWindow]::SetThreadDpiAwarenessContext($oldContext) }
}
