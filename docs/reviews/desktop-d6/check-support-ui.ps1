$ErrorActionPreference='Stop'
. (Join-Path $PSScriptRoot '../desktop-d3/check-flow.ps1') -HelpersOnly -EvidenceDirectory $PSScriptRoot
$env:CONTAINER_LAB_TEST_LIBRARY_ID=[Guid]::NewGuid().ToString('N')
$testRoot=Join-Path ([Environment]::GetFolderPath('LocalApplicationData')) ('ContainerLabDesktop-D2/test-libraries/' + $env:CONTAINER_LAB_TEST_LIBRARY_ID)
$log=Join-Path $testRoot 'diagnostics/events.jsonl'
$out=Join-Path $dir ('support-export-'+$env:CONTAINER_LAB_TEST_LIBRARY_ID+'.jsonl')
$invalid=Join-Path $dir ('invalid-'+$env:CONTAINER_LAB_TEST_LIBRARY_ID+'.cllot')
[IO.File]::WriteAllText($invalid, '{"synthetic":"DO_NOT_RECORD_CARGO_49876"}')
function Find-AllId($id) {
    $condition=New-Object Windows.Automation.PropertyCondition($uia::AutomationIdProperty,$id)
    $window.FindFirst($scope,$condition)
}
function Click-All($id) { (Await-Value {Find-AllId $id} $id).GetCurrentPattern([Windows.Automation.InvokePattern]::Pattern).Invoke() }
function Support-Text($id) { (Find-AllId $id).Current.Name }
function Dialog($id,$file) {
    Click-All $id
    $dialog=Await-Value { $window.FindAll($scope,[Windows.Automation.Condition]::TrueCondition) | Where-Object {$_.Current.ClassName -eq '#32770' -and $_.Current.ProcessId -eq $proc.Id} | Select-Object -First 1 } 'file picker'
    $shell=New-Object -ComObject WScript.Shell
    if (!$shell.AppActivate($proc.Id)) { throw 'Cannot focus picker' }
    Start-Sleep -Milliseconds 350
    $shell.SendKeys('%n'); Start-Sleep -Milliseconds 100; $shell.SendKeys('^a'); $shell.SendKeys($file); Start-Sleep -Milliseconds 200; $shell.SendKeys('{ENTER}')
}
$proc=Open-App
try {
    Ready CreateLot | Out-Null
    Enter-Value LotName ''
    Click-Button CreateLot
    Await-Value { $s=Text-Value StatusText; if ($s -match 'Không thể') {$s} } 'actual create refusal' | Out-Null
    Dialog ImportLot $invalid
    Await-Value { $s=Text-Value TransferStatus; if ($s -match 'Không thể') {$s} } 'invalid transfer refusal' | Out-Null
    Click-Button HelpAbout
    $version=Await-Value { $v=Support-Text SupportVersion; if($v -match '1\.0\.0-rc\.1') {$v} } 'support version'
    Click-All OpenGuide
    $guide=Await-Value { $s=Support-Text SupportStatus; if ($s -match 'Đã yêu cầu mở') {$s} } 'guide dispatch'
    Dialog ExportDiagnostics $out
    $saved=Await-Value { $s=Support-Text SupportStatus; if ($s -match 'Đã lưu bản') {$s} elseif($s -match 'Không lưu') {throw $s} } 'diagnostics save'
    $entries=@(Get-Content -LiteralPath $out -Encoding UTF8 | ForEach-Object {$_ | ConvertFrom-Json})
    if (@($entries | Where-Object code -eq 'OPERATION_FAILED').Count -lt 1 -or @($entries | Where-Object code -eq 'TRANSFER_FAILED').Count -lt 1 -or @($entries | Where-Object code -eq 'GUIDE_OPENED').Count -lt 1) {throw 'Missing actual action events'}
    foreach ($entry in $entries) {
       if (($entry.PSObject.Properties.Name | Sort-Object) -join ',' -ne 'category,code,outcome,utc,version') { throw 'Unexpected diagnostic fields' }
       if ($entry.version -ne '1.0.0-rc.1') {throw 'Unexpected version'}
    }
    $content=[IO.File]::ReadAllText($out)
    if($content -match 'DO_NOT_RECORD|49876|Exception|[A-Za-z]:\\') {throw 'Diagnostic includes sensitive marker'}
    $original=[IO.File]::ReadAllText($log)
    [IO.File]::AppendAllText($log,'{"private":"DO_NOT_RECORD_CARGO_49876"}' + "`n")
    $badOut=Join-Path $dir ('refused-'+$env:CONTAINER_LAB_TEST_LIBRARY_ID+'.jsonl')
    Dialog ExportDiagnostics $badOut
    $refused=Await-Value {$s=Support-Text SupportStatus; if($s -match 'Không lưu được'){$s}} 'refusal of altered log'
    if(Test-Path $badOut) {throw 'Altered log exported'}
    [IO.File]::WriteAllText($log,$original,(New-Object System.Text.UTF8Encoding($false)))
    $support=Find-AllId SupportVersion
    $top=$support
    $walk=[Windows.Automation.TreeWalker]::ControlViewWalker
    while($top -and $top.Current.ControlType -ne [Windows.Automation.ControlType]::Window){$top=$walk.GetParent($top)}
    $top.GetCurrentPattern([Windows.Automation.WindowPattern]::Pattern).Close()
    Enter-Value LotName ('D6 support check '+[DateTime]::UtcNow.Ticks)
    Click-Button CreateLot
    Await-Value {$s=Text-Value StatusText; if($s -match 'Đã tạo lô'){$s}} 'app works after log refusal' | Out-Null
    [ordered]@{testLibraryId=$env:CONTAINER_LAB_TEST_LIBRARY_ID;appSha256=(Get-FileHash $target).Hash;version=$version;guide=$guide;export=$saved;invalidLogRefused=$refused;entryCount=$entries.Count;codes=@($entries.code);appUsableAfterRefusal=$true;exportSha256=(Get-FileHash $out).Hash} | ConvertTo-Json | Set-Content (Join-Path $dir 'support-ui.json') -Encoding UTF8
} finally { Close-App $proc; Remove-Item Env:CONTAINER_LAB_TEST_LIBRARY_ID -ErrorAction SilentlyContinue }
