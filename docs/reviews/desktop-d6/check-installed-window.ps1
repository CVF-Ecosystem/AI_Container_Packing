param(
    [Parameter(Mandatory)][string]$UpgradeLibraryId,
    [Parameter(Mandatory)][string]$OutputDirectory
)

$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot '../desktop-d3/check-flow.ps1') -HelpersOnly -EvidenceDirectory $OutputDirectory
Add-Type -AssemblyName System.Windows.Forms
Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
using System.Text;
public static class D6TestDialog {
    [DllImport("user32.dll")] public static extern bool PostMessage(IntPtr window, uint message, IntPtr wParam, IntPtr lParam);
    [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
    [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr window, out int processId);
    [DllImport("user32.dll", EntryPoint="SendMessageW", CharSet=CharSet.Unicode)]
    public static extern IntPtr SetText(IntPtr window, uint message, IntPtr wParam, string text);
    [DllImport("user32.dll", EntryPoint="SendMessageW", CharSet=CharSet.Unicode)]
    public static extern IntPtr GetText(IntPtr window, uint message, IntPtr wParam, StringBuilder text);
    [DllImport("user32.dll", EntryPoint="SendMessageW")]
    public static extern IntPtr Edit(IntPtr window, uint message, IntPtr wParam, IntPtr lParam);
}
'@
$build = Get-Content -LiteralPath (Join-Path $PSScriptRoot 'build.json') -Raw | ConvertFrom-Json
if ((Get-FileHash -LiteralPath $target).Hash -ne $build.app_sha256) { throw 'Unexpected app in Start shortcut.' }
$fixture = Get-Content -LiteralPath (Join-Path $PSScriptRoot '../desktop-d5/receiver/expected.json') -Raw | ConvertFrom-Json
$historicalRun = $fixture.workbooks[1].run
$cargo = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot 'second-host/cargo.csv')).Path
$backup = Join-Path $dir 'ui-library.clbackup'
$testName = 'D6 UI SYNTHETIC PARTIAL'
$fresh = [Guid]::NewGuid().ToString('N')
$recovery = [Guid]::NewGuid().ToString('N')

function Enter-Library([string]$id) {
    $env:CONTAINER_LAB_TEST_LIBRARY_ID = $id
    $running = Start-Process -FilePath $target -PassThru
    $main = Await-Value {
        $running.Refresh()
        if ($running.HasExited) { throw 'Installed application exited early.' }
        if ($running.MainWindowHandle -ne [IntPtr]::Zero) { $uia::FromHandle($running.MainWindowHandle) }
    } 'application window'
    $script:window = $main
    return $running
}

function Find-In($Owner,[string]$Id) {
    $condition = New-Object Windows.Automation.PropertyCondition($uia::AutomationIdProperty,$Id)
    $Owner.FindFirst($scope,$condition)
}

function Read-Text($Element) {
    $condition = New-Object Windows.Automation.PropertyCondition($uia::ControlTypeProperty,[Windows.Automation.ControlType]::Text)
    @($Element.FindAll($scope,$condition) | ForEach-Object { $_.Current.Name }) -join ' '
}

function Send-AppKeys($Element,[string]$Keys) {
    [void](New-Object -ComObject WScript.Shell).AppActivate($proc.Id)
    $owner = 0
    [void][D6TestDialog]::GetWindowThreadProcessId([D6TestDialog]::GetForegroundWindow(),[ref]$owner)
    if ($owner -ne $proc.Id) { throw 'Test application did not receive window focus.' }
    $Element.SetFocus()
    [Windows.Forms.SendKeys]::SendWait($Keys)
}

function Open-Lot([string]$Name) {
    Enter-Value SearchLots $Name
    $item = Await-Value { Items LotList | Where-Object { (Read-Text $_).Contains($Name) -or $_.Current.Name.Contains($Name) } |
        Select-Object -First 1 } 'synthetic lot'
    Select-Item $item
    Await-Value { (Field-Value DraftName) -eq $Name } 'opened synthetic lot' | Out-Null
}

function Open-History([string]$Run) {
    $condition = New-Object Windows.Automation.PropertyCondition($uia::ControlTypeProperty,[Windows.Automation.ControlType]::Group)
    $history = $window.FindAll($scope,$condition) | Where-Object { $_.Current.Name -like '*Lịch sử*' } | Select-Object -First 1
    $pattern = $history.GetCurrentPattern([Windows.Automation.ExpandCollapsePattern]::Pattern)
    if ($pattern.Current.ExpandCollapseState -eq 'Collapsed') { $pattern.Expand() }
    $displayedId = $Run.Substring(0,8)
    $item = Await-Value { Items RunList | Where-Object { (Read-Text $_).Contains($displayedId) } |
        Select-Object -First 1 } 'saved run'
    Select-Item $item
    Click-Button OpenResults
}

function Get-DialogWindow([string]$Name) {
    Await-Value {
        $top = $uia::RootElement.FindAll([Windows.Automation.TreeScope]::Children,[Windows.Automation.Condition]::TrueCondition)
        $nodes = @($window.FindAll($scope,[Windows.Automation.Condition]::TrueCondition)) + @($top)
        $nodes | Where-Object { $_.Current.ProcessId -eq $proc.Id -and $_.Current.Name -eq $Name } | Select-Object -First 1
    } $Name
}

function Save-DialogPath($Owner,[string]$Path) {
    $dialog = Await-Value { $Owner.FindAll($scope,[Windows.Automation.Condition]::TrueCondition) | Where-Object {
        $_.Current.ProcessId -eq $proc.Id -and $_.Current.ClassName -eq '#32770'
    } | Select-Object -First 1 } 'owned file dialog'
    $filename = Await-Value {
        $dialog.FindAll($scope,[Windows.Automation.Condition]::TrueCondition) | Where-Object {
            $_.Current.ClassName -eq 'Edit' -and $_.Current.AutomationId -in @('1001','1148')
        } | Select-Object -First 1
    } 'file name field'
    $edit = [IntPtr]$filename.Current.NativeWindowHandle
    $entry = New-Object Text.StringBuilder(1024)
    [void][D6TestDialog]::SetText($edit, 0xC, [IntPtr]::Zero, '')
    foreach ($character in $Path.ToCharArray()) {
        [void][D6TestDialog]::Edit($edit, 0x102, [IntPtr][int]$character, [IntPtr]::Zero)
    }
    [void][D6TestDialog]::GetText($edit, 0xD, [IntPtr]$entry.Capacity, $entry)
    if ($entry.ToString() -ne $Path) { throw 'Required file name was not entered.' }
    $submit = Await-Value {
        $dialog.FindAll($scope,[Windows.Automation.Condition]::TrueCondition) | Where-Object {
            $_.Current.ClassName -eq 'Button' -and
            $_.Current.AutomationId -eq '1'
        } | Select-Object -First 1
    } 'file dialog submit button'
    $handle = [IntPtr]$submit.Current.NativeWindowHandle
    if ($handle -eq [IntPtr]::Zero -or ![D6TestDialog]::PostMessage($handle, 0xF5, [IntPtr]::Zero, [IntPtr]::Zero)) {
        throw 'Could not submit the owned file dialog.'
    }
}

function View-Result([string]$File,[bool]$ShouldHavePlan,[string]$ExpectedRun = '') {
    $viewer = Get-DialogWindow 'Kết quả xếp hàng'
    $summary = Await-Value { Find-In $viewer ResultSummaryA } 'result summary'
    $fullText = Read-Text $viewer
    $run = [regex]::Match($fullText,'PACK-[0-9a-f]{32}').Value
    if (!$run -or ($ExpectedRun -and $run -ne $ExpectedRun)) { throw "Unexpected selected run: $run" }
    $requiredPlaced = [bool](Find-In $viewer 'ShapeA_CT-001-001')
    $export = Find-In $viewer 'ExportResultA'
    if ($requiredPlaced -ne $ShouldHavePlan -or $export.Current.IsEnabled -ne $ShouldHavePlan) { throw 'Incorrect required-carton or export display.' }
    $observed = [ordered]@{ run = $run; evidence = $summary.Current.Name; required_uid_has_shape = $requiredPlaced;
        export_enabled = $export.Current.IsEnabled; workbook = $File }
    try {
        if ($File) {
            $export.GetCurrentPattern([Windows.Automation.InvokePattern]::Pattern).Invoke()
            Save-DialogPath $viewer (Join-Path $dir $File)
            Await-Value {
                $message = (Find-In $viewer ResultMessageA).Current.Name
                if ($message -like 'Không thể xuất:*' -or ($message -like 'Đã lưu bảng Excel:*' -and
                    !$message.EndsWith((Join-Path $dir $File)))) { throw $message }
                Test-Path -LiteralPath (Join-Path $dir $File)
            } 'Excel file written' | Out-Null
        }
    } finally { $viewer.GetCurrentPattern([Windows.Automation.WindowPattern]::Pattern).Close() }
    return $observed
}

$evidence = [ordered]@{ app_sha256 = $build.app_sha256; synthetic_name = $testName; upgrade_library_id = $UpgradeLibraryId;
    fresh_library_id = $fresh; restored_library_id = $recovery }
$previous = Join-Path $dir 'ui-flow.json'
$resumeRestore = Test-Path -LiteralPath $previous
if ($resumeRestore) {
    $record = Get-Content -LiteralPath $previous -Encoding UTF8 -Raw | ConvertFrom-Json
    if ($record.app_sha256 -ne $build.app_sha256 -or $record.upgrade_library_id -ne $UpgradeLibraryId -or
        !$record.reopened -or !(Test-Path -LiteralPath $backup)) { throw 'No exact completed first three stages to resume.' }
    foreach ($property in $record.PSObject.Properties) { $evidence[$property.Name] = $property.Value }
    $evidence.restored_library_id = $recovery
}
$oldLibrary = $env:CONTAINER_LAB_TEST_LIBRARY_ID
try {
    if (!$resumeRestore) {
    $proc = Enter-Library $UpgradeLibraryId
    try {
        Write-Host 'Reading migrated historical result'
        Open-Lot 'D4-639325643666268645'
        Open-History $historicalRun
        $evidence.upgraded = View-Result 'ui-upgrade.xlsx' $true $historicalRun
    } finally { Close-App $proc }

    $proc = Enter-Library $fresh
    try {
        Write-Host 'Running fresh draft and required-carton checks'
        Ready CreateLot | Out-Null
        if (@(Items LotList).Count -ne 0) { throw 'Fresh app library is not empty.' }
        Enter-Value LotName $testName
        Click-Button CreateLot
        Await-Value { (Field-Value DraftName) -eq $testName } 'lot created' | Out-Null
        Send-AppKeys (Ready GoalMode) '{END}'
        Enter-Value CargoImportPath $cargo
        Click-Button ImportCargo
        Await-Value {
            $reason = Text-Value CargoError
            if ($reason) { throw $reason }
            (Text-Value StatusText) -like '*nhập danh sách*'
        } 'cargo imported' | Out-Null
        $grid = (Ready CargoGrid).GetCurrentPattern([Windows.Automation.GridPattern]::Pattern)
        Send-AppKeys ($grid.GetItem(0,8)) ' '
        Enter-Value DraftPayloadKg '20'
        Click-Button SaveDraft
        Click-Button SolveSample
        $evidence.first = View-Result 'ui-fresh.xlsx' $true
        if ($evidence.first.evidence -notmatch '2/3') { throw 'Wrong positive case summary.' }
        Enter-Value DraftPayloadKg '5'
        Click-Button SaveDraft
        Click-Button SolveSample
        $evidence.impossible = View-Result '' $false
        if ($evidence.impossible.run -eq $evidence.first.run) { throw 'Two versions show the same result.' }
        Click-Button BackupLibrary
        Save-DialogPath $window $backup
        Await-Value { (Text-Value TransferStatus) -like '*Đã sao lưu*' } 'application backup' | Out-Null
    } finally { Close-App $proc }

    $proc = Enter-Library $fresh
    try {
        Write-Host 'Reopening fresh result after relaunch'
        Open-Lot $testName
        Open-History $evidence.first.run
        $evidence.reopened = View-Result 'ui-reopened.xlsx' $true $evidence.first.run
    } finally { Close-App $proc }
    }

    $proc = Enter-Library $recovery
    try {
        Write-Host 'Restoring the application-issued library backup'
        Click-Button RestoreLibrary
        Save-DialogPath $window $backup
        Await-Value { (Text-Value TransferStatus) -like '*Đã phục hồi*' } 'application restore' | Out-Null
        Open-Lot $testName
        Open-History $evidence.first.run
        $evidence.restored = View-Result 'ui-restored.xlsx' $true $evidence.first.run
    } finally { Close-App $proc }
} finally {
    [IO.File]::WriteAllText((Join-Path $dir 'ui-flow.json'), ($evidence | ConvertTo-Json -Depth 6), [Text.UTF8Encoding]::new($false))
    $env:CONTAINER_LAB_TEST_LIBRARY_ID = $oldLibrary
}
