param([Parameter(Mandatory)][string]$BuildRecord)

$ErrorActionPreference='Stop'
Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes, System.Windows.Forms, System.Drawing
Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
using System.Text;
public static class D9ReviewWindow {
    [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
    [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr window,out int process);
    [DllImport("user32.dll",CharSet=CharSet.Unicode,EntryPoint="SendMessageW")] public static extern IntPtr Edit(IntPtr window,uint message,IntPtr wParam,IntPtr lParam);
    [DllImport("user32.dll",CharSet=CharSet.Unicode,EntryPoint="SendMessageW")] public static extern IntPtr Read(IntPtr window,uint message,IntPtr wParam,StringBuilder text);
    [DllImport("user32.dll",CharSet=CharSet.Unicode,EntryPoint="SendMessageW")] public static extern IntPtr Clear(IntPtr window,uint message,IntPtr wParam,string value);
    [DllImport("user32.dll")] public static extern bool PostMessage(IntPtr window,uint message,IntPtr wParam,IntPtr lParam);
}
'@
$uia=[Windows.Automation.AutomationElement]
$all=[Windows.Automation.Condition]::TrueCondition
$children=[Windows.Automation.TreeScope]::Children
$descendants=[Windows.Automation.TreeScope]::Descendants
$shell=New-Object -ComObject WScript.Shell
$shortcut=Join-Path ([Environment]::GetFolderPath('Programs')) 'Container Lab - Nhap hang.lnk'
$app=$shell.CreateShortcut($shortcut).TargetPath
$build=Get-Content -Raw -LiteralPath $BuildRecord | ConvertFrom-Json
$root=Join-Path $env:LOCALAPPDATA 'ContainerLabDesktop-D9'
$runId=[Guid]::NewGuid().ToString('N')
$tempData=Join-Path $root "test-libraries/$runId/data/library.sqlite3"
$fixtureRoot=(Resolve-Path -LiteralPath 'docs/reviews/desktop-d3/fixtures').Path
$oldId=$env:CONTAINER_LAB_TEST_LIBRARY_ID
$env:CONTAINER_LAB_TEST_LIBRARY_ID=$runId
$lot='Lot Test Cargo'
$evidence=[ordered]@{library_id=$runId; app_sha256=$build.app_sha256; installer_sha256=$build.installer_sha256; lot=$lot}
if ($app -notlike (Join-Path $root 'app/*') -or (Get-FileHash -LiteralPath $app).Hash -ne $build.app_sha256) { throw 'Start entry does not resolve the exact D9 package' }
if (Get-Process ContainerLab -ErrorAction SilentlyContinue | Where-Object Path -eq $app) { throw 'Exact D9 already running' }

function Await([scriptblock]$Read,[string]$Activity,[int]$Seconds=13) {
    $until=[DateTime]::UtcNow.AddSeconds($Seconds)
    do { $value=& $Read; if ($value) { return $value }; Start-Sleep -Milliseconds 90 } while ([DateTime]::UtcNow -lt $until)
    throw "Observation timed out: $Activity"
}
function Node([string]$Id) {
    $filter=[Windows.Automation.PropertyCondition]::new($uia::AutomationIdProperty,$Id)
    $window.FindFirst($descendants,$filter)
}
function Ready([string]$Id) { Await { $el=Node $Id; if($el -and $el.Current.IsEnabled){$el} } $Id }
function Name([string]$Id) { $el=Node $Id; if($el){$el.Current.Name} }
function Value([string]$Id) { (Ready $Id).GetCurrentPattern([Windows.Automation.ValuePattern]::Pattern).Current.Value }
function Key($Element,[string]$Keys) {
    [void]$shell.AppActivate($proc.Id)
    $childPid=0
    [void][D9ReviewWindow]::GetWindowThreadProcessId([D9ReviewWindow]::GetForegroundWindow(),[ref]$childPid)
    if($childPid -ne $proc.Id){throw 'Exact D9 did not receive keyboard focus'}
    if($Element){$Element.SetFocus()}
    [Windows.Forms.SendKeys]::SendWait($Keys)
}
function Press([string]$Id) { Key (Ready $Id) ' ' }
function Cell([int]$Row,[int]$Column) { (Ready CargoGrid).GetCurrentPattern([Windows.Automation.GridPattern]::Pattern).GetItem($Row,$Column) }
function Dialog([string]$Path) {
    $dialog=Await {
        (@($uia::RootElement.FindAll($children,$all))+@($window.FindAll($descendants,$all))) | Where-Object {
            $_.Current.ProcessId -eq $proc.Id -and $_.Current.ClassName -eq '#32770'
        } | Select-Object -First 1
    } 'native file dialog'
    $edit=$dialog.FindAll($descendants,$all) | Where-Object { $_.Current.ClassName -eq 'Edit' -and $_.Current.AutomationId -in @('1001','1148') } | Select-Object -First 1
    if (!$edit) { throw 'No native filename input found' }
    $handle=[IntPtr]$edit.Current.NativeWindowHandle
    [void][D9ReviewWindow]::Clear($handle,0xC,[IntPtr]::Zero,'')
    foreach($character in $Path.ToCharArray()){[void][D9ReviewWindow]::Edit($handle,0x102,[IntPtr][int]$character,[IntPtr]::Zero)}
    $entered=[Text.StringBuilder]::new(1024)
    [void][D9ReviewWindow]::Read($handle,0xD,[IntPtr]$entered.Capacity,$entered)
    if($entered.ToString() -ne $Path){throw 'Native filename entry differs'}
    $submit=$dialog.FindAll($descendants,$all) | Where-Object { $_.Current.AutomationId -eq '1' -and $_.Current.ClassName -eq 'Button' } | Select-Object -First 1
    if(!$submit -or ![D9ReviewWindow]::PostMessage([IntPtr]$submit.Current.NativeWindowHandle,0xF5,[IntPtr]::Zero,[IntPtr]::Zero)){throw 'Cannot submit native file dialog'}
}
function Read-StoredLot {
    $query='import json,pathlib,sqlite3,sys;db=sqlite3.connect(pathlib.Path(sys.argv[1]).as_uri()+"?mode=ro",uri=True); print(json.dumps(db.execute("select l.revision,l.draft_version,v.job from lots l join input_versions v on v.lot_id=l.id and v.version=l.draft_version where l.name=?",(sys.argv[2],)).fetchone()))'
    $raw=$query | python -B - $tempData $lot
    if($LASTEXITCODE){throw 'Cannot read synthetic D9 library'}
    return ($raw -join "`n")
}
function Paste($Text) {
    $clipboard=[Windows.Forms.Clipboard]
    $prior=$clipboard::GetDataObject()
    $backup=[Windows.Forms.DataObject]::new()
    $restore=$false
    if($prior){
        foreach($format in $prior.GetFormats($false)) {
            $item=$prior.GetData($format,$false)
            if($null -eq $item){throw 'Clipboard contents cannot be preserved'}
            if($item -is [IO.MemoryStream]){$item=[IO.MemoryStream]::new($item.ToArray())}
            if($item -is [Drawing.Image]){$item=$item.Clone()}
            $backup.SetData($format,$false,$item)
            $restore=$true
        }
    }
    try {
        $clipboard::SetText($Text)
        Key (Cell 0 0) '^v'
        Await { $msg=Name StatusText; if($msg -match 'Đã nhập danh sách'){$msg} } 'keyboard clipboard import' | Out-Null
    } finally {
        if($clipboard::ContainsText() -and $clipboard::GetText() -eq $Text){
            if($restore){$clipboard::SetDataObject($backup,$true,10,100)}else{$clipboard::Clear()}
        }
    }
}
function Import([string]$Name) {
    Press BrowseCargo
    Dialog (Join-Path $fixtureRoot $Name)
    $display=Await { $label=Node CargoSelectedFile; if($label -and $label.Current.Name -match [regex]::Escape($Name)){$label.Current.Name} } 'visible selected filename'
    Press ImportCargo
    return $display
}

try {
    Start-Process -FilePath $shortcut
    $proc=Await { Get-Process ContainerLab -ErrorAction SilentlyContinue|Where-Object {$_.Path -eq $app -and $_.MainWindowHandle -ne [IntPtr]::Zero}|Select-Object -First 1 } 'installed Start window'
    $window=$uia::FromHandle($proc.MainWindowHandle)
    Key (Ready LotName) $lot
    Press CreateLot
    Await { $field=Node DraftName; if($field -and $field.Current.IsEnabled){(Value DraftName) -eq $lot} } 'new cargo editor' | Out-Null
    $evidence.labels=@($window.FindAll($descendants,$all)|ForEach-Object {$_.Current.Name}|Where-Object {$_ -match 'Container|Tải.*kg|Kích thước|Bắt buộc'}|Select-Object -Unique)
    if(-not ($evidence.labels -match 'Tải.*kg')){throw 'Cargo editor did not expose its payload unit'}
    Key (Ready ContainerPreset) '{HOME}'
    Key (Ready DraftPayloadKg) '^a1200.125'
    Key (Ready GoalMode) '{END}'
    Paste ([IO.File]::ReadAllText((Join-Path $fixtureRoot 'paste-5.tsv')))
    $evidence.first_two_skus=@((Cell 0 0).Current.Name,(Cell 1 0).Current.Name)
    if(($evidence.first_two_skus -join ',') -ne '000211,000212'){throw 'Pasted SKU text or leading zeros changed'}
    Press SaveDraft
    Await { (Name StatusText) -eq 'Đã lưu bản nháp.' } 'save pasted revision' | Out-Null
    $before=Read-StoredLot
    $saved=$before|ConvertFrom-Json
    $evidence.initial_saved_revision=$saved[1]
    $savedJob=$saved[2]|ConvertFrom-Json
    if($savedJob.container.payload_kg -ne '1200.125' -or @($savedJob.cargo_units|Where-Object required).Count -ne 2){throw 'Payload decimal or required flags did not persist'}
    $table=@((Cell 0 0).Current.Name,(Cell 0 2).Current.Name,(Cell 1 0).Current.Name,(Cell 1 2).Current.Name)
    Write-Output 'D9 keyboard create, settings, paste, required flags and save passed'

    $evidence.invalid_files=[ordered]@{}
    foreach($file in 'invalid-middle.xlsx','invalid-middle.csv'){
        $filename=Import $file
        $expectedReason=if($file.EndsWith('.xlsx')){'ô số nguyên dương'}else{'số nguyên từ 1 đến 100'}
        $diagnostic=Await { $value=Name CargoError; if($value -match 'Dòng 3, cột C' -and $value -match $expectedReason){$value} } 'specific middle-row input error with column'
        $focus=Await { $current=$uia::FocusedElement; if($current.Current.AutomationId -in @('BrowseCargo','CargoImportPath')){$current.Current.AutomationId} } 'focus returns to first correctable input'
        $post=@((Cell 0 0).Current.Name,(Cell 0 2).Current.Name,(Cell 1 0).Current.Name,(Cell 1 2).Current.Name)
        if(($post -join '|') -ne ($table -join '|') -or (Read-StoredLot) -cne $before){throw 'Rejected import changed table or saved revision'}
        $evidence.invalid_files[$file]=[ordered]@{filename=$filename;diagnostic=$diagnostic;focus=$focus}
    }
    Write-Output 'D9 invalid native XLSX/CSV focus and atomicity passed'

    $evidence.corrected_filename=Import 'valid-100.xlsx'
    Await { $msg=Name StatusText; if($msg -match 'Đã nhập danh sách' -and !(Name CargoError)){$msg} } 'valid XLSX replaces draft' | Out-Null
    Press SaveDraft
    Await { (Name StatusText) -eq 'Đã lưu bản nháp.' } 'save corrected import' | Out-Null
    $corrected=Read-StoredLot|ConvertFrom-Json
    if([int]$corrected[1] -le [int]$saved[1]){throw 'Corrected workbook was not saved as new draft revision'}
    $evidence.corrected_revision=$corrected[1]
    Press SolveSample
    $evidence.saved_result=Await { $result=Name D7Summary; if($result -match '100\s*/\s*100'){$result} } 'native 100-carton result' 50
    $evidence.result_source=Name D7Notice
    if($evidence.result_source -notmatch ('phiên bản đã lưu '+$corrected[1]) -or $evidence.result_source -notmatch 'PACK-'){throw 'Result did not identify corrected saved revision'}
    ConvertTo-Json $evidence -Depth 7 | Set-Content -LiteralPath (Join-Path $PSScriptRoot 'independent-window.json') -Encoding utf8NoBOM
} finally {
    if ($proc -and !$proc.HasExited) {
        $windows=@($uia::RootElement.FindAll($children,$all))+@($window.FindAll($descendants,$all))
        $windows | Where-Object { $_.Current.ProcessId -eq $proc.Id -and $_.Current.NativeWindowHandle -ne $proc.MainWindowHandle -and $_.Current.ClassName -eq '#32770' } | Select-Object -First 1 | ForEach-Object {
            $_.GetCurrentPattern([Windows.Automation.WindowPattern]::Pattern).Close()
        }
        if(!$proc.HasExited){[void]$proc.CloseMainWindow();[void]$proc.WaitForExit(8000)}
    }
    $env:CONTAINER_LAB_TEST_LIBRARY_ID=$oldId
}
