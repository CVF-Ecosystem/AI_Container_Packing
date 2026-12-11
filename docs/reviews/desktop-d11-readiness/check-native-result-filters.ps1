param(
    [Parameter(Mandatory)][string]$BenchmarkSeed,
    [Parameter(Mandatory)][string]$StackSeed,
    [string]$Shortcut='Container Lab - Kiem tra'
)

. (Join-Path $PSScriptRoot '../desktop-d10-comparison/installed-result-window.ps1')
$shell=New-Object -ComObject WScript.Shell
function Read-Filters([string]$Seed,[int[]]$Expected) {
    $fixture=Get-Content -LiteralPath $Seed -Raw|ConvertFrom-Json
    Invoke-InstalledResult $Seed $Shortcut {
        [void]$shell.AppActivate($proc.Id)
        if([ResultInput]::GetForegroundWindow() -ne $proc.MainWindowHandle){throw 'Exact D11 result is not foreground'}
        $filter=Ready ResultFilter
        $filter.SetFocus()
        [Windows.Forms.SendKeys]::SendWait('{HOME}')
        $rows=$grid.GetCurrentPattern([Windows.Automation.GridPattern]::Pattern)
        $counts=for($i=0;$i -lt $Expected.Count;$i++){
            if($i -gt 0){[Windows.Forms.SendKeys]::SendWait('{DOWN}')}
            $exact=$Expected[$i]
            WaitFor {$rows.Current.RowCount -eq $exact} "filter position $i shows $exact saved cartons"|Out-Null
            $options=$filter.GetCurrentPattern([Windows.Automation.SelectionPattern]::Pattern)
            $selected=($options.Current.GetSelection()|Select-Object -First 1).Current.Name
            [ordered]@{filter=$selected;rows=$rows.Current.RowCount}
        }
        $source=(Ready D7Notice).Current.Name
        if($source -notmatch [regex]::Escape($fixture.run)){throw 'Filter changed archived source'}
        [ordered]@{app_sha256=$fixture.app_sha256;run=$fixture.run;rows_by_filter=@($counts);same_source=$true}
    }
}
$results=[ordered]@{
    one_omitted_all_optional=(Read-Filters $BenchmarkSeed @(100,99,1,0))
    all_five_placed_and_required=(Read-Filters $StackSeed @(5,5,0,5))
}
ConvertTo-Json $results -Depth 7|Set-Content -LiteralPath (Join-Path $PSScriptRoot 'installed-result-filters.json') -Encoding utf8NoBOM
