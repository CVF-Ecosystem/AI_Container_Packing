param([Parameter(Mandatory)][string]$EvidenceDirectory)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes
$dir = (Resolve-Path -LiteralPath $EvidenceDirectory).Path
$shortcut = Join-Path ([Environment]::GetFolderPath('Programs')) 'Container Lab Desktop D1.lnk'
$shell = New-Object -ComObject WScript.Shell
$target = $shell.CreateShortcut($shortcut).TargetPath
if (-not (Test-Path -LiteralPath $target -PathType Leaf)) { throw 'Start shortcut has no installed target.' }
$lot = 'Lô sáng ' + (Get-Date -Format 'yyyyMMdd-HHmmss')
$uia = [Windows.Automation.AutomationElement]
$descendants = [Windows.Automation.TreeScope]::Descendants
function Open-Desktop {
    $before = @(Get-Process -Name ([IO.Path]::GetFileNameWithoutExtension($target)) -ErrorAction SilentlyContinue)
    if ($before.Count) { throw 'Close the existing desktop test instance before starting verification.' }
    Start-Process -FilePath $shortcut
    $until = [datetime]::UtcNow.AddSeconds(20)
    do {
        Start-Sleep -Milliseconds 200
        $proc = Get-Process -Name ([IO.Path]::GetFileNameWithoutExtension($target)) -ErrorAction SilentlyContinue |
            Where-Object { $_.MainWindowHandle -ne [IntPtr]::Zero -and $_.Path -eq $target } | Select-Object -First 1
    } until ($proc -or [datetime]::UtcNow -ge $until)
    if (-not $proc) { throw 'Installed main window did not open.' }
    $script:window = $uia::FromHandle($proc.MainWindowHandle)
    return $proc
}
function Find-Control($property, $value) {
    $condition = New-Object Windows.Automation.PropertyCondition($property, $value)
    $element = $window.FindFirst($descendants, $condition)
    if (-not $element) { throw "Control missing: $value" }
    return $element
}
function Control($id) { Find-Control $uia::AutomationIdProperty $id }
function Invoke-Control($id) {
    (Control $id).GetCurrentPattern([Windows.Automation.InvokePattern]::Pattern).Invoke()
}
function Read-Result {
    $until = [datetime]::UtcNow.AddSeconds(85)
    do {
        Start-Sleep -Milliseconds 300
        $message = (Control 'ResultText').Current.Name
        if ($message -match '5\s*/\s*5' -and $message -match '54([.,]0+)?\s*kg') { return $message }
    } until ([datetime]::UtcNow -ge $until)
    throw "Unexpected solve result: $message"
}
function Close-Desktop($proc) {
    if (-not $proc.CloseMainWindow() -or -not $proc.WaitForExit(12000)) { throw 'Window did not exit normally.' }
}
$proc = Open-Desktop
try {
    (Control 'LotName').GetCurrentPattern([Windows.Automation.ValuePattern]::Pattern).SetValue($lot)
    Invoke-Control 'CreateLot'
    Invoke-Control 'SolveSample'
    $first = Read-Result
} finally { Close-Desktop $proc }
$proc = Open-Desktop
try {
    $list = Control 'LotList'
    $condition = New-Object Windows.Automation.PropertyCondition($uia::ControlTypeProperty, [Windows.Automation.ControlType]::ListItem)
    $items = $list.FindAll($descendants, $condition)
    $selected = $false
    foreach ($item in $items) {
        $name = $item.Current.Name
        $label = $item.FindFirst($descendants, (New-Object Windows.Automation.PropertyCondition($uia::NameProperty,$lot)))
        if ($name -like "*$lot*" -or $label) {
            $item.GetCurrentPattern([Windows.Automation.SelectionItemPattern]::Pattern).Select()
            $selected = $true
            break
        }
    }
    if (-not $selected) { throw "Saved lot missing after restart: $lot" }
    $reopened = Read-Result
    if ($first -ne $reopened) { throw 'Reopened result differs.' }
    $folder = Join-Path $env:LOCALAPPDATA 'ContainerLabDesktop-D1/data/lots'
    $file = @(Get-ChildItem -File $folder | Where-Object {
        (Get-Content -Raw -Encoding UTF8 $_.FullName | ConvertFrom-Json).name -eq $lot
    })
    if ($file.Count -ne 1) { throw 'Saved lot identity is ambiguous.' }
    $previousHash = (Get-FileHash -LiteralPath $file[0].FullName).Hash
    $shot = Join-Path $dir 'desktop-result.png'
    Add-Type -AssemblyName System.Drawing
    Add-Type -TypeDefinition 'using System; using System.Runtime.InteropServices; public class CaptureD1 { [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr window, IntPtr target, uint flags); }'
    $rect = $window.Current.BoundingRectangle
    $bitmap = New-Object Drawing.Bitmap([int]$rect.Width,[int]$rect.Height)
    $graphics = [Drawing.Graphics]::FromImage($bitmap)
    $dc = $graphics.GetHdc()
    try { $captured = [CaptureD1]::PrintWindow($proc.MainWindowHandle,$dc,2) } finally { $graphics.ReleaseHdc($dc);$graphics.Dispose() }
    if ($captured) { $bitmap.Save($shot,[Drawing.Imaging.ImageFormat]::Png) }
    $bitmap.Dispose()
    Invoke-Control 'SolveSample'
    $deadline = [datetime]::UtcNow.AddSeconds(4)
    $worker = $null
    do {
        $worker = Get-Process python -ErrorAction SilentlyContinue | Where-Object { $_.Path -like "$env:LOCALAPPDATA\ContainerLabDesktop-D1\*" } | Select-Object -First 1
    } until ($worker -or [datetime]::UtcNow -gt $deadline)
    if (-not $worker) { throw 'Did not observe active bundled solver before close.' }
} finally { Close-Desktop $proc }
Start-Sleep -Milliseconds 500
$left = @(Get-Process python -ErrorAction SilentlyContinue | Where-Object { $_.Path -like "$env:LOCALAPPDATA\ContainerLabDesktop-D1\*" })
if ($left.Count -or (Get-FileHash -LiteralPath $file[0].FullName).Hash -ne $previousHash) {throw 'Interrupted rerun left a process or changed the saved lot.'}
[ordered]@{interruptWorkerPid=$worker.Id; remainingWorkers=$left.Count; retainedFileSha256=$previousHash; savedLotPath=$file[0].FullName; lot=$lot; shortcut=$shortcut; executable=$target; first=$first; reopened=$reopened; observedAt=(Get-Date -Format o)} |
    ConvertTo-Json | Set-Content -LiteralPath (Join-Path $dir 'desktop-flow.json') -Encoding UTF8
