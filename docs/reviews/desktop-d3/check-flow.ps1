param([Parameter(Mandatory)][string]$EvidenceDirectory, [switch]$HelpersOnly)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes
$dir = (Resolve-Path $EvidenceDirectory).Path
$shortcut = Join-Path ([Environment]::GetFolderPath('Programs')) 'Container Lab Desktop.lnk'
$target = (New-Object -ComObject WScript.Shell).CreateShortcut($shortcut).TargetPath
if (!(Test-Path -LiteralPath $target -PathType Leaf)) { throw 'Missing D3 Start shortcut.' }
$uia = [Windows.Automation.AutomationElement]
$scope = [Windows.Automation.TreeScope]::Descendants
$lot = 'Lô D3 ' + (Get-Date -Format 'HHmmssfff')
function Open-App {
    $open = @(Get-Process ContainerLab -ErrorAction SilentlyContinue | Where-Object Path -eq $target)
    if ($open.Count) { throw 'D3 already has an active window.' }
    Start-Process -FilePath $shortcut
    $until = [DateTime]::UtcNow.AddSeconds(20)
    do {
        Start-Sleep -Milliseconds 150
        $proc = Get-Process ContainerLab -ErrorAction SilentlyContinue | Where-Object {
            $_.Path -eq $target -and $_.MainWindowHandle -ne [IntPtr]::Zero
        } | Select-Object -First 1
    } until ($proc -or [DateTime]::UtcNow -ge $until)
    if (!$proc) { throw 'D3 window did not open.' }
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
    throw "D3 workflow timed out: $description"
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
    if (!$proc.CloseMainWindow() -or !$proc.WaitForExit(10000)) { throw 'D3 did not close normally.' }
}
if ($HelpersOnly) { return }
$proc = Open-App
try {
    Enter-Value LotName $lot
    Click-Button CreateLot
    Await-Value { (Field-Value DraftName) -eq $lot } 'new lot' | Out-Null
    Enter-Value CargoImportPath (Resolve-Path (Join-Path $PSScriptRoot 'worker-cargo.csv')).Path
    Click-Button ImportCargo
    Await-Value {
        $grid=Ready 'CargoGrid'
        $condition=New-Object Windows.Automation.PropertyCondition($uia::ControlTypeProperty,[Windows.Automation.ControlType]::DataItem)
        $grid.FindAll($scope,$condition).Count -ge 2
    } 'CSV rows in grid' | Out-Null
    Await-Value { (Text-Value 'StatusText') -like '*nhập danh sách*' } 'completed CSV import' | Out-Null
    Click-Button SaveDraft
    Click-Button SolveSample
    $view = Await-Value {
        $el=Find-Id 'StatusText'; $status = $el.Current.Name
        $res=Find-Id 'ResultText'; $detail=if($res){$res.Current.Name}
        if ($detail -match '5\s*/\s*5' -and $detail -match '37\s*kg') { $detail }
        elseif ($status -match '5\s*/\s*5' -and $status -match '37\s*kg') { $status }
        elseif ($status -match 'Đã lưu lần tính') { $status }
    } 'saved solve'
    Add-Type -AssemblyName System.Drawing
    Add-Type -TypeDefinition 'using System; using System.Runtime.InteropServices; public class D3Capture { [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr window, IntPtr target, uint flags); }'
    $rect = $window.Current.BoundingRectangle
    $bitmap = New-Object Drawing.Bitmap([int]$rect.Width,[int]$rect.Height)
    $graphics = [Drawing.Graphics]::FromImage($bitmap)
    $dc = $graphics.GetHdc()
    try { $captured = [D3Capture]::PrintWindow($proc.MainWindowHandle,$dc,2) } finally { $graphics.ReleaseHdc($dc);$graphics.Dispose() }
    if ($captured) { $bitmap.Save((Join-Path $dir 'cargo-table.png'),[Drawing.Imaging.ImageFormat]::Png) }
    $bitmap.Dispose()
} finally { Close-App $proc }
[ordered]@{lot=$lot; target=$target; resultText=$view; expectedUnits=5; expectedMassKg=37} |
    ConvertTo-Json | Set-Content (Join-Path $dir 'worker-flow.json') -Encoding UTF8