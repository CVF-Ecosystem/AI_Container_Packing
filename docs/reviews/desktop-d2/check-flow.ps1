param([Parameter(Mandatory)][string]$EvidenceDirectory)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes
$dir = (Resolve-Path $EvidenceDirectory).Path
$shortcut = Join-Path ([Environment]::GetFolderPath('Programs')) 'Container Lab Desktop D2.lnk'
$target = (New-Object -ComObject WScript.Shell).CreateShortcut($shortcut).TargetPath
if (!(Test-Path -LiteralPath $target -PathType Leaf)) { throw 'Missing D2 Start shortcut.' }
$uia = [Windows.Automation.AutomationElement]
$scope = [Windows.Automation.TreeScope]::Descendants
$lot = 'Lô D2 ' + (Get-Date -Format 'HHmmssfff')
function Open-App {
    $open = @(Get-Process ContainerLab -ErrorAction SilentlyContinue | Where-Object Path -eq $target)
    if ($open.Count) { throw 'D2 already has an active window.' }
    Start-Process -FilePath $shortcut
    $until = [DateTime]::UtcNow.AddSeconds(20)
    do {
        Start-Sleep -Milliseconds 150
        $proc = Get-Process ContainerLab -ErrorAction SilentlyContinue | Where-Object {
            $_.Path -eq $target -and $_.MainWindowHandle -ne [IntPtr]::Zero
        } | Select-Object -First 1
    } until ($proc -or [DateTime]::UtcNow -ge $until)
    if (!$proc) { throw 'D2 window did not open.' }
    $script:window = $uia::FromHandle($proc.MainWindowHandle)
    return $proc
}
function Find-Id($id) {
    $condition = New-Object Windows.Automation.PropertyCondition($uia::AutomationIdProperty,$id)
    $window.FindFirst($scope,$condition)
}
function Await-Value([scriptblock]$read,[string]$description) {
    $until = [DateTime]::UtcNow.AddSeconds(50)
    do {
        $value = & $read
        if ($value) { return $value }
        Start-Sleep -Milliseconds 180
    } while ([DateTime]::UtcNow -lt $until)
    throw "D2 workflow timed out: $description"
}
function Ready($id) { Await-Value { $el = Find-Id $id; if ($el -and $el.Current.IsEnabled) { $el } } $id }
function Enter-Value($id,$text) {
    (Ready $id).GetCurrentPattern([Windows.Automation.ValuePattern]::Pattern).SetValue($text)
}
function Click-Button($id) {
    (Ready $id).GetCurrentPattern([Windows.Automation.InvokePattern]::Pattern).Invoke()
}
function Text-Value($id) { (Find-Id $id).Current.Name }
function Field-Value($id) { (Ready $id).GetCurrentPattern([Windows.Automation.ValuePattern]::Pattern).Current.Value }
function Items($id) {
    $condition = New-Object Windows.Automation.PropertyCondition($uia::ControlTypeProperty,[Windows.Automation.ControlType]::ListItem)
    (Ready $id).FindAll($scope,$condition)
}
function Select-Item($el) { $el.GetCurrentPattern([Windows.Automation.SelectionItemPattern]::Pattern).Select() }
function Close-App($proc) {
    if (!$proc.CloseMainWindow() -or !$proc.WaitForExit(10000)) { throw 'D2 did not close normally.' }
}
$proc = Open-App
try {
    Enter-Value LotName $lot
    Click-Button CreateLot
    Await-Value { (Field-Value DraftName) -eq $lot } 'created lot' | Out-Null
    Click-Button SolveSample
    $first = Await-Value { $s = Text-Value ResultText; if ($s -match '5\s*/\s*5' -and $s -match '54\s*kg') { $s } } 'first 5/5 and 54 kg'
    Enter-Value DraftPayloadKg '200'
    Click-Button SaveDraft
    Click-Button SolveSample
    Await-Value { @(Items RunList).Count -eq 2 } 'two stored runs' | Out-Null
    $runs = @(Items RunList)
    Select-Item $runs[-1]
    $old = Await-Value { $s = Text-Value ResultText; if ($s -match '5\s*/\s*5' -and $s -match '1[., ]?000\s*kg') { $s } } 'historical run'
    Add-Type -AssemblyName System.Drawing
    Add-Type -TypeDefinition 'using System; using System.Runtime.InteropServices; public class D2Capture { [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr window, IntPtr target, uint flags); }'
    $rect = $window.Current.BoundingRectangle
    $bitmap = New-Object Drawing.Bitmap([int]$rect.Width,[int]$rect.Height)
    $graphics = [Drawing.Graphics]::FromImage($bitmap)
    $dc = $graphics.GetHdc()
    try { $captured = [D2Capture]::PrintWindow($proc.MainWindowHandle,$dc,2) } finally { $graphics.ReleaseHdc($dc);$graphics.Dispose() }
    if ($captured) { $bitmap.Save((Join-Path $dir 'desktop-library.png'),[Drawing.Imaging.ImageFormat]::Png) }
    $bitmap.Dispose()
} finally { Close-App $proc }
$proc = Open-App
try {
    Enter-Value SearchLots $lot
    $item = Await-Value { $hits = @(Items LotList); if ($hits.Count -eq 1) { $hits[0] } } 'search after restart'
    Select-Item $item
    Await-Value { (Field-Value DraftName) -eq $lot -and @(Items RunList).Count -eq 2 } 'persistent history' | Out-Null
    $payload = Field-Value DraftPayloadKg
    if ([decimal]$payload -ne 200) { throw 'Draft payload not preserved.' }
} finally { Close-App $proc }
[ordered]@{lot=$lot; target=$target; first=$first; historical=$old; runsAfterRestart=2; draftPayloadAfterRestart=$payload} |
    ConvertTo-Json | Set-Content (Join-Path $dir 'worker-flow.json') -Encoding UTF8
