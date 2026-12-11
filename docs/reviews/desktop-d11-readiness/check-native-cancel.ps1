param(
    [Parameter(Mandatory)][string]$Package,
    [Parameter(Mandatory)][string]$BuildRecord
)

$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes
$root = (Resolve-Path -LiteralPath $Package).Path
$built = Get-Content -LiteralPath $BuildRecord -Raw | ConvertFrom-Json
$release = switch ($built.version) {
    '1.5.0-rc.1' { @{Edition='D11'; Shortcut='Container Lab - Kiem tra'} }
    '1.5.0-rc.2' { @{Edition='D11-RC2'; Shortcut='Container Lab - Kiem tra RC2'} }
    default { throw 'Unexpected D11 version' }
}
$app = Join-Path $root 'ContainerLab.exe'
if ((Get-FileHash -LiteralPath $app).Hash -ne $built.app_sha256) { throw 'Unexpected executable' }
if (Get-Process ContainerLab -ErrorAction SilentlyContinue | Where-Object Path -eq $app) {
    throw 'Close the other D11 verification window before the cancel check.'
}
$runner = Join-Path $PSScriptRoot 'check-installed-regression.py'
$libraryId = [Guid]::NewGuid().ToString('N')
$startShortcut = Join-Path ([Environment]::GetFolderPath('Programs')) ($release.Shortcut + '.lnk')
$shortcut = (New-Object -ComObject WScript.Shell).CreateShortcut($startShortcut)
if ($shortcut.TargetPath -ne $app) { throw 'Unexpected D11 Start-menu target' }

function Read-Wait([scriptblock]$Read, [string]$Label, [int]$Seconds = 12) {
    $deadline = [DateTime]::UtcNow.AddSeconds($Seconds)
    do {
        $value = & $Read
        if ($value) { return $value }
        Start-Sleep -Milliseconds 80
    } until ([DateTime]::UtcNow -ge $deadline)
    throw "Did not observe $Label"
}
function Find-Node([string]$Id) {
    $condition = New-Object Windows.Automation.PropertyCondition(
        [Windows.Automation.AutomationElement]::AutomationIdProperty, $Id)
    $window.FindFirst([Windows.Automation.TreeScope]::Descendants, $condition)
}
function Invoke-Button([string]$Id) {
    $button = Read-Wait { $node = Find-Node $Id; if ($node -and $node.Current.IsEnabled) { $node } } $Id
    $button.GetCurrentPattern([Windows.Automation.InvokePattern]::Pattern).Invoke()
}

$previous = $env:CONTAINER_LAB_TEST_LIBRARY_ID
$proc = $null
try {
    $beforeRaw = & python -B $runner $root --build-record $BuildRecord --cancel-library $libraryId
    if ($LASTEXITCODE) { throw 'Could not seed disposable cancellation library' }
    $before = ($beforeRaw -join "`n") | ConvertFrom-Json
    if ($before.history_run_ids.Count -ne 1) { throw 'Expected one prior immutable run' }
    $env:CONTAINER_LAB_TEST_LIBRARY_ID = $libraryId
    Start-Process -FilePath $startShortcut
    $proc = Read-Wait {
        Get-Process ContainerLab -ErrorAction SilentlyContinue | Where-Object {
            $_.Path -eq $app -and $_.MainWindowHandle -ne [IntPtr]::Zero
        } | Select-Object -First 1
    } 'exact installed D11 window'
    $window = [Windows.Automation.AutomationElement]::FromHandle($proc.MainWindowHandle)
    $search = Read-Wait { Find-Node SearchLots } 'lot search'
    $search.GetCurrentPattern([Windows.Automation.ValuePattern]::Pattern).SetValue($before.name)
    $row = Read-Wait {
        $list = Find-Node LotList
        $itemType = New-Object Windows.Automation.PropertyCondition(
            [Windows.Automation.AutomationElement]::ControlTypeProperty, [Windows.Automation.ControlType]::ListItem)
        $list.FindFirst([Windows.Automation.TreeScope]::Descendants, $itemType)
    } 'seeded lot row'
    $row.GetCurrentPattern([Windows.Automation.SelectionItemPattern]::Pattern).Select()
    Invoke-Button OpenLot
    Read-Wait {
        $field = Find-Node DraftName
        if ($field) {
            $field.GetCurrentPattern([Windows.Automation.ValuePattern]::Pattern).Current.Value -eq $before.name
        }
    } 'loaded matching lot' | Out-Null
    Invoke-Button SolveSample
    $solver = Read-Wait {
        $rpc = Get-CimInstance Win32_Process -Filter "ParentProcessId=$($proc.Id)" |
            Where-Object {$_.Name -eq 'python.exe' -and $_.CommandLine -like '*--rpc*'} | Select-Object -First 1
        if ($rpc) {
            Get-CimInstance Win32_Process -Filter "ParentProcessId=$($rpc.ProcessId)" |
                Where-Object {$_.Name -eq 'python.exe' -and $_.CommandLine -like '*--solve*'} | Select-Object -First 1
        }
    } 'actual live solver child'
    Invoke-Button CancelSolve
    $status = Read-Wait {
        $node = Find-Node StatusText
        if ($node -and $node.Current.Name.StartsWith('Đã dừng lần tính')) { $node.Current.Name }
    } 'cancellation message'
    if (Get-Process -Id $solver.ProcessId -ErrorAction SilentlyContinue) { throw 'Solver remained active after cancellation' }
    $afterRaw = & python -B $runner $root --build-record $BuildRecord --cancel-library $libraryId --lot-id $before.lot_id
    if ($LASTEXITCODE) { throw 'Could not read cancellation library' }
    $after = ($afterRaw -join "`n") | ConvertFrom-Json
    if (($beforeRaw -join "`n") -cne ($afterRaw -join "`n")) { throw 'Cancellation changed draft or immutable history' }
    [ordered]@{ application_sha256 = $built.app_sha256; version = $built.version; scope = 'Installed D11 Start window with a separate synthetic library';
        shortcut = $release.Shortcut; library_relative_to_localappdata = "ContainerLabDesktop-$($release.Edition)/test-libraries/$libraryId"; live_solver_pid = $solver.ProcessId;
        solver_exited = $true; status = $status; prior = $before; after = $after } |
        ConvertTo-Json -Depth 8
} finally {
    $env:CONTAINER_LAB_TEST_LIBRARY_ID = $previous
    if ($proc -and !$proc.HasExited) {
        if (!$proc.CloseMainWindow() -or !$proc.WaitForExit(10000)) { throw 'D11 did not close normally after cancellation check' }
    }
}
