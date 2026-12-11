param([ValidateSet('open','normal','compare','lifecycle','omitted','added')][string]$Stage='normal')
$ErrorActionPreference='Stop'
. (Join-Path $PSScriptRoot '../desktop-d3/check-flow.ps1') -HelpersOnly -EvidenceDirectory $PSScriptRoot
Add-Type -AssemblyName System.Windows.Forms,System.Drawing
Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;
public static class D4Capture {
    [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr hwnd, IntPtr hdc, uint flags);
    [DllImport("user32.dll")] public static extern IntPtr SetThreadDpiAwarenessContext(IntPtr context);
}
"@
[void][D4Capture]::SetThreadDpiAwarenessContext([IntPtr](-4))
function Capture-Window($element,$file){
    $rect=$element.Current.BoundingRectangle
    $bmp=[Drawing.Bitmap]::new([int]$rect.Width,[int]$rect.Height)
    $g=[Drawing.Graphics]::FromImage($bmp)
    $dc=$g.GetHdc()
    try {$captured=[D4Capture]::PrintWindow([IntPtr]$element.Current.NativeWindowHandle,$dc,2)}
    finally{$g.ReleaseHdc($dc);$g.Dispose()}
    try {if(!$captured){throw 'Window capture failed.'}; $bmp.Save((Join-Path $dir $file),[Drawing.Imaging.ImageFormat]::Png)}
    finally{$bmp.Dispose()}
}
function Open-Lot($name){
    Enter-Value SearchLots $name
    $item=Await-Value {Items LotList | Where-Object {($_.Current.Name -like "*$name*") -or ((Window-Text $_) -like "*$name*")} | Select-Object -First 1} "lot $name"
    Select-Item $item
    Await-Value { (Field-Value DraftName) -eq $name } 'matching lot opened' | Out-Null
    Ready SolveSample | Out-Null
}
function Window-Text($element){
    @($element.FindAll($scope,(New-Object Windows.Automation.PropertyCondition($uia::ControlTypeProperty,[Windows.Automation.ControlType]::Text))) | ForEach-Object {$_.Current.Name} | Where-Object {$_})
}
function Result-Window {
    Await-Value {
        $c=$window.FindAll($scope,(New-Object Windows.Automation.PropertyCondition($uia::ControlTypeProperty,[Windows.Automation.ControlType]::Window))) | Where-Object { $_.Current.Name -eq 'Kết quả xếp hàng' -and $_.Current.ProcessId -eq $proc.Id } | Select-Object -First 1
        if(!$c){$c=$uia::RootElement.FindAll([Windows.Automation.TreeScope]::Children,[Windows.Automation.Condition]::TrueCondition) | Where-Object { $_.Current.ProcessId -eq $proc.Id -and $_.Current.Name -eq 'Kết quả xếp hàng' } | Select-Object -First 1}
        $c
    } 'installed results window'
}
function Verify-TestExe {
    $build=Get-Content (Join-Path $dir 'build.json') -Raw | ConvertFrom-Json
    if($build.app_sha256 -ne (Get-FileHash $target).Hash){throw 'Shortcut does not launch this D4 build.'}
}
function Owned-Id($owner,$id) {
    $owner.FindFirst($scope,(New-Object Windows.Automation.PropertyCondition($uia::AutomationIdProperty,$id)))
}
function Result-Id($id) {Await-Value {
    $found=Owned-Id $viewer $id
    if(!$found){$n=Owned-Id $viewer ComparisonSummary;if($n -and $n.Current.Name -like '*Không thể mở*'){throw $n.Current.Name}}
    $found
} $id}
function Choose-Next($el) {
    $el.SetFocus()
    [Windows.Forms.SendKeys]::SendWait('{HOME}{DOWN}{ENTER}')
    Start-Sleep -Milliseconds 200
}
function Export-Side($side,$file) {
    if(Test-Path -LiteralPath $file){throw "Export already exists: $file"}
    $control=Result-Id "ExportResult$side"
    $control.GetCurrentPattern([Windows.Automation.InvokePattern]::Pattern).Invoke()
    $dlg=Await-Value {
        $viewer.FindAll($scope,[Windows.Automation.Condition]::TrueCondition) | Where-Object {$_.Current.ClassName -eq '#32770' -and $_.Current.ProcessId -eq $proc.Id} | Select-Object -First 1
    } 'owned Excel save dialog'
    $shell=New-Object -ComObject WScript.Shell
    if(!$shell.AppActivate($proc.Id)){throw 'Could not focus test file dialog'}
    Start-Sleep -Milliseconds 350
    $shell.SendKeys('%n');Start-Sleep -Milliseconds 100
    $shell.SendKeys('^a');$shell.SendKeys($file);Start-Sleep -Milliseconds 300
    $shell.SendKeys('{ENTER}')
    Await-Value {Test-Path -LiteralPath $file} 'saved Excel' | Out-Null
}
function Close-View {
    $viewer.GetCurrentPattern([Windows.Automation.WindowPattern]::Pattern).Close()
    Start-Sleep -Milliseconds 250
}
function Edit-Length($number) {
    $g=(Ready CargoGrid).GetCurrentPattern([Windows.Automation.GridPattern]::Pattern)
    $g.GetItem(0,3).SetFocus()
    [Windows.Forms.SendKeys]::SendWait('{F2}^a'+$number+'{ENTER}')
    Start-Sleep -Milliseconds 300
}
Verify-TestExe
$proc=Open-App
try {
    if($Stage -eq 'open'){
        Ready CreateLot | Out-Null
        return
    }
    if($Stage -eq 'normal'){
        $lot='D4-'+[DateTime]::UtcNow.Ticks
        Enter-Value LotName $lot
        Click-Button CreateLot
        Await-Value {(Field-Value DraftName) -eq $lot} 'created lot' | Out-Null
        $csv=Join-Path $PSScriptRoot 'cargo.csv'
        Enter-Value CargoImportPath $csv
        Click-Button ImportCargo
        Await-Value {(Text-Value StatusText) -like '*nhập danh sách*'} 'CSV imported' | Out-Null
        Click-Button SolveSample
        $viewer=Result-Window
        $first=((Result-Id ResultSummaryA).Current.Name) + ' ' + ((Window-Text $viewer | Where-Object {$_ -match 'PACK-'}) -join ' | ')
        if($first -notmatch '5\s*/\s*5'){throw "Wrong first summary: $first"}
        Capture-Window $viewer 'result.png'
        Close-View
        Edit-Length '340'
        Click-Button SolveSample
        $viewer=Result-Window
        $second=((Result-Id ResultSummaryA).Current.Name) + ' ' + ((Window-Text $viewer | Where-Object {$_ -match 'PACK-'}) -join ' | ')
        if($second -eq $first){throw 'Runs lack distinct identities'}
        [ordered]@{executable=$target;appSha256=(Get-FileHash $target).Hash;lot=$lot;first=$first;second=$second}|ConvertTo-Json|Set-Content (Join-Path $dir 'normal.json') -Encoding UTF8
        Close-View
    }
    if($Stage -eq 'compare'){
        $lot=(Get-Content (Join-Path $dir 'normal.json') -Raw|ConvertFrom-Json).lot
        Open-Lot $lot
        $exp=$window.FindAll($scope,(New-Object Windows.Automation.PropertyCondition($uia::ControlTypeProperty,[Windows.Automation.ControlType]::Group))) | Where-Object {$_.Current.Name -like '*Lịch sử*'} | Select-Object -First 1
        if($exp){$pat=$exp.GetCurrentPattern([Windows.Automation.ExpandCollapsePattern]::Pattern);if($pat.Current.ExpandCollapseState -eq 'Collapsed'){$pat.Expand()}}
        $row=Await-Value {Items RunList | Select-Object -First 1} 'saved run after restart'
        Select-Item $row
        Click-Button OpenResults
        $viewer=Result-Window
        Result-Id ResultSummaryA | Out-Null
        Choose-Next (Result-Id CompareRun)
        $b=(Result-Id ResultSummaryB).Current.Name
        $a=(Result-Id ResultSummaryA).Current.Name
        $delta=(Result-Id ComparisonSummary).Current.Name
        if($delta -notmatch '340' -or $delta -notmatch '300'){throw "Comparison mismatch: $delta"}
        $keys=(Result-Id ResultTableA).GetCurrentPattern([Windows.Automation.GridPattern]::Pattern)
        $keys.GetItem(0,0).SetFocus()
        [Windows.Forms.SendKeys]::SendWait('{HOME}{DOWN}')
        $picked=(Result-Id ResultMessageA).Current.Name
        Choose-Next (Result-Id ProjectionA)
        (Result-Id ZoomA).GetCurrentPattern([Windows.Automation.RangeValuePattern]::Pattern).SetValue(2)
        $shape=Result-Id 'ShapeA_CT-001-001'
        $shape.GetCurrentPattern([Windows.Automation.InvokePattern]::Pattern).Invoke()
        $shapePicked=Await-Value { $msg=(Result-Id ResultMessageA).Current.Name; if($msg -match 'CT-001-001'){$msg} } 'diagram to table selection'
        Capture-Window $viewer 'comparison.png'
        $folder=(Resolve-Path .cvf/runtime).Path
        $fileA=Join-Path $folder ('d4-'+[DateTime]::UtcNow.Ticks+'.xlsx')
        $fileB=Join-Path $folder ('d4-'+[DateTime]::UtcNow.Ticks+'.xlsx')
        Export-Side 'A' $fileA
        Export-Side 'B' $fileB
        Copy-Item -LiteralPath $fileA -Destination (Join-Path $dir 'compared-a.xlsx')
        Copy-Item -LiteralPath $fileB -Destination (Join-Path $dir 'compared-b.xlsx')
        [ordered]@{executable=$target;appSha256=(Get-FileHash $target).Hash;lot=$lot;a=$a;b=$b;delta=$delta;selected=$picked;shapeSelected=$shapePicked;zoom=2;doorView=$true;exportA=$fileA;exportB=$fileB}|ConvertTo-Json|Set-Content (Join-Path $dir 'comparison.json') -Encoding UTF8
        Close-View
    }
    if($Stage -eq 'added'){
        $lot=(Get-Content (Join-Path $dir 'normal.json') -Raw|ConvertFrom-Json).lot
        Open-Lot $lot
        $g=(Ready CargoGrid).GetCurrentPattern([Windows.Automation.GridPattern]::Pattern)
        $g.GetItem(1,2).SetFocus()
        [Windows.Forms.SendKeys]::SendWait('{F2}^a4{ENTER}')
        Start-Sleep -Milliseconds 300
        Click-Button SolveSample
        $viewer=Result-Window
        $six=(Result-Id ResultSummaryA).Current.Name
        if($six -notmatch '6\s*/\s*6'){throw "Wrong quantity: $six"}
        Choose-Next (Result-Id CompareRun)
        $five=(Result-Id ResultSummaryB).Current.Name
        $diff=(Result-Id ComparisonSummary).Current.Name
        if($five -notmatch '5\s*/\s*5' -or $diff -notmatch 'CT-002-004: chỉ có ở A'){throw "Missing one-sided change: $diff"}
        [ordered]@{sha256=(Get-FileHash $target).Hash;lot=$lot;a=$six;b=$five;diff=$diff}|ConvertTo-Json|Set-Content (Join-Path $dir 'added.json') -Encoding UTF8
        Close-View
    }
    if($Stage -eq 'omitted'){
        $cases=Get-Content (Join-Path $dir 'installed-test-lots.json') -Raw|ConvertFrom-Json
        Open-Lot $cases.partial.name
        Click-Button SolveSample
        $viewer=Result-Window
        $summary=(Result-Id ResultSummaryA).Current.Name
        $g=(Result-Id ResultTableA).GetCurrentPattern([Windows.Automation.GridPattern]::Pattern)
        $g.GetItem(2,0).SetFocus()
        [Windows.Forms.SendKeys]::SendWait('{END}{DOWN}{UP}{DOWN}')
        $message=Await-Value {$v=(Result-Id ResultMessageA).Current.Name;if($v -match 'CT-003-001' -and $v -match 'tải'){$v}} 'omitted UID selection'
        if(Owned-Id $viewer 'ShapeA_CT-003-001'){throw 'Omitted unit shown as placed geometry'}
        [ordered]@{sha256=(Get-FileHash $target).Hash;source=$target;lot=$cases.partial.id;summary=$summary;selected=$message;omittedGeometryAbsent=$true}|ConvertTo-Json|Set-Content (Join-Path $dir 'omitted.json') -Encoding UTF8
        Close-View
    }
    if($Stage -eq 'lifecycle'){
        $cases=Get-Content (Join-Path $dir 'installed-test-lots.json') -Raw|ConvertFrom-Json
        Open-Lot $cases.deadline.name
        $before=(& python -B (Join-Path $dir 'lot_state.py') $cases.deadline.id)
        Click-Button SolveSample
        $child=Await-Value {
            $rpc=Get-CimInstance Win32_Process -Filter "ParentProcessId=$($proc.Id)" | Where-Object {$_.Name -eq 'python.exe'} | Select-Object -First 1
            if($rpc){Get-CimInstance Win32_Process -Filter "ParentProcessId=$($rpc.ProcessId)" | Where-Object {$_.CommandLine -like '*--solve*'} | Select-Object -First 1}
        } 'live Python solver child of this application'
        Click-Button CancelSolve
        $cancel=Await-Value {$v=Text-Value StatusText;if($v -match 'Đã dừng|Đã hủy'){$v}} 'visible cancellation'
        $after=(& python -B (Join-Path $dir 'lot_state.py') $cases.deadline.id)
        if($before -ne $after -or (Get-Process -Id $child.ProcessId -ErrorAction SilentlyContinue)){throw 'Cancel modified the lot or left solver running'}
        Capture-Window $window 'canceled.png'
        Click-Button SolveSample
        $viewer=Result-Window
        $retry=(Result-Id ResultSummaryA).Current.Name
        Capture-Window $viewer 'deadline.png'
        Close-View
        Open-Lot $cases.partial.name
        Click-Button SolveSample
        $viewer=Result-Window
        $partial=(Result-Id ResultSummaryA).Current.Name
        if($partial -notmatch '1\s*/\s*3'){throw "Partial result mismatch: $partial"}
        Capture-Window $viewer 'partial.png'
        Close-View
        Open-Lot $cases.failure.name
        Click-Button SolveSample
        $viewer=Result-Window
        $failure=(Result-Id ResultSummaryA).Current.Name
        if($failure -notmatch 'vượt tải' -or (Result-Id ExportResultA).Current.IsEnabled){throw "Unvalidated plan or wrong reason: $failure"}
        Capture-Window $viewer 'no-plan.png'
        Close-View
        [ordered]@{executable=$target;appSha256=(Get-FileHash $target).Hash;cancel=$cancel;terminatedSolverPid=$child.ProcessId;before=$before;after=$after;retry=$retry;partial=$partial;failure=$failure}|ConvertTo-Json|Set-Content (Join-Path $dir 'lifecycle.json') -Encoding UTF8
    }
} finally {if(!$proc.HasExited){Close-App $proc}}
