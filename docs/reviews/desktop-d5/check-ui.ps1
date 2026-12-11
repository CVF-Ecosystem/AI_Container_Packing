$ErrorActionPreference='Stop'
. (Join-Path $PSScriptRoot '../desktop-d3/check-flow.ps1') -HelpersOnly -EvidenceDirectory $PSScriptRoot
Add-Type -AssemblyName System.Windows.Forms
$build=Get-Content (Join-Path $dir 'build.json') -Raw | ConvertFrom-Json
if ((Get-FileHash $target).Hash -ne $build.app_sha256) { throw 'Shortcut does not target exact D5 build' }
New-Item -ItemType Directory -Force -Path '.cvf/runtime/d5-ui' | Out-Null
$scratch=(Resolve-Path '.cvf/runtime/d5-ui').Path
$lotFile=Join-Path $scratch ('ui-'+[DateTime]::UtcNow.Ticks+'.cllot')
$backup=Join-Path $scratch ('ui-'+[DateTime]::UtcNow.Ticks+'.clbackup')
$fixture=(Resolve-Path (Join-Path $scratch 'inbound.cllot')).Path
$recovery=(Resolve-Path (Join-Path $scratch 'recovery.clbackup')).Path
$invalid=(Resolve-Path (Join-Path $scratch 'invalid.cllot')).Path
function Dialog($button,$file,$cancel=$false) {
    Click-Button $button
    $dialog=Await-Value { $window.FindAll($scope,[Windows.Automation.Condition]::TrueCondition) | Where-Object {$_.Current.ClassName -eq '#32770' -and $_.Current.ProcessId -eq $proc.Id} | Select-Object -First 1 } "file dialog $button"
    $shell=New-Object -ComObject WScript.Shell
    if(!$shell.AppActivate($proc.Id)){throw 'Cannot focus picker'}
    Start-Sleep -Milliseconds 350
    if($cancel) { $shell.SendKeys('{ESC}'); return }
    $shell.SendKeys('%n'); Start-Sleep -Milliseconds 100
    $shell.SendKeys('^a'); $shell.SendKeys($file); Start-Sleep -Milliseconds 200; $shell.SendKeys('{ENTER}')
}
$proc=Open-App
try {
    Ready ImportLot | Out-Null
    Dialog ImportLot $fixture
    $import=Await-Value {$s=Text-Value TransferStatus; if($s -match 'Đã nhập một lô|Lô này đã có'){$s}} 'import result'
    Await-Value { (Field-Value DraftName).Length -gt 0 } 'import opened'
    $opened=Field-Value DraftName
    Dialog ExportLot $lotFile
    $export=Await-Value {$s=Text-Value TransferStatus; if($s -match 'Đã xuất lô'){$s} elseif($s -match 'Không thể') {throw $s}} 'export'
    if(!(Test-Path -LiteralPath $lotFile)){throw 'Export did not create file'}
    Dialog BackupLibrary $backup
    $saved=Await-Value {$s=Text-Value TransferStatus; if($s -match 'Đã sao lưu'){$s} elseif($s -match 'Không thể') {throw $s}} 'backup'
    if(!(Test-Path -LiteralPath $backup)){throw 'Backup did not create file'}
    Dialog RestoreLibrary $recovery
    $restore=Await-Value {$s=Text-Value TransferStatus; if($s -match 'Đã phục hồi'){$s} elseif($s -match 'Không thể') {throw $s}} 'restore'
    if ($restore -notmatch '1 lô') {throw 'Recovery did not insert missing synthetic lot'}
    Dialog ImportLot $invalid
    $bad=Await-Value {$s=Text-Value TransferStatus; if($s -match 'Không thể') {$s}} 'invalid refusal'
    $dirty='D5 unsaved '+[DateTime]::UtcNow.Ticks
    Enter-Value DraftName $dirty
    Dialog ImportLot $fixture
    $again=Await-Value {$s=Text-Value TransferStatus; if($s -match 'đã có' -and $s -match 'đang sửa'){$s}} 'duplicate and dirty status'
    if((Field-Value DraftName) -ne $dirty){throw 'Dirty draft was lost'}
    Dialog ExportLot '' $true
    Start-Sleep -Milliseconds 300
    if((Field-Value DraftName) -ne $dirty){throw 'Cancel lost draft'}
    $node=Find-Id 'TransferStatus'
    $walker=[Windows.Automation.TreeWalker]::ControlViewWalker
    while($node -and $node.Current.ClassName -ne 'ScrollViewer') { $node=$walker.GetParent($node) }
    if ($node) { $scroll=$node.GetCurrentPattern([Windows.Automation.ScrollPattern]::Pattern); $scroll.SetScrollPercent(-1,100); Start-Sleep -Milliseconds 400 }
    Add-Type -AssemblyName System.Drawing
    Add-Type -TypeDefinition 'using System; using System.Runtime.InteropServices; public static class D5Shot { [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h, IntPtr d, uint f); }'
    $rect=$window.Current.BoundingRectangle
    $bitmap=New-Object Drawing.Bitmap([int]$rect.Width,[int]$rect.Height)
    $graphics=[Drawing.Graphics]::FromImage($bitmap); $dc=$graphics.GetHdc()
    try { if (![D5Shot]::PrintWindow($proc.MainWindowHandle,$dc,2)) {throw 'Capture failed'} } finally { $graphics.ReleaseHdc($dc);$graphics.Dispose() }
    $bitmap.Save((Join-Path $dir 'transfer.png'),[Drawing.Imaging.ImageFormat]::Png);$bitmap.Dispose()
    [ordered]@{invalidRefusal=$bad; exportSha256=(Get-FileHash $lotFile).Hash; backupSha256=(Get-FileHash $backup).Hash; exe=$target; appSha256=(Get-FileHash $target).Hash; fixture=$fixture; opened=$opened; import=$import; exported=$export; exportFile=$lotFile; backup=$saved; backupFile=$backup; restore=$restore; duplicate=$again; dirtyPreserved=$true; pickerCancelPreserved=$true} | ConvertTo-Json | Set-Content (Join-Path $dir 'ui-flow.json') -Encoding UTF8
} finally { Close-App $proc }
