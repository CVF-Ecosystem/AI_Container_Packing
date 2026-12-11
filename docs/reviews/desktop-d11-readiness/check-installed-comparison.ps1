param([Parameter(Mandatory)][string]$BuildRecord)

$ErrorActionPreference='Stop'
Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes, System.Windows.Forms
Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
using System.Text;
public static class D10ReviewWindow {
    [DllImport("user32.dll")] public static extern IntPtr SetThreadDpiAwarenessContext(IntPtr context);
    [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
    [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr window,out int process);
    [DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr window,IntPtr after,int x,int y,int w,int h,uint flags);
    [DllImport("user32.dll",CharSet=CharSet.Unicode,EntryPoint="SendMessageW")] public static extern IntPtr Edit(IntPtr window,uint message,IntPtr wParam,IntPtr lParam);
    [DllImport("user32.dll",CharSet=CharSet.Unicode,EntryPoint="SendMessageW")] public static extern IntPtr Read(IntPtr window,uint message,IntPtr wParam,StringBuilder text);
    [DllImport("user32.dll",CharSet=CharSet.Unicode,EntryPoint="SendMessageW")] public static extern IntPtr Clear(IntPtr window,uint message,IntPtr wParam,string text);
    [DllImport("user32.dll")] public static extern bool PostMessage(IntPtr window,uint message,IntPtr wParam,IntPtr lParam);
}
'@

$oldDpi=[D10ReviewWindow]::SetThreadDpiAwarenessContext([IntPtr](-4))
$uia=[Windows.Automation.AutomationElement]
$children=[Windows.Automation.TreeScope]::Children
$descendants=[Windows.Automation.TreeScope]::Descendants
$all=[Windows.Automation.Condition]::TrueCondition
$shell=New-Object -ComObject WScript.Shell
$build=Get-Content -Raw -LiteralPath $BuildRecord | ConvertFrom-Json
$evidenceDir=Split-Path -Parent (Resolve-Path -LiteralPath $BuildRecord)
$shortcutName='Container Lab - Kiem tra.lnk'
$appFolder='ContainerLabDesktop-D11'
if($build.version -eq '1.5.0-rc.2'){
    $shortcutName='Container Lab - Kiem tra RC2.lnk'
    $appFolder='ContainerLabDesktop-D11-RC2'
}
$shortcut=Join-Path ([Environment]::GetFolderPath('Programs')) $shortcutName
$app=$shell.CreateShortcut($shortcut).TargetPath
$root=Join-Path $env:LOCALAPPDATA $appFolder
$library=[Guid]::NewGuid().ToString('N')
$prior=$env:CONTAINER_LAB_TEST_LIBRARY_ID
$expectedA='PACK-8ca6bc6363514f409f0b055436bffa3d'
$expectedB='PACK-416bda0402b74929aba091eca0efa9ac'
$archivedLot='D4-639325643666268645'
$evidence=[ordered]@{app_sha256=$build.app_sha256; installer_sha256=$build.installer_sha256; test_library=$library; exports=[ordered]@{}}
if($app -notlike (Join-Path $root 'app/*') -or (Get-FileHash -LiteralPath $app).Hash -ne $build.app_sha256){throw 'Start entry is outside exact D10 payload'}
if(Get-Process ContainerLab -ErrorAction SilentlyContinue|Where-Object Path -eq $app){throw 'Exact D10 already running'}

function Await([scriptblock]$Read,[string]$Activity,[int]$Seconds=13){
    $deadline=[DateTime]::UtcNow.AddSeconds($Seconds)
    do{ $value=& $Read; if($value){return $value}; Start-Sleep -Milliseconds 90 }while([DateTime]::UtcNow -lt $deadline)
    throw "Observation timed out: $Activity"
}
function Node([string]$Id){
    $condition=[Windows.Automation.PropertyCondition]::new($uia::AutomationIdProperty,$Id)
    $window.FindFirst($descendants,$condition)
}
function Ready([string]$Id){Await {$element=Node $Id; if($element -and $element.Current.IsEnabled){$element}} "enabled $Id"}
function Name([string]$Id){$element=Node $Id; if($element){$element.Current.Name}}
function Visible([string]$Id){$element=Node $Id; $element -and !$element.Current.IsOffscreen}
function Click([string]$Id){(Ready $Id).GetCurrentPattern([Windows.Automation.InvokePattern]::Pattern).Invoke()}
function Select-Node($Node){$Node.GetCurrentPattern([Windows.Automation.SelectionItemPattern]::Pattern).Select()}
function Key($Node,[string]$Keys){
    [void]$shell.AppActivate($proc.Id)
    $owner=0
    [void][D10ReviewWindow]::GetWindowThreadProcessId([D10ReviewWindow]::GetForegroundWindow(),[ref]$owner)
    if($owner -ne $proc.Id){throw 'Exact D10 window lacks keyboard focus'}
    $Node.SetFocus()
    [Windows.Forms.SendKeys]::SendWait($Keys)
}
function Top-Window{
    $uia::RootElement.FindAll($children,$all)|Where-Object {$_.Current.ProcessId -eq $proc.Id}
}
function List-Item([string]$Id,[string]$Needle){
    $filter=[Windows.Automation.PropertyCondition]::new($uia::ControlTypeProperty,[Windows.Automation.ControlType]::ListItem)
    (Ready $Id).FindAll($descendants,$filter)|Where-Object {
        $_.Current.Name.Contains($Needle) -or ($_.FindAll($descendants,$all)|Where-Object {$_.Current.Name.Contains($Needle)})
    }|Select-Object -First 1
}
function Dialog([string]$Control,[string]$Path){
    Click $Control
    $dialog=Await {
        (@(Top-Window)+@($window.FindAll($descendants,$all)))|Where-Object {$_.Current.ProcessId -eq $proc.Id -and $_.Current.ClassName -eq '#32770'}|Select-Object -First 1
    } "$Control exact native dialog"
    $edit=$dialog.FindAll($descendants,$all)|Where-Object {$_.Current.ClassName -eq 'Edit' -and $_.Current.AutomationId -in @('1001','1148')}|Select-Object -First 1
    if(!$edit){throw 'Cannot locate native filename input'}
    $handle=[IntPtr]$edit.Current.NativeWindowHandle
    [void][D10ReviewWindow]::Clear($handle,0xC,[IntPtr]::Zero,'')
    foreach($character in $Path.ToCharArray()){[void][D10ReviewWindow]::Edit($handle,0x102,[IntPtr][int]$character,[IntPtr]::Zero)}
    $entered=[Text.StringBuilder]::new(1024)
    [void][D10ReviewWindow]::Read($handle,0xD,[IntPtr]$entered.Capacity,$entered)
    if($entered.ToString() -ne $Path){throw 'Native file dialog contains wrong path'}
    $submit=$dialog.FindAll($descendants,$all)|Where-Object {$_.Current.AutomationId -eq '1' -and $_.Current.ClassName -eq 'Button'}|Select-Object -First 1
    if(!$submit -or ![D10ReviewWindow]::PostMessage([IntPtr]$submit.Current.NativeWindowHandle,0xF5,[IntPtr]::Zero,[IntPtr]::Zero)){throw 'Native dialog submit failed'}
}
function Set-Width([int]$Width){
    if(![D10ReviewWindow]::SetWindowPos($proc.MainWindowHandle,[IntPtr]::Zero,10,10,$Width,810,0x14)){throw 'Could not resize exact D10 window'}
}
function Set-Choice([string]$Id,[int]$Index){
    $key='{HOME}'
    if($Index -gt 0){$key+="{DOWN $Index}"}
    Key (Ready $Id) $key
}
function Row([string]$Table,[int]$Index){
    (Ready $Table).GetCurrentPattern([Windows.Automation.GridPattern]::Pattern).GetItem($Index,0)
}
function Check-Shape([string]$Side,[string]$ExactRun){
    Await {$value=Name ('CompareSummary'+$Side); if($value -match [regex]::Escape($ExactRun)){$value}} "exact summary $Side $ExactRun"
}
function Open-ArchivedRun([string]$Id){
    $history=$window.FindAll($descendants,$all)|Where-Object {$_.Current.Name -like 'Lịch sử*' -and $_.Current.ClassName -eq 'Expander'}|Select-Object -First 1
    if($history){$chart=$history.GetCurrentPattern([Windows.Automation.ExpandCollapsePattern]::Pattern);if($chart.Current.ExpandCollapseState -eq 'Collapsed'){$chart.Expand()}}
    Select-Node (Await {List-Item RunList ($Id.Substring(0,8))} "saved run $Id")
    Click OpenResults
    Click D7Compare
    if(@(Top-Window).Count -ne 1){throw 'Comparison opened a separate window'}
}
function Seed-NativeStates {
    $helper=Join-Path $PSScriptRoot '../desktop-d10-comparison/check-result-sources.py'
    $payload=[IO.Path]::GetDirectoryName($app)
    $data=Join-Path $root "test-libraries/$library/data"
    $output=Join-Path $evidenceDir 'independent-native-states'
    New-Item -ItemType Directory -Path $output -Force|Out-Null
    $check=@'
from pathlib import Path
import json
import runpy
import sys

source, package, data, output = map(Path, sys.argv[1:])
hooks = runpy.run_path(str(source))
rpc = hooks['InstalledRpc'](package, 'desktop/d2/transfer.py', data)
result = hooks['exercise'](rpc, output)
print(json.dumps(result, ensure_ascii=False))
'@
    $result=$check|python -X utf8 -B - $helper $payload $data $output
    if($LASTEXITCODE){throw 'Cannot prepare separate native full, partial and no-plan records'}
    $result|Set-Content -LiteralPath (Join-Path $output 'seed-observations.json') -Encoding utf8NoBOM
    ($result -join "`n")|ConvertFrom-Json
}

try {
    $cases=Seed-NativeStates
    $env:CONTAINER_LAB_TEST_LIBRARY_ID=$library
    Start-Process -FilePath $shortcut
    $proc=Await {Get-Process ContainerLab -ErrorAction SilentlyContinue|Where-Object {$_.Path -eq $app -and $_.MainWindowHandle -ne [IntPtr]::Zero}|Select-Object -First 1} 'exact D10 Start launch'
    $window=$uia::FromHandle($proc.MainWindowHandle)
    Set-Width 1720
    $fixture=(Resolve-Path -LiteralPath 'docs/reviews/desktop-d5/receiver/example.cllot').Path
    Dialog ImportLot $fixture
    $lot=Await {List-Item LotList $archivedLot} 'archived lot returned in library'
    Select-Node $lot
    Click OpenLot
    Await { $field=Node DraftName; if($field -and $field.Current.IsEnabled){$field.GetCurrentPattern([Windows.Automation.ValuePattern]::Pattern).Current.Value -eq $archivedLot} } 'archived lot editor'|Out-Null
    Open-ArchivedRun $expectedA
    $evidence.wide_a=Check-Shape 'A' $expectedA
    Set-Choice CompareRunB 1
    $evidence.wide_b=Check-Shape 'B' $expectedB
    Await {(Visible CompareRowsA) -and (Visible CompareRowsB)} 'both wide views available'|Out-Null
    $evidence.wide_physical_width=$window.Current.BoundingRectangle.Width
    $evidence.uid_difference=Await {$diff=Name CompareDiff; if($diff -match 'CT-002-004'){$diff}} 'one-sided exact sixth UID'
    if($evidence.uid_difference -match '\bTrue\b|\bFalse\b'){throw 'Technical booleans leaked into comparison wording'}

    $zoom=(Ready CompareZoom).GetCurrentPattern([Windows.Automation.RangeValuePattern]::Pattern)
    $zoom.SetValue(1.5)
    $evidence.wide_zoom=$zoom.Current.Value
    Set-Choice CompareProjection 1
    Key (Row CompareRowsA 5) '{UP}{DOWN}'
    $evidence.selected_only_a=Await {$diff=Name CompareDiff; if($diff -match 'Đang chọn CT-002-004' -and $diff -match 'không có ở B'){$diff}} 'keyboard selected UID only present on A'
    Set-Width 920
    Await {Visible CompareNarrowA} 'narrow switch controls'|Out-Null
    $evidence.narrow_physical_width=$window.Current.BoundingRectangle.Width
    Click CompareNarrowB
    Await {(Visible CompareRowsB) -and !(Visible CompareRowsA)} 'only B after narrow switch'|Out-Null
    if((Ready CompareZoom).GetCurrentPattern([Windows.Automation.RangeValuePattern]::Pattern).Current.Value -ne $evidence.wide_zoom){throw 'Narrow B lost shared camera zoom'}
    $evidence.absent_uid_after_switch=Await {$diff=Name CompareDiff; if($diff -match 'Đang chọn CT-002-004' -and $diff -match 'không có ở B'){$diff}} 'narrow B explains absent selected UID'
    Click CompareNarrowA
    Await {(Visible CompareRowsA) -and !(Visible CompareRowsB)} 'only A after narrow switch'|Out-Null
    $fileA="independent-$library-A.xlsx"
    $pathA=Join-Path $evidenceDir $fileA
    Dialog CompareExportA $pathA
    Await {Test-Path -LiteralPath $pathA -PathType Leaf} 'side A workbook after narrowing'|Out-Null
    $digestA=(Get-FileHash -LiteralPath $pathA).Hash.ToLowerInvariant()
    $evidence.exports.A=@{run=$expectedA;file=$fileA}
    Click CompareNarrowB
    $fileB="independent-$library-B.xlsx"
    $pathB=Join-Path $evidenceDir $fileB
    Dialog CompareExportB $pathB
    Await {Test-Path -LiteralPath $pathB -PathType Leaf} 'side B workbook after switching'|Out-Null
    $evidence.exports.B=@{run=$expectedB;file=$fileB}
    $evidence.first_export_sha256_after=(Get-FileHash -LiteralPath $pathA).Hash.ToLowerInvariant()
    if($digestA -ne $evidence.first_export_sha256_after){throw 'Second export modified the first workbook'}
    $evidence.summary_after_switch=Check-Shape 'B' $expectedB
    Click CompareNarrowA
    Key (Row CompareRowsA 0) '{DOWN}{UP}'
    Await {(Name CompareDiff) -match 'Đang chọn CT-001-001'} 'A selects shared UID'|Out-Null
    Click CompareNarrowB
    $evidence.shared_uid_after_switch=Await {$diff=Name CompareDiff; if($diff -match 'Đang chọn CT-001-001' -and $diff -notmatch 'không có ở B'){$diff.Split("`n")[0]}} 'B preserved shared UID'

    Click CompareBack
    Click D7Back
    Click BackToLibrary
    Select-Node (Await {List-Item LotList 'D10 synthetic comparison sources'} 'native status fixtures in library')
    Click OpenLot
    Set-Width 1720
    Open-ArchivedRun $cases.full.run
    $evidence.full_case_summary=Check-Shape 'A' $cases.full.run
    Set-Choice CompareRunB 1
    $evidence.partial_case_summary=Check-Shape 'B' $cases.partial.run
    if($evidence.partial_case_summary -notmatch 'Lần tính: Hoàn tất' -or $evidence.partial_case_summary -notmatch 'Kết quả: Xếp một phần'){throw 'Process completion and partial packing outcome are not separately visible'}
    $evidence.unplaced_diff=Await {$diff=Name CompareDiff; if($diff -match 'Còn ngoài'){$diff}} 'plain Vietnamese omitted cargo'
    Set-Choice CompareRunB 0
    $evidence.no_plan_summary=Check-Shape 'B' $cases.'no-plan'.run
    if($evidence.no_plan_summary -notmatch 'chưa có phương án đạt kiểm tra|chưa xác định' -or
        $evidence.no_plan_summary -match 'Đã xếp/tổng:\s*\d+/' -or (Node CompareExportB).Current.IsEnabled){throw 'Unavailable comparison result showed numeric placement or enabled export'}
    $evidence.no_plan_diff=Await {$diff=Name CompareDiff; if($diff -match 'Chưa có phương án'){$diff}} 'unavailable differs from omitted or absent'
    ConvertTo-Json $evidence -Depth 7|Set-Content -LiteralPath (Join-Path $evidenceDir 'independent-window.json') -Encoding utf8NoBOM
} finally {
    if($proc -and !$proc.HasExited){
        $nodes=@(Top-Window)+@($window.FindAll($descendants,$all))
        $nodes|Where-Object {$_.Current.ProcessId -eq $proc.Id -and $_.Current.NativeWindowHandle -ne $proc.MainWindowHandle -and $_.Current.ClassName -eq '#32770'}|Select-Object -First 1|ForEach-Object {
            $_.GetCurrentPattern([Windows.Automation.WindowPattern]::Pattern).Close()
        }
        if(!$proc.HasExited){[void]$proc.CloseMainWindow();[void]$proc.WaitForExit(8000)}
    }
    $env:CONTAINER_LAB_TEST_LIBRARY_ID=$prior
    if($oldDpi -ne [IntPtr]::Zero){[void][D10ReviewWindow]::SetThreadDpiAwarenessContext($oldDpi)}
}
