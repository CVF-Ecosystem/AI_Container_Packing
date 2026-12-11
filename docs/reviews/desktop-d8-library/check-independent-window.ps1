param([Parameter(Mandatory)][string]$BuildRecord)

$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes, System.Windows.Forms, System.Drawing
Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
using System.Text;
public static class D8IndependentWindow {
    [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
    [DllImport("user32.dll")] public static extern IntPtr SetThreadDpiAwarenessContext(IntPtr context);
    [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr window, IntPtr surface, uint flags);
    [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr window, out int process);
    [DllImport("user32.dll", CharSet=CharSet.Unicode, EntryPoint="SendMessageW")]
    public static extern IntPtr Edit(IntPtr window, uint message, IntPtr wParam, IntPtr lParam);
    [DllImport("user32.dll", CharSet=CharSet.Unicode, EntryPoint="SendMessageW")]
    public static extern IntPtr SetText(IntPtr window, uint message, IntPtr wParam, string text);
    [DllImport("user32.dll", CharSet=CharSet.Unicode, EntryPoint="SendMessageW")]
    public static extern IntPtr GetText(IntPtr window, uint message, IntPtr wParam, StringBuilder text);
    [DllImport("user32.dll")] public static extern bool PostMessage(IntPtr window, uint message, IntPtr wParam, IntPtr lParam);
}
'@

$uia = [Windows.Automation.AutomationElement]
$scope = [Windows.Automation.TreeScope]::Descendants
$condition = [Windows.Automation.Condition]::TrueCondition
$shell = New-Object -ComObject WScript.Shell
$shortcut = Join-Path ([Environment]::GetFolderPath('Programs')) 'Container Lab - Thu vien.lnk'
$app = $shell.CreateShortcut($shortcut).TargetPath
$build = Get-Content -Raw -LiteralPath $BuildRecord | ConvertFrom-Json
$scopeRoot = Join-Path $env:LOCALAPPDATA 'ContainerLabDesktop-D8'
$prefix = [Guid]::NewGuid().ToString('N')
$sourceLibrary = [Guid]::NewGuid().ToString('N')
$receiver = [Guid]::NewGuid().ToString('N')
$previous = $env:CONTAINER_LAB_TEST_LIBRARY_ID
$fixture = (Resolve-Path -LiteralPath 'docs/reviews/desktop-d5/receiver/example.cllot').Path
$fixtureExpected = Get-Content -Raw -LiteralPath 'docs/reviews/desktop-d5/receiver/expected.json' | ConvertFrom-Json
$fixtureData = Get-Content -Raw -LiteralPath $fixture | ConvertFrom-Json -Depth 80
$archivedLot = $fixtureData.lots[0].lot.name
$archivedRun = $fixtureExpected.workbooks[1].run
$marker = 'D8 reviewer synthetic first'
$receiverMarker = 'D8 reviewer retained receiver'
$transferFile = Join-Path $PSScriptRoot ("independent-$prefix.cllot")
$backupFile = Join-Path $PSScriptRoot ("independent-$prefix.clbackup")
$xlsxFile = Join-Path $PSScriptRoot ("independent-$prefix.xlsx")
$evidence = [ordered]@{candidate_sha256=$build.app_sha256; source_library=$sourceLibrary; receiver_library=$receiver; archived_lot=$archivedLot; archived_run=$archivedRun}
if ($app -notlike (Join-Path $scopeRoot 'app/*') -or (Get-FileHash -LiteralPath $app).Hash -ne $build.app_sha256) { throw 'Start shortcut is not the exact isolated D8 payload.' }
if ((Get-FileHash -LiteralPath $fixture).Hash -ne $fixtureExpected.file_sha256) { throw 'Unexpected D6 transfer fixture bytes' }

function Wait-Value([scriptblock]$Read, [string]$Activity, [int]$Seconds=12) {
    $until = [DateTime]::UtcNow.AddSeconds($Seconds)
    do {
        $value = & $Read
        if ($value) { return $value }
        Start-Sleep -Milliseconds 90
    } while ([DateTime]::UtcNow -lt $until)
    throw "Observation timed out: $Activity"
}
function App-Top {
    @($uia::RootElement.FindAll([Windows.Automation.TreeScope]::Children,$condition) | Where-Object { $_.Current.ProcessId -eq $proc.Id })
}
function App-OwnedWindows {
    $nodes=@(App-Top) + @($window.FindAll($scope,$condition))
    $nodes | Where-Object {
        $_.Current.ProcessId -eq $proc.Id -and $_.Current.NativeWindowHandle -ne $proc.MainWindowHandle -and
        $_.Current.NativeWindowHandle -ne 0 -and $_.Current.ControlType -eq [Windows.Automation.ControlType]::Window
    } | Group-Object { $_.Current.NativeWindowHandle } | ForEach-Object { $_.Group[0] }
}
function Find-Control([string]$Id) {
    $filter = [Windows.Automation.PropertyCondition]::new($uia::AutomationIdProperty, $Id)
    foreach ($surface in @($window) + @(App-Top)) {
        $found = $surface.FindFirst($scope,$filter)
        if ($found) { return $found }
    }
}
function Required([string]$Id) { Wait-Value { Find-Control $Id } $Id }
function Enabled([string]$Id) { Wait-Value { $v=Find-Control $Id; if ($v -and $v.Current.IsEnabled) { $v } } "enabled $Id" }
function Name([string]$Id) { (Required $Id).Current.Name }
function Field([string]$Id) { (Required $Id).GetCurrentPattern([Windows.Automation.ValuePattern]::Pattern).Current.Value }
function Payload-Is987 { (Field DraftPayloadKg) -match '^987([.,]0+)?$' }
function Type-Value([string]$Id,[string]$Value) { (Enabled $Id).GetCurrentPattern([Windows.Automation.ValuePattern]::Pattern).SetValue($Value) }
function Click([string]$Id) { (Enabled $Id).GetCurrentPattern([Windows.Automation.InvokePattern]::Pattern).Invoke() }
function Select-Item($Item) { $Item.GetCurrentPattern([Windows.Automation.SelectionItemPattern]::Pattern).Select() }
function Key($Node,[string]$InputKeys) {
    [void]$shell.AppActivate($proc.Id)
    $owner = 0
    [void][D8IndependentWindow]::GetWindowThreadProcessId([D8IndependentWindow]::GetForegroundWindow(),[ref]$owner)
    if ($owner -ne $proc.Id) { throw 'Keyboard target is outside D8' }
    $Node.SetFocus()
    [Windows.Forms.SendKeys]::SendWait($InputKeys)
}
function Open-App([string]$LibraryId) {
    if (Get-Process ContainerLab -ErrorAction SilentlyContinue | Where-Object Path -eq $app) { throw 'Exact D8 already running' }
    $env:CONTAINER_LAB_TEST_LIBRARY_ID = $LibraryId
    Start-Process -FilePath $shortcut
    $script:proc = Wait-Value {
        Get-Process ContainerLab -ErrorAction SilentlyContinue | Where-Object { $_.Path -eq $app -and $_.MainWindowHandle -ne [IntPtr]::Zero } | Select-Object -First 1
    } 'exact Start launch'
    $script:window = $uia::FromHandle($script:proc.MainWindowHandle)
    Required LibraryHeading | Out-Null
}
function Close-App {
    if (!$proc -or $proc.HasExited) { return }
    foreach ($node in @(App-OwnedWindows)) {
        $pattern = $null
        if ($node.TryGetCurrentPattern([Windows.Automation.WindowPattern]::Pattern,[ref]$pattern)) { $pattern.Close() }
    }
    Wait-Value { $window.Current.IsEnabled } 'main window enabled after closing owned dialogs' | Out-Null
    if (!$proc.CloseMainWindow() -or !$proc.WaitForExit(10000)) { throw 'Exact D8 did not close normally' }
}
function Capture([string]$File) {
    $rect=$window.Current.BoundingRectangle
    $bitmap=[Drawing.Bitmap]::new([int]$rect.Width,[int]$rect.Height)
    $graphics=[Drawing.Graphics]::FromImage($bitmap)
    $surface=$graphics.GetHdc()
    try { $okay=[D8IndependentWindow]::PrintWindow($proc.MainWindowHandle,$surface,2) }
    finally { $graphics.ReleaseHdc($surface); $graphics.Dispose() }
    try { if ($okay) { $bitmap.Save((Join-Path $PSScriptRoot $File),[Drawing.Imaging.ImageFormat]::Png) } }
    finally { $bitmap.Dispose() }
}
function List-Item([string]$Id,[string]$Needle) {
    $itemType = [Windows.Automation.PropertyCondition]::new($uia::ControlTypeProperty,[Windows.Automation.ControlType]::ListItem)
    $textType = [Windows.Automation.PropertyCondition]::new($uia::ControlTypeProperty,[Windows.Automation.ControlType]::Text)
    (Required $Id).FindAll($scope,$itemType) | Where-Object {
        $_.Current.Name.Contains($Needle) -or ($_.FindAll($scope,$textType) | Where-Object { $_.Current.Name.Contains($Needle) })
    } | Select-Object -First 1
}
function Lot([string]$LotName) {
    Enabled LotList | Out-Null
    Wait-Value { $item=List-Item LotList $LotName; if ($item -and $item.Current.IsEnabled) { $item } } "ready lot $LotName"
}
function Open-LotByButton([string]$LotName) {
    Select-Item (Lot $LotName)
    Click OpenLot
}
function History-Item([string]$RunId) {
    $entry = $window.FindAll($scope,$condition) | Where-Object { $_.Current.Name -like 'Lịch sử*' -and $_.Current.ClassName -eq 'Expander' } | Select-Object -First 1
    if ($entry) {
        $pattern = $entry.GetCurrentPattern([Windows.Automation.ExpandCollapsePattern]::Pattern)
        if ($pattern.Current.ExpandCollapseState -eq 'Collapsed') { $pattern.Expand() }
    }
    Wait-Value { List-Item RunList $RunId.Substring(0,8) } "run $RunId"
}
function Open-Result {
    Select-Item (History-Item $archivedRun)
    Click OpenResults
    $value = Wait-Value { $notice=Name D7Notice; if ($notice -match [regex]::Escape($archivedRun)) { $notice } } 'same saved D6 run in D8 result'
    if (@(App-Top).Count -ne 1) { throw 'Result escaped the D8 main window.' }
    return $value
}
function File-Dialog([string]$Control,[string]$Path) {
    Click $Control
    $dialog = Wait-Value {
        (@(App-Top) + @($window.FindAll($scope,$condition))) | Where-Object { $_.Current.ProcessId -eq $proc.Id -and $_.Current.ClassName -eq '#32770' } | Select-Object -First 1
    } "$Control native file dialog"
    $edit = $dialog.FindAll($scope,$condition) | Where-Object { $_.Current.ClassName -eq 'Edit' -and $_.Current.AutomationId -in @('1001','1148') } | Select-Object -First 1
    if (!$edit) { throw 'No native dialog file edit was found' }
    $handle = [IntPtr]$edit.Current.NativeWindowHandle
    [void][D8IndependentWindow]::SetText($handle,0xC,[IntPtr]::Zero,'')
    foreach ($c in $Path.ToCharArray()) { [void][D8IndependentWindow]::Edit($handle,0x102,[IntPtr][int]$c,[IntPtr]::Zero) }
    $value = [Text.StringBuilder]::new(1024)
    [void][D8IndependentWindow]::GetText($handle,0xD,[IntPtr]$value.Capacity,$value)
    if ($value.ToString() -ne $Path) { throw 'Unexpected dialog path' }
    $submit = $dialog.FindAll($scope,$condition) | Where-Object { $_.Current.ClassName -eq 'Button' -and $_.Current.AutomationId -eq '1' } | Select-Object -First 1
    if (!$submit -or ![D8IndependentWindow]::PostMessage($submit.Current.NativeWindowHandle,0xF5,[IntPtr]::Zero,[IntPtr]::Zero)) { throw 'Cannot submit the native dialog' }
}

try {
    Open-App $sourceLibrary
    $evidence.start_heading = Name LibraryHeading
    $evidence.empty_state = Wait-Value { $state=Name LibraryEmptyState; if ($state -match 'Chưa có') { $state } } 'initial empty library state'
    if ($evidence.start_heading -notmatch 'Thư viện lô') { throw 'Unexpected initial library heading' }
    Write-Output 'D8 initial library opened'
    Type-Value LotName $marker
    Click CreateLot
    Wait-Value { (Field DraftName) -eq $marker } 'new lot editor' | Out-Null
    Enabled DraftPayloadKg | Out-Null
    Click BackToLibrary
    Required LibraryHeading | Out-Null
    Type-Value SearchLots 'abc---d8---no-match'
    $evidence.no_match_state = Wait-Value { $state=Name LibraryEmptyState; if ($state -match 'Không tìm') { $state } } 'unmatched query response'
    if ((Field SearchLots) -ne 'abc---d8---no-match' -or $evidence.no_match_state -eq $evidence.empty_state) { throw 'Search observation does not differ from empty library' }
    Click ClearSearch
    Wait-Value { (Field SearchLots) -eq '' -and $uia::FocusedElement.Current.AutomationId -eq 'SearchLots' } 'reset query and return focus' | Out-Null
    Select-Item (Lot $marker)
    Click RefreshLots
    Wait-Value { (Lot $marker).GetCurrentPattern([Windows.Automation.SelectionItemPattern]::Pattern).Current.IsSelected } 'refresh retains stored selection' | Out-Null
    $evidence.refresh_preserves_selected_lot = $true
    $oldDpiContext=[D8IndependentWindow]::SetThreadDpiAwarenessContext([IntPtr](-4))
    try { Capture 'independent-library.png' }
    finally { if ($oldDpiContext -ne [IntPtr]::Zero) { [void][D8IndependentWindow]::SetThreadDpiAwarenessContext($oldDpiContext) } }
    Write-Output 'D8 empty/search/refresh passed'

    File-Dialog ImportLot $fixture
    Wait-Value { $control=Find-Control TransferStatus; if($control -and $control.Current.Name -match 'Đã nhập một lô') { $control.Current.Name } } 'D6 lot transfer' | Out-Null
    if (!(Find-Control LibraryHeading)) { Click BackToLibrary }
    Key (Lot $archivedLot) ' {ENTER}'
    Wait-Value { (Field DraftName) -eq $archivedLot } 'keyboard opened archived lot' | Out-Null
    Type-Value DraftPayloadKg '987'
    $evidence.opened_saved_result = Open-Result
    Click D7Back
    if ((Field DraftPayloadKg) -ne '987' -or (Field DraftName) -ne $archivedLot) { throw 'Result return lost the selected lot or edited payload' }
    if (!(History-Item $archivedRun).GetCurrentPattern([Windows.Automation.SelectionItemPattern]::Pattern).Current.IsSelected) { throw 'Saved history entry selection was lost' }
    Click BackToLibrary
    Select-Item (Lot $marker)
    Click OpenLot
    Click DraftCancel
    if (Find-Control LibraryHeading) {
        Select-Item (Lot $archivedLot)
        Click OpenLot
    }
    if ((Field DraftName) -ne $archivedLot -or (Field DraftPayloadKg) -ne '987') { throw 'Abandoning the navigation lost draft edits' }
    $evidence.cancel_kept_draft = $true
    Write-Output 'D8 keyboard/result/cancel passed'

    Type-Value DraftPayloadKg 'invalid'
    Click BackToLibrary
    Select-Item (Lot $marker)
    Click OpenLot
    Click DraftSave
    $evidence.rejected_save_message = Wait-Value {
        $errorText = Name CargoError
        if ((Field DraftName) -eq $archivedLot -and (Field DraftPayloadKg) -eq 'invalid' -and $errorText) { $errorText }
    } 'rejected draft save retains edits and shows the validation error'
    $evidence.rejected_save_kept_draft = $true
    Type-Value DraftPayloadKg '987'
    Click BackToLibrary
    Select-Item (Lot $marker)
    Click OpenLot
    Click DraftSave
    Wait-Value { (Field DraftName) -eq $marker } 'saved then opened other lot' | Out-Null
    $payloadState=Required DraftPayloadKg
    $evidence.navigation_availability_during_reload = [ordered]@{
        draft_payload_enabled=$payloadState.Current.IsEnabled
        open_lot_enabled=(Required OpenLot).Current.IsEnabled
        lot_list_enabled=(Required LotList).Current.IsEnabled
    }
    if (!$evidence.navigation_availability_during_reload.draft_payload_enabled -and
        ($evidence.navigation_availability_during_reload.open_lot_enabled -or $evidence.navigation_availability_during_reload.lot_list_enabled)) {
        throw 'Lot navigation control still enabled while the editor reloads.'
    }
    Enabled DraftPayloadKg | Out-Null
    Enabled OpenLot | Out-Null
    Enabled LotList | Out-Null
    $evidence.navigation_resumed_after_reload = $true
    Click BackToLibrary
    Open-LotByButton $archivedLot
    Wait-Value { (Field DraftName) -eq $archivedLot } 'reopened archived lot' | Out-Null
    if (!(Payload-Is987)) { throw ('D8 reopened payload after save: ' + (Field DraftPayloadKg)) }
    $evidence.saved_payload = Field DraftPayloadKg
    Type-Value DraftPayloadKg '986'
    Click BackToLibrary
    Select-Item (Lot $marker)
    Click OpenLot
    Click DraftDiscard
    Wait-Value { (Field DraftName) -eq $marker } 'discard then open other lot' | Out-Null
    Enabled DraftPayloadKg | Out-Null
    Click BackToLibrary
    Open-LotByButton $archivedLot
    Wait-Value { (Field DraftName) -eq $archivedLot } 'reopened archived lot after discard' | Out-Null
    if (!(Payload-Is987)) { throw ('D8 reopened payload after discard: ' + (Field DraftPayloadKg)) }
    $evidence.discard_kept_saved_987 = $true
    Write-Output 'D8 save validation/save/discard passed'

    Click BackToLibrary
    Select-Item (Lot $archivedLot)
    File-Dialog ExportLot $transferFile
    Wait-Value { Test-Path -LiteralPath $transferFile -PathType Leaf } 'transferred lot bytes' | Out-Null
    File-Dialog BackupLibrary $backupFile
    Wait-Value { Test-Path -LiteralPath $backupFile -PathType Leaf } 'backup bytes' | Out-Null
    Click HelpAbout
    $evidence.support = Name SupportVersion
    if ($evidence.support -notmatch [regex]::Escape($build.version)) { throw 'Support identifies the wrong installed version' }
    $support = App-OwnedWindows | Where-Object { $_.Current.Name -eq 'Trợ giúp và phiên bản' } | Select-Object -First 1
    if (!$support) { throw 'Could not locate the D8 support window as an owned dialog' }
    $support.GetCurrentPattern([Windows.Automation.WindowPattern]::Pattern).Close()
    Close-App

    Open-App $receiver
    Type-Value LotName $receiverMarker
    Click CreateLot
    Wait-Value { (Field DraftName) -eq $receiverMarker } 'fresh receiving library marker' | Out-Null
    Enabled DraftPayloadKg | Out-Null
    Click BackToLibrary
    File-Dialog RestoreLibrary $backupFile
    $evidence.recovery = Wait-Value { $state=Name TransferStatus; if ($state -match 'Đã phục hồi') { $state } } 'additive recovery from native file dialog'
    [void](Lot $receiverMarker)
    [void](Lot $marker)
    Open-LotByButton $archivedLot
    Wait-Value { (Field DraftName) -eq $archivedLot -and (Payload-Is987) } 'restored archived lot and saved revision' | Out-Null
    $evidence.recovered_run = Open-Result
    File-Dialog D7Export $xlsxFile
    Wait-Value { Test-Path -LiteralPath $xlsxFile -PathType Leaf } 'recovered archived XLSX export' | Out-Null
    $evidence.transfer = [IO.Path]::GetFileName($transferFile)
    $evidence.backup = [IO.Path]::GetFileName($backupFile)
    $evidence.workbook = [IO.Path]::GetFileName($xlsxFile)
    $evidence.receiver_marker_retained = $true
    ConvertTo-Json $evidence -Depth 7 | Set-Content -LiteralPath (Join-Path $PSScriptRoot 'independent-window.json') -Encoding utf8NoBOM
} catch {
    $failed = $_
    if ($proc -and !$proc.HasExited) {
        Write-Output ('D8 test library: ' + $env:CONTAINER_LAB_TEST_LIBRARY_ID)
        foreach ($surface in App-Top) {
            Write-Output ('D8 window: ' + $surface.Current.Name + ' (' + $surface.Current.ClassName + ')')
            $surface.FindAll($scope,$condition) | Where-Object { $_.Current.AutomationId -in @('DraftName','DraftPayloadKg','D7Notice','LibraryStatus','DraftSave','DraftDiscard','DraftCancel','CargoError','OpenLot') } | ForEach-Object {
                $pattern=$null
                $currentValue=if($_.TryGetCurrentPattern([Windows.Automation.ValuePattern]::Pattern,[ref]$pattern)){$pattern.Current.Value}else{$_.Current.Name}
                Write-Output ($_.Current.AutomationId + ': ' + $currentValue)
            }
        }
    }
    throw $failed
} finally {
    Close-App
    $env:CONTAINER_LAB_TEST_LIBRARY_ID = $previous
}
