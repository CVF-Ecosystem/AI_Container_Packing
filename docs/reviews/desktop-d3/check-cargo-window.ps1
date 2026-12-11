param([Parameter(Mandatory)][string]$Fixtures)
$ErrorActionPreference='Stop'
. (Join-Path $PSScriptRoot 'check-flow.ps1') -EvidenceDirectory $PSScriptRoot -HelpersOnly
Add-Type -AssemblyName System.Windows.Forms, System.Drawing
Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
public static class CargoTestWindow {
    [DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr h, IntPtr after, int x,int y,int w,int height,uint flags);
    [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
    [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
    [DllImport("user32.dll")] public static extern IntPtr SetThreadDpiAwarenessContext(IntPtr awareness);
    [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr h, out int processId);
    [DllImport("user32.dll")] public static extern uint GetDpiForWindow(IntPtr h);
    [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h, IntPtr dc, uint flags);
}
'@
function Keys($keys) {
    $owner=0
    [void][CargoTestWindow]::GetWindowThreadProcessId([CargoTestWindow]::GetForegroundWindow(),[ref]$owner)
    if ($owner -ne $proc.Id) {
        [void](New-Object -ComObject WScript.Shell).AppActivate($proc.Id)
        Start-Sleep -Milliseconds 250
        [void][CargoTestWindow]::GetWindowThreadProcessId([CargoTestWindow]::GetForegroundWindow(),[ref]$owner)
    }
    if ($owner -ne $proc.Id) { throw "Test window lost foreground before $keys." }
    [Windows.Forms.SendKeys]::SendWait($keys)
    Start-Sleep -Milliseconds 120
}
function Read-Current {
    $db = Join-Path $env:LOCALAPPDATA 'ContainerLabDesktop-D2/data/library.sqlite3'
    $code = 'import pathlib,sqlite3,sys,json; c=sqlite3.connect(pathlib.Path(sys.argv[1]).as_uri()+"?mode=ro",uri=True);r=c.execute("SELECT revision,draft_version FROM lots WHERE name=?",(sys.argv[2],)).fetchone();print(json.dumps(r))'
    $value = $code | python -B - $db $lot
    if ($LASTEXITCODE) { throw 'Failed to inspect saved version.' }
    return $value
}
function Import-Table($file) {
    Enter-Value CargoImportPath (Join-Path $Fixtures $file)
    Click-Button ImportCargo
    Start-Sleep -Milliseconds 400
    Ready ImportCargo | Out-Null
}
function Grid-Cell($row,$column) {
    (Ready CargoGrid).GetCurrentPattern([Windows.Automation.GridPattern]::Pattern).GetItem($row,$column)
}
function Grid-Edit($row,$column,$text) {
    (Grid-Cell $row $column).SetFocus()
    Keys '{F2}'
    Keys '^a'
    Keys $text
    Keys '{ENTER}'
}
function Paste-Fixture {
    $clip=[Windows.Forms.Clipboard]
    $source=$clip::GetDataObject()
    $backup=New-Object Windows.Forms.DataObject
    $had=$false
    if ($source) {
        foreach($format in $source.GetFormats($false)){
            $item=$source.GetData($format,$false)
            if($null -eq $item){throw 'A clipboard format could not be preserved.'}
            if($item -is [IO.MemoryStream]){$item=[IO.MemoryStream]::new($item.ToArray())}
            if($item -is [Drawing.Image]){$item=$item.Clone()}
            $backup.SetData($format,$false,$item)
            $had=$true
        }
    }
    $tsv=[IO.File]::ReadAllText((Resolve-Path (Join-Path $Fixtures 'paste-5.tsv')).Path)
    try {
        $clip::SetText($tsv)
        (Grid-Cell 0 0).SetFocus()
        Keys '^v'
        Await-Value { (Text-Value StatusText) -match 'nhập danh sách|dán' } 'pasted TSV' | Out-Null
    } finally {
        if($clip::ContainsText() -and $clip::GetText() -eq $tsv){
            if($had){$clip::SetDataObject($backup,$true,10,100)}else{$clip::Clear()}
        }
    }
}
$lot = "D3-" + (Get-Date -Format "yyyyMMddHHmmssfff")
$proc=Open-App
$priorDpi=[CargoTestWindow]::SetThreadDpiAwarenessContext([IntPtr](-4))
try {
    [void][CargoTestWindow]::SetWindowPos($proc.MainWindowHandle,[IntPtr]::Zero,25,25,1366,768,0x0040)
    [void][CargoTestWindow]::SetForegroundWindow($proc.MainWindowHandle)
    $dpi=[CargoTestWindow]::GetDpiForWindow($proc.MainWindowHandle)
    $rect=$window.Current.BoundingRectangle
    if($dpi -ne 120 -or $rect.Width -ne 1366 -or $rect.Height -ne 768){throw "Unexpected window: $rect / $dpi"}
    Enter-Value LotName $lot
    $lot=Field-Value LotName
    Click-Button CreateLot
    Await-Value { (Field-Value DraftName) -eq $lot } 'lot creation' | Out-Null
    $visible=@{}
    foreach($id in 'CargoGrid','ContainerPreset','DraftPayloadKg','SolveSample'){
        $c=Ready $id
        $bounds=$c.Current.BoundingRectangle
        if($c.Current.IsOffscreen -or !$rect.Contains($bounds) -or $bounds.Width -lt 10){throw "$id is outside target viewport."}
        $visible[$id]=$bounds.ToString()
    }
    (Ready GoalMode).SetFocus()
    Keys '{END}'
    Paste-Fixture
    Grid-Edit 0 2 '4'
    Click-Button SaveDraft
    Await-Value { (Text-Value StatusText) -eq 'Đã lưu bản nháp.' } 'paste + edited quantity committed' | Out-Null
    $goodVersion=Read-Current
    if ((ConvertFrom-Json $goodVersion)[1] -lt 2) {throw 'Pasted revision was not saved.'}
    Close-App $proc
    $proc=Open-App
    [void][CargoTestWindow]::SetWindowPos($proc.MainWindowHandle,[IntPtr]::Zero,25,25,1366,768,0x0040)
    [void][CargoTestWindow]::SetForegroundWindow($proc.MainWindowHandle)
    Enter-Value SearchLots $lot
    $hit=Await-Value { $hits=@(Items LotList);if($hits.Count -eq 1){$hits[0]} } 'one matching lot on restart'
    Select-Item $hit
    Await-Value { (Grid-Cell 0 2).Current.Name -eq '4' -and (Grid-Cell 1 2).Current.Name -eq '3' } 'reopen edited pasted cells' | Out-Null
    $oldCells=@((Grid-Cell 0 0).Current.Name,(Grid-Cell 0 2).Current.Name,(Grid-Cell 1 0).Current.Name,(Grid-Cell 1 2).Current.Name)
    $errors=@{}
    foreach($file in 'invalid-middle.csv','invalid-middle.xlsx'){
        Import-Table $file
        $msg=Await-Value { $m=Text-Value CargoError; if($m -match '3' -and $m -match 'quantity|số lượng'){ $m } } "$file field error"
        Ready ImportCargo | Out-Null
        $cells=@((Grid-Cell 0 0).Current.Name,(Grid-Cell 0 2).Current.Name,(Grid-Cell 1 0).Current.Name,(Grid-Cell 1 2).Current.Name)
        if (($cells -join '|') -ne ($oldCells -join '|') -or $msg -notmatch 'cột C') {throw 'Failed import altered table or omitted the column.'}
        if ((Read-Current) -ne $goodVersion) {throw "$file mutated the saved lot."}
        $errors[$file]=$msg
    }
    $expander = $window.FindAll($scope,[Windows.Automation.Condition]::TrueCondition) | Where-Object { $_.Current.ControlType -eq [Windows.Automation.ControlType]::Group -and $_.Current.Name -like 'Độ phồng*' } | Select-Object -First 1
    if (!$expander) { throw 'Advanced options disclosure missing.' }
    $expand=$expander.GetCurrentPattern([Windows.Automation.ExpandCollapsePattern]::Pattern)
    $expand.Expand()
    $advanced=@{}
    foreach($id in 'DimensionMode','BulgeFaces','ReserveFaces','ApplyAdvanced'){
        $el=Ready $id
        if ($el.Current.IsOffscreen) {throw "$id unavailable"}
        $advanced[$id]=$el.Current.BoundingRectangle.ToString()
    }
    $expand.Collapse()
    Click-Button SaveDraft
    Await-Value { !(Text-Value CargoError) -and (Text-Value StatusText) -eq 'Đã lưu bản nháp.' } 'clear prior file error' | Out-Null
    Grid-Edit 0 2 '0'
    Await-Value { (Grid-Cell 0 2).Current.Name -eq '0' } 'keyboard set zero quantity' | Out-Null
    Click-Button SaveDraft
    Start-Sleep -Milliseconds 500
    if((Read-Current) -ne $goodVersion){throw 'Invalid grid save changed lot.'}
    $invalidGrid=Await-Value { $msg=Text-Value CargoError; if ($msg -match 'Dòng 1' -and $msg -match 'số lượng'){$msg} } 'inline row 1 quantity validation'
    $invalidVersion=Read-Current
    Click-Button SolveSample
    Ready SolveSample | Out-Null
    if((Read-Current) -ne $invalidVersion){throw 'Invalid inline solve mutated draft.'}
    Grid-Edit 0 2 '4'
    Import-Table 'valid-100.xlsx'
    Await-Value { (Text-Value StatusText) -like '*nhập danh sách*' -and !(Text-Value CargoError) } '100-unit workbook preview' | Out-Null
    (Ready SolveSample).SetFocus()
    Keys ' '
    $summary=Await-Value { $m=Text-Value ResultText; if($m -match '100\s*/\s*100'){$m} } 'real 100-unit result'
    $result=[ordered]@{ advancedControls=$advanced; savedAndReopenedCells=$oldCells; lot=$lot; executable=$target; sha256=(Get-FileHash $target).Hash; dpi=$dpi; bounds=$rect.ToString(); controls=$visible; invalidFiles=$errors; invalidGrid=$invalidGrid; retainedVersion=$goodVersion; summary=$summary }
    $result | ConvertTo-Json | Set-Content -Encoding UTF8 (Join-Path $dir 'window-acceptance.json')
} finally {
    [void][CargoTestWindow]::SetThreadDpiAwarenessContext($priorDpi)
    Close-App $proc
}
