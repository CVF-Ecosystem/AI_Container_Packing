param([Parameter(Mandatory)][string]$Seed,[string]$Shortcut='Container Lab - Kiem tra')
. (Join-Path $PSScriptRoot '../desktop-d10-comparison/installed-result-window.ps1')
Invoke-InstalledResult $Seed $Shortcut {
    $window.GetCurrentPattern([Windows.Automation.WindowPattern]::Pattern).SetWindowVisualState([Windows.Automation.WindowVisualState]::Maximized)
    WaitFor { $window.GetCurrentPattern([Windows.Automation.WindowPattern]::Pattern).Current.WindowVisualState -eq 'Maximized' } 'wide benchmark window' | Out-Null
    $range=(Ready 'D7Yaw').GetCurrentPattern([Windows.Automation.RangeValuePattern]::Pattern)
    $table=$grid.GetCurrentPattern([Windows.Automation.GridPattern]::Pattern)
    $cell=$table.GetItem(1,0)
    SelectNode ([Windows.Automation.TreeWalker]::ControlViewWalker.GetParent($cell))
    $detail=Ready 'D7Detail'
    $selected=WaitFor {if($detail.Current.Name.StartsWith($data.probe_uid)){$detail.Current.Name}} 'benchmark carton'
    Click 'CameraHome'
    $before=$range.Current.Value
    $cut=(Ready 'D7Restore').Current.BoundingRectangle
    $bounds=$window.Current.BoundingRectangle
    $point=[Drawing.Point]::new([int]($bounds.X+$bounds.Width*0.30),[int]($cut.Bottom+48))
    $old=[Windows.Forms.Cursor]::Position
    try {
        [void](New-Object -ComObject WScript.Shell).AppActivate($proc.Id)
        if([ResultInput]::GetForegroundWindow() -ne $proc.MainWindowHandle){throw 'Wrong foreground window'}
        [Windows.Forms.Cursor]::Position=$point
        [ResultInput]::mouse_event(2,0,0,0,[UIntPtr]::Zero)
        for($i=1;$i -le 5;$i++){
            [Windows.Forms.Cursor]::Position=[Drawing.Point]::new($point.X+$i*12,$point.Y+$i*3)
            Start-Sleep -Milliseconds 40
        }
    } finally {
        [ResultInput]::mouse_event(4,0,0,0,[UIntPtr]::Zero)
        [Windows.Forms.Cursor]::Position=$old
    }
    $after=WaitFor {$v=$range.Current.Value;if([math]::Abs($v-$before) -gt 10){$v}} 'physical drag'
    if($detail.Current.Name -ne $selected){throw 'Drag changed selected UID'}
    Click 'CameraTop'
    if($detail.Current.Name -ne $selected -or !(Ready 'D7Notice').Current.Name.Contains($data.run)){throw 'Fallback identity mismatch'}
    [ordered]@{app_sha256=$data.app_sha256;run=$data.run;yaw_before=$before;yaw_after=$after;selected=$selected;projection=(Ready 'CameraStatus').Current.Name} | ConvertTo-Json
}
