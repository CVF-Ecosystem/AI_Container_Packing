param(
    [Parameter(Mandatory)][string]$Fixtures,
    [Parameter(Mandatory)][string]$Evidence
)

$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes
$fixtureRoot = (Resolve-Path -LiteralPath $Fixtures).Path
$shortcut = Join-Path ([Environment]::GetFolderPath('Programs')) 'Container Lab Desktop D2.lnk'
$shell = New-Object -ComObject WScript.Shell
$target = $shell.CreateShortcut($shortcut).TargetPath
if (!$target -or !(Test-Path -LiteralPath $target -PathType Leaf)) { throw 'D2 shortcut has no installed target.' }
$installedRoot = Join-Path $env:LOCALAPPDATA 'ContainerLabDesktop-D2'
if (!(Get-Item -LiteralPath $target).FullName.StartsWith($installedRoot + '\', [StringComparison]::OrdinalIgnoreCase)) {
    throw 'D2 shortcut points outside the D2 installation.'
}

$automation = [Windows.Automation.AutomationElement]
$descendants = [Windows.Automation.TreeScope]::Descendants
$processName = [IO.Path]::GetFileNameWithoutExtension($target)
$expected = Get-Content -Raw -LiteralPath (Join-Path $fixtureRoot 'expected.json') | ConvertFrom-Json
$process = $null

function Find-Control($id) {
    $condition = New-Object Windows.Automation.PropertyCondition($automation::AutomationIdProperty, $id)
    $element = $script:window.FindFirst($descendants, $condition)
    if (!$element) { throw "Control missing: $id" }
    return $element
}

function Wait-Until($condition, $description, $seconds = 30) {
    $until = [DateTime]::UtcNow.AddSeconds($seconds)
    do {
        $result = & $condition
        if ($result) { return $result }
        Start-Sleep -Milliseconds 100
    } while ([DateTime]::UtcNow -lt $until)
    throw "Timed out: $description"
}

function Import-Source($folder, $action, $requiredTokens) {
    $textBox = Find-Control 'ImportPath'
    $pathValue = $textBox.GetCurrentPattern([Windows.Automation.ValuePattern]::Pattern)
    $pathValue.SetValue((Join-Path $fixtureRoot $folder))
    $oldReport = (Find-Control 'ImportReport').Current.Name
    $button = Find-Control $action
    $button.GetCurrentPattern([Windows.Automation.InvokePattern]::Pattern).Invoke()
    $report = Wait-Until {
        $current = (Find-Control 'ImportReport').Current.Name
        if ((Find-Control $action).Current.IsEnabled -and $current -and $current -ne $oldReport) { $current }
    } "import $folder"
    foreach ($token in $requiredTokens) {
        if (!$report.Contains($token)) { throw "Missing $token in report: $report" }
    }
    return $report
}

$hashesBefore = @{}
foreach ($file in $expected.source_hashes.PSObject.Properties) {
    $path = Join-Path $fixtureRoot $file.Name
    $hash = (Get-FileHash -LiteralPath $path).Hash.ToLowerInvariant()
    if ($hash -ne $file.Value) { throw "Fixture changed before import: $path" }
    $hashesBefore[$file.Name] = $hash
}

try {
    $prior = Get-Process -Name $processName -ErrorAction SilentlyContinue | Where-Object Path -eq $target
    if ($prior) { throw 'Close the already running D2 candidate before independent verification.' }
    Start-Process -FilePath $shortcut
    $process = Wait-Until {
        Get-Process -Name $processName -ErrorAction SilentlyContinue | Where-Object {
            $_.Path -eq $target -and $_.MainWindowHandle -ne [IntPtr]::Zero
        } | Select-Object -First 1
    } 'installed D2 window'
    $script:window = $automation::FromHandle($process.MainWindowHandle)
    $d1First = Import-Source 'd1-copy' 'ImportD1' @('broken-d1.json')
    $zipFirst = Import-Source 'zip-copy' 'ImportLegacy' @('broken-zip.json')
    $d1Repeat = Import-Source 'd1-copy' 'ImportD1' @('broken-d1.json')
    $zipRepeat = Import-Source 'zip-copy' 'ImportLegacy' @('broken-zip.json')
    $conflict = Import-Source 'd1-conflict' 'ImportD1' @('acb94cd1002c4ac9ba06c621f70a245f.json')

    # The three localized counters are imported, skipped and conflicts, respectively.
    function Counters($report) {
        return @([regex]::Matches(($report -split "`n")[0], '\d+') | ForEach-Object { [int]$_.Value })
    }
    $d1Summary = Counters $d1First
    $zipSummary = Counters $zipFirst
    $d1Again = Counters $d1Repeat
    $zipAgain = Counters $zipRepeat
    $conflictSummary = Counters $conflict
    if ($d1Summary.Count -ne 3 -or $zipSummary.Count -ne 3 -or $d1Again.Count -ne 3 -or
        $zipAgain.Count -ne 3 -or $conflictSummary.Count -ne 3 -or $d1Again[0] -ne 0 -or
        $zipAgain[0] -ne 0 -or $conflictSummary[0] -ne 0 -or $conflictSummary[2] -ne 1) {
        throw "Import counters did not demonstrate idempotency and preserved conflict: $d1Repeat / $zipRepeat / $conflict"
    }
    $filesAfter = @(Get-ChildItem -LiteralPath $fixtureRoot -Recurse -File).Count - 1
    if ($filesAfter -ne $hashesBefore.Count) { throw 'Source file count changed during import.' }
    foreach ($name in $hashesBefore.Keys) {
        if ((Get-FileHash -LiteralPath (Join-Path $fixtureRoot $name)).Hash.ToLowerInvariant() -ne $hashesBefore[$name]) {
            throw "Source changed during import: $name"
        }
    }
    [ordered]@{
        executable = $target
        executableSha256 = (Get-FileHash -LiteralPath $target).Hash.ToLowerInvariant()
        sourceFileSha256 = $hashesBefore
        d1First = $d1First
        d1Repeat = $d1Repeat
        zipFirst = $zipFirst
        zipRepeat = $zipRepeat
        conflict = $conflict
        observedAt = (Get-Date -Format o)
    } | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath $Evidence -Encoding UTF8
} finally {
    if ($process -and !$process.HasExited -and (!$process.CloseMainWindow() -or !$process.WaitForExit(12000))) {
        throw 'Independent review window did not close normally.'
    }
}
