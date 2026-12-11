param([Parameter(Mandatory)][string]$Evidence)

$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes
$shortcut = Join-Path ([Environment]::GetFolderPath('Programs')) 'Container Lab Desktop D2.lnk'
$target = (New-Object -ComObject WScript.Shell).CreateShortcut($shortcut).TargetPath
$automation = [Windows.Automation.AutomationElement]
$descendants = [Windows.Automation.TreeScope]::Descendants
$parentName = 'D2 Review ' + (Get-Date -Format 'HHmmssfff')
$cloneName = "$parentName clone"

function Wait-Value($check, $description, $seconds = 35) {
    $until = [DateTime]::UtcNow.AddSeconds($seconds)
    do {
        $value = & $check
        if ($value) { return $value }
        Start-Sleep -Milliseconds 120
    } while ([DateTime]::UtcNow -lt $until)
    throw "Timed out: $description"
}
function Open-Window {
    if (Get-Process ContainerLab -ErrorAction SilentlyContinue | Where-Object Path -eq $target) {
        throw 'Close any other running D2 candidate before review.'
    }
    Start-Process -FilePath $shortcut
    $process = Wait-Value {
        Get-Process ContainerLab -ErrorAction SilentlyContinue | Where-Object {
            $_.Path -eq $target -and $_.MainWindowHandle -ne [IntPtr]::Zero
        } | Select-Object -First 1
    } 'D2 Start shortcut'
    $script:window = $automation::FromHandle($process.MainWindowHandle)
    return $process
}
function Close-Window($process) {
    if (!$process.CloseMainWindow() -or !$process.WaitForExit(10000)) { throw 'D2 did not close normally.' }
}
function Find-Id($id) {
    $condition = New-Object Windows.Automation.PropertyCondition($automation::AutomationIdProperty, $id)
    $script:window.FindFirst($descendants, $condition)
}
function Ready($id) {
    Wait-Value { $element = Find-Id $id; if ($element -and $element.Current.IsEnabled) { $element } } $id
}
function Edit($id, $value) {
    (Ready $id).GetCurrentPattern([Windows.Automation.ValuePattern]::Pattern).SetValue($value)
}
function Read-Field($id) {
    (Ready $id).GetCurrentPattern([Windows.Automation.ValuePattern]::Pattern).Current.Value
}
function Read-Text($id) { (Find-Id $id).Current.Name }
function Click($id) { (Ready $id).GetCurrentPattern([Windows.Automation.InvokePattern]::Pattern).Invoke() }
function Items($id) {
    $condition = New-Object Windows.Automation.PropertyCondition($automation::ControlTypeProperty,
        [Windows.Automation.ControlType]::ListItem)
    (Ready $id).FindAll($descendants, $condition)
}
function Choose($element) { $element.GetCurrentPattern([Windows.Automation.SelectionItemPattern]::Pattern).Select() }
function Current-Lot {
    $title = Read-Text CurrentLot
    if ($title -match '([a-f0-9]{8})$') { return $Matches[1] }
}
function Create-Lot($nextPayload) {
    $initial = Read-Text CurrentLot
    Edit LotName $parentName
    Click CreateLot
    Wait-Value { (Read-Text CurrentLot) -ne $initial -and (Read-Field DraftName) -eq $parentName } 'new lot identity' | Out-Null
    $id = Current-Lot
    if (!$id) { throw 'The new lot has no visible identity.' }
    Edit DraftPayloadKg $nextPayload
    Click SaveDraft
    Ready SolveSample | Out-Null
    return $id
}
function Select-Lot($id, $payload, $historyCount) {
    $short = $id.Substring(0, 8)
    $item = Wait-Value {
        $hit = @(Items LotList | Where-Object {
            $row = $_
            @($row.FindAll($descendants, [Windows.Automation.Condition]::TrueCondition) |
                Where-Object { $_.Current.Name -like "*$short*" }).Count -gt 0
        })
        if ($hit.Count -eq 1) { $hit[0] }
    } "lot $id"
    Choose $item
    Wait-Value {
        (Current-Lot) -eq $id -and [decimal](Read-Field DraftPayloadKg) -eq $payload -and
            @(Items RunList).Count -eq $historyCount
    } "lot $id payload $payload and $historyCount stored runs" | Out-Null
}
function Solve-At($payload, $success) {
    Click SolveSample
    $expect = "(?m)\b$payload(?:[.,]0+)?\s*kg"
    Wait-Value {
        $view = Read-Text ResultText
        if (!$view -or $view -notmatch $expect) { return }
        if ($success -and $view -match '5\s*/\s*5' -and $view -match '54(?:[.,]0+)?\s*kg') { return $view }
        if (!$success -and $view -notmatch '5\s*/\s*5' -and $view -match '54(?:[.,]0+)?\s*kg') { return $view }
    } "solve for payload $payload success=$success" 60
}

$process = Open-Window
try {
    $a = Create-Lot '97'
    $firstRun = Solve-At 97 $true
    $b = Create-Lot '131'
    if ($a -eq $b) { throw 'Duplicate-name lots reused an ID.' }
    Edit SearchLots $parentName
    Wait-Value { @(Items LotList).Count -eq 2 } 'find both same-name lots' | Out-Null
    Select-Lot $a 97 1
    Edit DraftPayloadKg '120'
    Click SaveDraft
    $secondRun = Solve-At 120 $true
    if ($secondRun -eq $firstRun) { throw 'Distinct revisions returned identical run views.' }
    Edit DraftPayloadKg '53'
    Click SaveDraft
    $failedRun = Solve-At 53 $false
    $old = @(Items RunList)[-1]
    Choose $old
    $historicalRun = Wait-Value { $text = Read-Text ResultText; if ($text -eq $firstRun) { $text } } 'exact first view retained after failure'
    Select-Lot $b 131 0
    Select-Lot $a 53 3
    Edit DraftName $cloneName
    Click CloneLot
    Wait-Value { (Read-Field DraftName) -eq $cloneName -and (Current-Lot) -ne $a } 'clone identity' | Out-Null
    $clone = Current-Lot
    if ($clone -eq $b -or @(Items RunList).Count -ne 0 -or [decimal](Read-Field DraftPayloadKg) -ne 53) {
        throw 'Clone did not copy the source draft into a separate empty-history lot.'
    }
    Edit DraftPayloadKg '173'
    Click SaveDraft
    Ready SaveDraft | Out-Null
    Select-Lot $a 53 3
} finally { Close-Window $process }

$process = Open-Window
try {
    Edit SearchLots $parentName
    Wait-Value { @(Items LotList).Count -eq 3 } 'three visible related lots after restart' | Out-Null
    Select-Lot $b 131 0
    Select-Lot $clone 173 0
    Select-Lot $a 53 3
    Choose (@(Items RunList)[-1])
    Wait-Value { (Read-Text ResultText) -eq $firstRun } 'reopen selected first result after restart' | Out-Null
} finally { Close-Window $process }

[ordered]@{
    executableSha256 = (Get-FileHash -LiteralPath $target).Hash.ToLowerInvariant()
    sharedName = $parentName
    firstLot = @{ displayedId = $a; draftPayload = 53; historyCount = 3 }
    distinctSameNameLot = @{ displayedId = $b; draftPayload = 131; historyCount = 0 }
    clone = @{ displayedId = $clone; name = $cloneName; draftPayload = 173; historyCount = 0 }
    firstRun = $firstRun
    secondRun = $secondRun
    failedRun = $failedRun
    historicalRunAfterFailureAndRestart = $historicalRun
    observedAt = (Get-Date -Format o)
} | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath $Evidence -Encoding UTF8
