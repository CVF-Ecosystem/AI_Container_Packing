param([string]$EvidenceDirectory)
. (Join-Path $PSScriptRoot 'check-flow.ps1') -EvidenceDirectory $EvidenceDirectory -HelpersOnly
function Handle-FileDialog($file){
    $dlg=Await-Value {
        $w=$window.FindAll($scope,[Windows.Automation.Condition]::TrueCondition) | Where-Object {$_.Current.ClassName -eq '#32770' -and $_.Current.ProcessId -eq $proc.Id} | Select-Object -First 1
        if(!$w){$w=$uia::RootElement.FindAll([Windows.Automation.TreeScope]::Children,[Windows.Automation.Condition]::TrueCondition) | Where-Object {$_.Current.ClassName -eq '#32770' -and $_.Current.ProcessId -eq $proc.Id} | Select-Object -First 1}
        $w
    } 'owned file dialog'
    $shell=New-Object -ComObject WScript.Shell
    if(!$shell.AppActivate($proc.Id)){throw 'Cannot focus owned file dialog.'}
    Start-Sleep -Milliseconds 450
    $shell.SendKeys('%n')
    Start-Sleep -Milliseconds 150
    $shell.SendKeys('^a')
    $shell.SendKeys($file)
    Start-Sleep -Milliseconds 300
    $shell.SendKeys('{ENTER}')
}
$proc=Open-App
try {
    $lot='Template-'+(Get-Date -Format HHmmssfff)
    Enter-Value LotName $lot
    Click-Button CreateLot
    Ready SaveDraft | Out-Null
    $file=Join-Path (Resolve-Path .cvf/runtime).Path ('d3-template-'+[DateTime]::UtcNow.Ticks+'.xlsx')
    Click-Button SaveCargoTemplate
    Handle-FileDialog $file
    Await-Value {Test-Path -LiteralPath $file} 'template saved' | Out-Null
    $sha=(Get-FileHash $file).Hash
    if($sha -ne (Get-FileHash app/mau-danh-sach-kien.xlsx).Hash){throw 'Template differs from packaged sample.'}
    Click-Button BrowseCargo
    Handle-FileDialog $file
    Await-Value { (Field-Value CargoImportPath) -eq $file } 'selected template' | Out-Null
    Click-Button ImportCargo
    Await-Value { (Text-Value StatusText) -like '*nhập danh sách*' } 'template imported' | Out-Null
    [ordered]@{savedTemplateMatchesSource=$true; sha256=$sha; selectedAndImported=$true; executableSha256=(Get-FileHash $target).Hash} | ConvertTo-Json | Set-Content (Join-Path $dir 'template-dialogs.json') -Encoding UTF8
}finally{if($proc -and !$proc.HasExited){$d=$window.FindAll([Windows.Automation.TreeScope]::Children,[Windows.Automation.Condition]::TrueCondition) | Where-Object {$_.Current.ClassName -eq '#32770'} | Select-Object -First 1; if($d){$d.GetCurrentPattern([Windows.Automation.WindowPattern]::Pattern).Close()}; $null=$proc.CloseMainWindow()}}