param([Parameter(Mandatory)][string]$Seed,[Parameter(Mandatory)][string]$Shortcut)
. (Join-Path $PSScriptRoot 'installed-result-window.ps1')
Invoke-InstalledResult $Seed $Shortcut {
    $range=(Ready 'D7Yaw').GetCurrentPattern([Windows.Automation.RangeValuePattern]::Pattern)
    $gridPattern=$grid.GetCurrentPattern([Windows.Automation.GridPattern]::Pattern)
    $detail=Ready 'D7Detail'
    for ($i=0;$i -lt $gridPattern.Current.RowCount;$i++) {
        $cell=$gridPattern.GetItem($i,0)
        $row=[Windows.Automation.TreeWalker]::ControlViewWalker.GetParent($cell)
        SelectNode $row
        if ($detail.Current.Name -match 'STACK-B-002') {break}
    }
    $selected=$detail.Current.Name
    if ($selected -notmatch '300 mm' -or $selected -notmatch 'STACK-A-001') {throw "Incorrect upper carton: $selected"}
    Click 'CameraTop'
    $top=(Ready 'CameraStatus').Current.Name
    if (!$top.Contains('X/Y') -or $detail.Current.Name -ne $selected) {throw 'Top projection or selected UID changed'}
    Click 'CameraDoor'
    $door=(Ready 'CameraStatus').Current.Name
    if (!$door.Contains('Y/Z') -or $detail.Current.Name -ne $selected) {throw 'Door projection or selected UID changed'}
    Click 'CameraHome'
    $initial=$range.Current.Value
    $cut=(Ready 'D7Restore').Current.BoundingRectangle
    $box=$window.Current.BoundingRectangle
    $point=[Drawing.Point]::new([int]($box.X+$box.Width*0.5),[int]($cut.Bottom+45))
    $cursor=[Windows.Forms.Cursor]::Position
    try {
        [void](New-Object -ComObject WScript.Shell).AppActivate($proc.Id)
        if ([ResultInput]::GetForegroundWindow() -ne $proc.MainWindowHandle) {throw 'Exact result window lacks foreground'}
        [Windows.Forms.Cursor]::Position=$point
        [ResultInput]::mouse_event(2,0,0,0,[UIntPtr]::Zero)
        for ($step=1;$step -le 5;$step++) {
            [Windows.Forms.Cursor]::Position=[Drawing.Point]::new($point.X+$step*12,$point.Y+$step*3)
            Start-Sleep -Milliseconds 40
        }
    } finally {
        [ResultInput]::mouse_event(4,0,0,0,[UIntPtr]::Zero)
        [Windows.Forms.Cursor]::Position=$cursor
    }
    $result=WaitFor { $v=$range.Current.Value; if ([math]::Abs($v-$initial) -gt 10) {$v} } 'drag orbit'
    if ($detail.Current.Name -ne $selected) {throw 'Drag orbit changed selected carton'}
    $notice=(Ready 'D7Notice').Current.Name
    if (!$notice.Contains($data.run)) {throw 'Incorrect run in saved-result page'}
    [ordered]@{app_sha256=$data.app_sha256;run=$data.run;selection=$selected;projection_top=$top;projection_door=$door;
        yaw_before=$initial;yaw_after=$result;retained_selection=$detail.Current.Name;source=$notice} | ConvertTo-Json
}
