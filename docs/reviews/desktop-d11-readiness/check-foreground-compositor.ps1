param([Parameter(Mandatory)][string]$Seed)

$ErrorActionPreference='Stop'
. (Join-Path $PSScriptRoot '../desktop-d10-comparison/installed-result-window.ps1')
Add-Type -AssemblyName System.Drawing
$shell=New-Object -ComObject WScript.Shell
$auto=[Windows.Automation.AutomationElement]
$desc=[Windows.Automation.TreeScope]::Descendants
$data=Get-Content -LiteralPath $Seed -Raw|ConvertFrom-Json
$shortcut=Join-Path ([Environment]::GetFolderPath('Programs')) 'Container Lab - Kiem tra.lnk'
$app=$shell.CreateShortcut($shortcut).TargetPath
if((Get-FileHash -LiteralPath $app).Hash -ne $data.app_sha256){throw 'Installed target changed'}
if(Get-Process ContainerLab -ErrorAction SilentlyContinue|Where-Object Path -eq $app){throw 'Edition already in use'}
$evidence=[ordered]@{app=$data.app_sha256;capture='GDI CopyFromScreen of foreground native window crop';windows=@()}
$oldContext=[ResultInput]::SetThreadDpiAwarenessContext([IntPtr](-4))
$previous=$env:CONTAINER_LAB_TEST_LIBRARY_ID

function WaitFor([scriptblock]$Read,[string]$Label) {
    $deadline=[DateTime]::UtcNow.AddSeconds(12)
    do { $result=& $Read; if($result){return $result}; Start-Sleep -Milliseconds 100 } while([DateTime]::UtcNow -lt $deadline)
    throw "Timed out: $Label"
}
function Read-Node($Window,[string]$Id) {
    $query=[Windows.Automation.PropertyCondition]::new($auto::AutomationIdProperty,$Id)
    $Window.FindFirst($desc,$query)
}
function Save-Foreground($Process,[string]$Name,$KnownNode) {
    [void]$shell.AppActivate($Process.Id)
    $window=WaitFor {
        $handle=[ResultInput]::GetForegroundWindow()
        if($handle -ne [IntPtr]::Zero) {
            $candidate=$auto::FromHandle($handle)
            if($handle -eq $Process.MainWindowHandle -or ($Name -eq 'settings' -and (Read-Node $candidate $KnownNode.Current.AutomationId))){$candidate}
        }
    } "$Name foreground window"
    Start-Sleep -Milliseconds 350
    $display=[Windows.Forms.Screen]::PrimaryScreen.WorkingArea
    $r=$window.Current.BoundingRectangle
    $left=[Math]::Max($display.Left,[int]$r.Left)
    $top=[Math]::Max($display.Top,[int]$r.Top)
    if($Name -eq 'settings'){
        $left=[Math]::Max($left,[int]($r.Left+0.25*$r.Width))
    }
    $size=[Drawing.Size]::new([Math]::Min($display.Right,[int]$r.Right)-$left,[Math]::Min($display.Bottom,[int]$r.Bottom)-$top)
    $bitmap=[Drawing.Bitmap]::new($size.Width,$size.Height)
    $graphics=[Drawing.Graphics]::FromImage($bitmap)
    try {
        $graphics.CopyFromScreen($left,$top,0,0,$size)
        $file="foreground-$Name.png"
        $bitmap.Save((Join-Path $PSScriptRoot $file),[Drawing.Imaging.ImageFormat]::Png)
        [ordered]@{window=$window.Current.Name;node=$KnownNode.Current.AutomationId;node_name=$KnownNode.Current.Name;image=$file;width=$size.Width;height=$size.Height}
    } finally { $graphics.Dispose();$bitmap.Dispose() }
}
try {
    $existing=Get-Process SystemSettings -ErrorAction SilentlyContinue|Where-Object MainWindowHandle -ne 0
    Start-Process 'ms-settings:display'
    $settings=WaitFor {Get-Process SystemSettings -ErrorAction SilentlyContinue|Where-Object MainWindowHandle -ne 0|Select-Object -First 1} 'Settings window'
    $settingsUI=$auto::FromHandle($settings.MainWindowHandle)
    $scale=WaitFor {Read-Node $settingsUI 'SystemSettings_Display_Scaling_ItemSizeOverride_ComboBox'} 'Windows scale selector'
    $selection=$scale.GetCurrentPattern([Windows.Automation.SelectionPattern]::Pattern)
    $evidence.restored_scale=($selection.Current.GetSelection()|Select-Object -First 1).Current.Name
    try { $evidence.windows+=Save-Foreground $settings 'settings' $scale }
    catch { $evidence.settings_capture_error=$_.Exception.Message }
    if(!$existing){[void]$settings.CloseMainWindow()}

    $env:CONTAINER_LAB_TEST_LIBRARY_ID=$data.library
    Start-Process -FilePath $shortcut
    $process=WaitFor {Get-Process ContainerLab -ErrorAction SilentlyContinue|Where-Object {$_.Path -eq $app -and $_.MainWindowHandle -ne 0}|Select-Object -First 1} 'D11 Start'
    $window=$auto::FromHandle($process.MainWindowHandle)
    $heading=WaitFor {Read-Node $window 'LibraryHeading'} 'D11 library'
    $evidence.windows+=Save-Foreground $process 'library' $heading
    $list=Read-Node $window 'LotList'
    $type=[Windows.Automation.PropertyCondition]::new($auto::ControlTypeProperty,[Windows.Automation.ControlType]::ListItem)
    $lot=WaitFor {$list.FindFirst($desc,$type)} 'synthetic lot'
    $lot.GetCurrentPattern([Windows.Automation.SelectionItemPattern]::Pattern).Select()
    $open=Read-Node $window 'OpenLot'
    $open.GetCurrentPattern([Windows.Automation.InvokePattern]::Pattern).Invoke()
    $grid=WaitFor { $node=Read-Node $window 'CargoGrid'; if($node -and $node.Current.IsEnabled){$node} } 'D11 cargo editor'
    $evidence.windows+=Save-Foreground $process 'editor' $grid
} finally {
    if($process -and !$process.HasExited){[void]$process.CloseMainWindow();[void]$process.WaitForExit(5000)}
    if($settings -and !$existing -and !$settings.HasExited){[void]$settings.CloseMainWindow()}
    if($oldContext -ne [IntPtr]::Zero){[void][ResultInput]::SetThreadDpiAwarenessContext($oldContext)}
    $env:CONTAINER_LAB_TEST_LIBRARY_ID=$previous
    ConvertTo-Json $evidence -Depth 6|Set-Content -LiteralPath (Join-Path $PSScriptRoot 'foreground-compositor.json') -Encoding utf8NoBOM
}
