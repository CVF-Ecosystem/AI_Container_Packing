$ErrorActionPreference='Stop'
. (Join-Path $PSScriptRoot '../desktop-d3/check-flow.ps1') -HelpersOnly -EvidenceDirectory $PSScriptRoot
$fixture=(Resolve-Path (Join-Path $dir 'receiver/example.cllot')).Path
$xlsx=(Join-Path (Resolve-Path '.cvf/runtime/d5-ui').Path ('history-'+[DateTime]::UtcNow.Ticks+'.xlsx'))
$proc=Open-App
try {
    Click-Button ImportLot
    $dlg=Await-Value { $window.FindAll($scope,[Windows.Automation.Condition]::TrueCondition) | Where-Object {$_.Current.ClassName -eq '#32770' -and $_.Current.ProcessId -eq $proc.Id} | Select-Object -First 1 } 'import dialog'
    $shell=New-Object -ComObject WScript.Shell
    [void]$shell.AppActivate($proc.Id);Start-Sleep -Milliseconds 300
    $shell.SendKeys('%n');Start-Sleep -Milliseconds 100;$shell.SendKeys('^a');$shell.SendKeys($fixture);Start-Sleep -Milliseconds 200;$shell.SendKeys('{ENTER}')
    Await-Value {$s=Text-Value TransferStatus;if($s -match 'Đã mở lô này'){$s}} 'import opened' | Out-Null
    $name=Field-Value DraftName
    $exp=Await-Value { $window.FindAll($scope,(New-Object Windows.Automation.PropertyCondition($uia::ControlTypeProperty,[Windows.Automation.ControlType]::Group))) | Where-Object {$_.Current.Name -like '*Lịch sử*'} | Select-Object -First 1 } 'history'
    $exp.GetCurrentPattern([Windows.Automation.ExpandCollapsePattern]::Pattern).Expand()
    $row=Await-Value { @((Items RunList)) | Where-Object { ($_.FindAll($scope,[Windows.Automation.Condition]::TrueCondition) | Where-Object { $_.Current.Name -match 'PACK-416' }).Count -gt 0 } | Select-Object -First 1 } 'successful saved run'
    $rowName=$row.Current.Name
    Select-Item $row
    Click-Button OpenResults
    $viewer=Await-Value { $window.FindAll($scope,[Windows.Automation.Condition]::TrueCondition) | Where-Object {$_.Current.Name -eq 'Kết quả xếp hàng' -and $_.Current.ProcessId -eq $proc.Id} | Select-Object -First 1 } 'result window'
    $condition=New-Object Windows.Automation.PropertyCondition($uia::AutomationIdProperty,'ExportResultA')
    $button=Await-Value { $e=$viewer.FindFirst($scope,$condition);if($e -and $e.Current.IsEnabled){$e} } 'export button'
    $button.GetCurrentPattern([Windows.Automation.InvokePattern]::Pattern).Invoke()
    $dlg=Await-Value { $viewer.FindAll($scope,[Windows.Automation.Condition]::TrueCondition) | Where-Object {$_.Current.ClassName -eq '#32770'} | Select-Object -First 1 } 'xlsx dialog'
    [void]$shell.AppActivate($proc.Id);Start-Sleep -Milliseconds 300
    $shell.SendKeys('%n');Start-Sleep -Milliseconds 100;$shell.SendKeys('^a');$shell.SendKeys($xlsx);Start-Sleep -Milliseconds 200;$shell.SendKeys('{ENTER}')
    Await-Value {Test-Path -LiteralPath $xlsx} 'exported workbook' | Out-Null
    $viewer.GetCurrentPattern([Windows.Automation.WindowPattern]::Pattern).Close()
    [ordered]@{exe=$target;appSha256=(Get-FileHash $target).Hash;lot=$name;historyRow=$rowName;workbook=$xlsx;withoutSolve=$true} | ConvertTo-Json | Set-Content (Join-Path $dir 'same-host-ui-history.json') -Encoding UTF8
} finally {Close-App $proc}
