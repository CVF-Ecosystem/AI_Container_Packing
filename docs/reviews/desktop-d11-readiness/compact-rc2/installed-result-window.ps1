$ErrorActionPreference='Stop'
Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes, PresentationCore, PresentationFramework
Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
public static class ResultInput {
    [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
    [DllImport("user32.dll")] public static extern IntPtr SetThreadDpiAwarenessContext(IntPtr awareness);
    [DllImport("user32.dll")] public static extern void mouse_event(uint flags,uint dx,uint dy,uint data,UIntPtr info);
}
'@
Add-Type -AssemblyName System.Windows.Forms
function Invoke-InstalledResult([string]$Seed, [string]$Shortcut, [scriptblock]$Probe, [scriptblock]$BeforeOpen) {
    $data = Get-Content -Raw -Encoding utf8 $Seed | ConvertFrom-Json
    $shortcutPath = Join-Path ([Environment]::GetFolderPath('Programs')) ($Shortcut + '.lnk')
    $app = (New-Object -ComObject WScript.Shell).CreateShortcut($shortcutPath).TargetPath
    if ((Get-FileHash -LiteralPath $app).Hash -ne $data.app_sha256) {throw 'Start target hash mismatch'}
    if (Get-Process ContainerLab -ErrorAction SilentlyContinue | Where-Object Path -eq $app) {throw 'Edition already in use'}
    $uia=[Windows.Automation.AutomationElement]
    $desc=[Windows.Automation.TreeScope]::Descendants
    function WaitFor([ScriptBlock]$probe, [string]$label) {
        $clock=[Diagnostics.Stopwatch]::StartNew()
        do {
            $value=& $probe
            if ($value) {return $value}
            Start-Sleep -Milliseconds 25
        } while ($clock.Elapsed.TotalSeconds -lt 15)
        throw "Timed out: $label"
    }
    function FindId($id) {
        $cond=[Windows.Automation.PropertyCondition]::new($uia::AutomationIdProperty,$id)
        $window.FindFirst($desc,$cond)
    }
    function Ready($id) {WaitFor { $e=FindId $id; if ($e -and $e.Current.IsEnabled) {$e} } $id}
    function Click($id) {(Ready $id).GetCurrentPattern([Windows.Automation.InvokePattern]::Pattern).Invoke()}
    function FirstItem($id) {
        $cond=[Windows.Automation.PropertyCondition]::new($uia::ControlTypeProperty,[Windows.Automation.ControlType]::ListItem)
        WaitFor {(Ready $id).FindFirst($desc,$cond)} $id
    }
    function SelectNode($e) { $e.GetCurrentPattern([Windows.Automation.SelectionItemPattern]::Pattern).Select() }
    $previous = $env:CONTAINER_LAB_TEST_LIBRARY_ID
    $oldContext=[ResultInput]::SetThreadDpiAwarenessContext([IntPtr](-4))
    try {
        $env:CONTAINER_LAB_TEST_LIBRARY_ID=$data.library
        Start-Process -FilePath $shortcutPath
        $proc=WaitFor { Get-Process ContainerLab -ErrorAction SilentlyContinue | Where-Object { $_.Path -eq $app -and $_.MainWindowHandle -ne 0 } | Select-Object -First 1 } 'Start application'
        $window=$uia::FromHandle($proc.MainWindowHandle)
        SelectNode (FirstItem 'LotList')
        if ($data.edition -ne 'D7') {Click 'OpenLot'}
        $cond=[Windows.Automation.PropertyCondition]::new($uia::ClassNameProperty,'Expander')
        $history=WaitFor {$window.FindAll($desc,$cond) | Where-Object {$_.Current.Name -like 'Lịch sử*'} | Select-Object -First 1} 'saved history'
        $expand=$history.GetCurrentPattern([Windows.Automation.ExpandCollapsePattern]::Pattern)
        if ($expand.Current.ExpandCollapseState -eq 'Collapsed') {$expand.Expand()}
        SelectNode (FirstItem 'RunList')
        if ($BeforeOpen) { & $BeforeOpen }
        $open=Ready 'OpenResults'
        $watch=[Diagnostics.Stopwatch]::StartNew()
        $open.GetCurrentPattern([Windows.Automation.InvokePattern]::Pattern).Invoke()
        $summary=WaitFor {$e=FindId 'D7Summary'; if ($e -and $e.Current.Name.Contains(($data.placed.ToString() + '/' + $data.total))) {$e.Current.Name} } 'saved result summary'
        $grid=Ready 'D7Parts'
        $selectable=$watch.Elapsed.TotalSeconds
        & $Probe
    } finally {
        if ($proc -and !$proc.HasExited) { [void]$proc.CloseMainWindow();[void]$proc.WaitForExit(5000) }
        [void][ResultInput]::SetThreadDpiAwarenessContext($oldContext)
        $env:CONTAINER_LAB_TEST_LIBRARY_ID=$previous
    }
}
