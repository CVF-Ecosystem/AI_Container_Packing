[CmdletBinding()]
param([string]$IsolationDescription)

$ErrorActionPreference = 'Stop'
$setup = Join-Path $PSScriptRoot 'Container-Lab-Windows-x64-Setup.exe'
$checker = Join-Path $PSScriptRoot 'check-desktop.ps1'
$product = Join-Path ([Environment]::GetFolderPath('LocalApplicationData')) 'ContainerLabDesktop-D1'
$shortcut = Join-Path ([Environment]::GetFolderPath('Programs')) 'Container Lab Desktop D1.lnk'
$target = Join-Path $product 'app\2f50b22eb0779686ecc1\ContainerLab.exe'
$network = [Collections.Generic.List[object]]::new()
$issues = [Collections.Generic.List[string]]::new()
$result = [ordered]@{
    status = 'PREFLIGHT'; d04 = 'UNOBSERVED'; d05 = 'UNOBSERVED'
    startedAt = Get-Date -Format o; finishedAt = $null
    setupSha256 = $null; checkerSha256 = $null; account = $null
    windows = $null
    isolationDescription = $IsolationDescription; network = $network
    installStarted = $false; installerExitCode = $null
    productPath = $product; shortcut = $shortcut; executable = $target
    taskbar = $null; flow = $null; issues = $issues
}
$exitCode = 2
$dir = Join-Path $PSScriptRoot ('evidence-' + (Get-Date -Format 'yyyyMMdd-HHmmss') + '-' + $PID)
$null = New-Item -ItemType Directory -Path $dir

function Test-IsolatedNetwork([string]$stage) {
    $adapters = @(Get-NetAdapter -IncludeHidden | Select-Object Name, Status, InterfaceIndex, HardwareInterface, MediaConnectionState)
    $interfaces = @(Get-NetIPInterface | Select-Object InterfaceIndex, AddressFamily, ConnectionState)
    $routes = @(Get-NetRoute -PolicyStore ActiveStore | Where-Object DestinationPrefix -in '0.0.0.0/0', '::/0' |
        Select-Object InterfaceIndex, DestinationPrefix, NextHop)
    $openAdapters = @($adapters | Where-Object { $_.InterfaceIndex -ne 1 -and
        $_.Status -notin 'Disabled', 'Disconnected', 'Not Present', 'NotPresent', 'LowerLayerDown' })
    $openInterfaces = @($interfaces | Where-Object { $_.InterfaceIndex -ne 1 -and $_.ConnectionState -ne 'Disconnected' })
    $isolated = $interfaces.Count -gt 0 -and $openAdapters.Count -eq 0 -and $openInterfaces.Count -eq 0 -and $routes.Count -eq 0
    $network.Add([ordered]@{
        stage = $stage; observedAt = Get-Date -Format o; isolated = $isolated
        adapters = $adapters; ipInterfaces = $interfaces; defaultRoutes = $routes
        adaptersWithoutProvenDisconnect = $openAdapters; nonLoopbackInterfacesWithoutProvenDisconnect = $openInterfaces
    })
    return $isolated
}

function Confirm-IsolatedNetwork([string]$stage) {
    if (-not (Test-IsolatedNetwork $stage)) { throw "Network isolation failed at $stage." }
}

function Read-Account {
    $identity = [Security.Principal.WindowsIdentity]::GetCurrent()
    $principal = [Security.Principal.WindowsPrincipal]::new($identity)
    $rawGroups = @(& (Join-Path $env:SystemRoot 'System32\whoami.exe') /groups /fo csv /nh)
    if ($LASTEXITCODE -ne 0) { throw 'Windows could not enumerate the current token.' }
    $groups = @($rawGroups | ConvertFrom-Csv -Header Name, Type, Sid, Attributes)
    $adminGroups = @($groups | Where-Object Sid -in 'S-1-5-32-544', 'S-1-5-114')
    $integrityGroups = @($groups | Where-Object Sid -like 'S-1-16-*')
    $local = $groups.Sid -contains 'S-1-5-113'
    $interactive = [Environment]::UserInteractive -and (Get-Process -Id $PID).SessionId -gt 0 -and $groups.Sid -contains 'S-1-5-4'
    $adminRole = $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
    [ordered]@{
        name = $identity.Name; sid = $identity.User.Value; local = $local; interactive = $interactive
        administratorsRoleEffective = $adminRole; administratorsTokenGroups = $adminGroups
        integritySids = @($integrityGroups.Sid); tokenGroups = $groups
        standardMedium = $interactive -and !$adminRole -and $adminGroups.Count -eq 0 -and
            $integrityGroups.Count -eq 1 -and $integrityGroups[0].Sid -eq 'S-1-16-8192'
    }
}

function Wait-VerifiedProcess($process, [int]$seconds, [string]$stage) {
    $timer = [Diagnostics.Stopwatch]::StartNew()
    try {
        while (-not $process.WaitForExit(2000)) {
            if ($timer.Elapsed.TotalSeconds -ge $seconds) { throw "Timed out at $stage." }
            Confirm-IsolatedNetwork $stage
        }
        Confirm-IsolatedNetwork $stage
        return $process.ExitCode
    } finally {
        if (-not $process.HasExited) { $process.Kill() }
        $process.Dispose()
    }
}

function Save-TaskbarEvidence {
    Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes, System.Drawing
    $uia = [Windows.Automation.AutomationElement]
    $children = [Windows.Automation.TreeScope]::Children
    $descendants = [Windows.Automation.TreeScope]::Descendants
    $trayClass = [Windows.Automation.PropertyCondition]::new($uia::ClassNameProperty, 'Shell_TrayWnd')
    $tray = $uia::RootElement.FindFirst($children, $trayClass)
    if (-not $tray) { throw 'The primary Windows taskbar could not be found.' }
    Start-Process -FilePath $shortcut
    $desktop = $null
    try {
        $deadline = [datetime]::UtcNow.AddSeconds(15)
        do {
            Start-Sleep -Milliseconds 250
            $desktop = Get-Process -Name ContainerLab -ErrorAction SilentlyContinue | Where-Object Path -eq $target | Select-Object -First 1
            $buttons = @($tray.FindAll($descendants, [Windows.Automation.Condition]::TrueCondition) |
                Where-Object { $_.Current.ControlType -eq [Windows.Automation.ControlType]::Button -and
                    $_.Current.Name -like '*Container Lab*' -and !$_.Current.IsOffscreen })
        } until (($desktop -and $desktop.MainWindowHandle -ne [IntPtr]::Zero -and $buttons.Count) -or [datetime]::UtcNow -ge $deadline)
        if (-not $desktop -or $desktop.MainWindowHandle -eq [IntPtr]::Zero -or !$buttons.Count) {
            throw 'The D1 window or its visible taskbar button could not be observed.'
        }
        $rectangle = $buttons[0].Current.BoundingRectangle
        $bitmap = [Drawing.Bitmap]::new([int]$rectangle.Width, [int]$rectangle.Height)
        $graphics = [Drawing.Graphics]::FromImage($bitmap)
        try {
            $graphics.CopyFromScreen([int]$rectangle.Left, [int]$rectangle.Top, 0, 0, $bitmap.Size)
            $bitmap.Save((Join-Path $dir 'taskbar-button.png'), [Drawing.Imaging.ImageFormat]::Png)
        } finally { $graphics.Dispose(); $bitmap.Dispose() }
        return [ordered]@{ button = $buttons[0].Current.Name; window = $desktop.MainWindowTitle; processId = $desktop.Id }
    } finally {
        if ($desktop -and !$desktop.HasExited -and (!$desktop.CloseMainWindow() -or !$desktop.WaitForExit(12000))) {
            throw 'D1 did not exit normally from the taskbar verification.'
        }
    }
}

try {
    $result.setupSha256 = (Get-FileHash -LiteralPath $setup -Algorithm SHA256).Hash
    $result.checkerSha256 = (Get-FileHash -LiteralPath $checker -Algorithm SHA256).Hash
    if ($result.setupSha256 -ne '90a53846ab27f6dcc4cfb7ed175ce283b5c5325f747d3b5ae63aaaf6c4b9a5e7' -or
        $result.checkerSha256 -ne '62f3d97ced820f50c02f8e6faa53a837843516cf5be4be91610276e18d7f19e4') {
        throw 'The setup or desktop checker does not match the reviewed bytes.'
    }
    $result.account = Read-Account
    $result.windows = Get-CimInstance Win32_OperatingSystem | Select-Object Caption, Version, BuildNumber, OSArchitecture
    if (!$result.account.standardMedium) { $issues.Add('The current token does not prove a standard interactive medium-integrity account.') }
    if (!(Test-IsolatedNetwork 'preflight')) { $issues.Add('Active adapters, connected non-loopback interfaces, routes, or missing inventory prevent an isolation claim.') }
    if ([string]::IsNullOrWhiteSpace($IsolationDescription)) { $issues.Add('Record how this test machine or guest was already isolated.') }
    if (![Environment]::Is64BitProcess -or $env:PROCESSOR_ARCHITECTURE -ne 'AMD64' -or $PSVersionTable.PSEdition -ne 'Desktop' -or
        $PSVersionTable.PSVersion.Major -ne 5 -or $PSVersionTable.PSVersion.Minor -ne 1) {
        $issues.Add('Use x64 Windows PowerShell 5.1 on an x64 Windows desktop.')
    }
    if ((Test-Path -LiteralPath $product) -or (Test-Path -LiteralPath $shortcut)) { $issues.Add('Use a clean test account without a previous D1 installation or saved lot.') }
    if ($issues.Count) { throw 'Preflight refused installation.' }

    $result.status = 'RUNNING'
    Confirm-IsolatedNetwork 'before-setup'
    $result.installStarted = $true
    $process = Start-Process -FilePath $setup -ArgumentList '--quiet' -PassThru
    $result.installerExitCode = Wait-VerifiedProcess $process 60 'setup'
    if ($result.installerExitCode -ne 0) { throw "Setup exited with code $($result.installerExitCode)." }
    $shell = New-Object -ComObject WScript.Shell
    if (!(Test-Path -LiteralPath $shortcut -PathType Leaf) -or $shell.CreateShortcut($shortcut).TargetPath -ne $target -or
        (Get-FileHash -LiteralPath $target -Algorithm SHA256).Hash -ne 'd31dbbe7d9b1e1d91c0663372b07bd77ad5a64418a97131723e86441369e05c5') {
        throw 'The installed Start shortcut or desktop executable does not match the reviewed setup.'
    }
    $result.taskbar = Save-TaskbarEvidence
    Confirm-IsolatedNetwork 'before-named-lot-flow'
    $sandboxTemp = Join-Path $dir 'temp'
    $null = New-Item -ItemType Directory -Path $sandboxTemp
    $previousTemp = $env:TEMP
    $previousTmp = $env:TMP
    try {
        $env:TEMP = $sandboxTemp
        $env:TMP = $sandboxTemp
        $powershell = Join-Path $env:SystemRoot 'System32\WindowsPowerShell\v1.0\powershell.exe'
        $process = Start-Process -FilePath $powershell -ArgumentList "-NoProfile -File `"$checker`" -EvidenceDirectory `"$dir`"" `
            -PassThru -WindowStyle Hidden -RedirectStandardError (Join-Path $dir 'desktop-flow.stderr.txt')
    } finally { $env:TEMP = $previousTemp; $env:TMP = $previousTmp }
    $flowExit = Wait-VerifiedProcess $process 250 'named-lot-flow'
    if ($flowExit -ne 0) { throw "Desktop workflow exited with code $flowExit." }
    $result.flow = Get-Content -LiteralPath (Join-Path $dir 'desktop-flow.json') -Encoding UTF8 -Raw | ConvertFrom-Json
    $lots = Join-Path $product 'data\lots'
    if ([IO.Path]::GetDirectoryName($result.flow.savedLotPath) -ne $lots -or $result.flow.remainingWorkers -ne 0 -or
        !(Test-Path -LiteralPath (Join-Path $dir 'desktop-result.png') -PathType Leaf)) { throw 'The saved lot, screenshot or cleanup evidence is missing.' }
    $lot = Get-Content -LiteralPath $result.flow.savedLotPath -Encoding UTF8 -Raw | ConvertFrom-Json
    $bundle = $lot.result.bundle
    if ($lot.name -cne $result.flow.lot -or $lot.result.units -ne 5 -or [decimal]$lot.result.mass_kg -ne 54 -or
        $bundle.plan.source.run_id -ne $bundle.run.run_id -or $bundle.run.evidence_kind -ne 'RUNTIME_EXECUTION' -or
        $bundle.plan.plan_validation -ne 'VALIDATED_DECLARED_CHECKS' -or $bundle.native_result.Time -le 0 -or
        $bundle.native_result.Solution.NumberOfItems -ne 5 -or $bundle.native_result.Solution.ItemWeight -ne 54 -or
        (Get-FileHash -LiteralPath $result.flow.savedLotPath).Hash -ne $result.flow.retainedFileSha256) {
        throw 'Stored solver output, validated plan or saved bytes do not match the observed result.'
    }
    Copy-Item -LiteralPath $result.flow.savedLotPath -Destination (Join-Path $dir 'saved-lot.json')
    $left = @(Get-CimInstance Win32_Process | Where-Object { $_.ExecutablePath -like "$product\app\*" })
    if ($left.Count) { throw 'A D1 process remained after the workflow exited.' }
    Confirm-IsolatedNetwork 'after-workflow'
    $result.status = 'EVIDENCE_READY_FOR_REVIEW'
    $result.d04 = 'PENDING_INDEPENDENT_REVIEW'
    $result.d05 = 'PENDING_INDEPENDENT_REVIEW'
    $exitCode = 0
} catch {
    if ($result.installStarted) { $result.status = 'FAILED_OR_INCONCLUSIVE' } else { $result.status = 'BLOCKED_PREFLIGHT' }
    $issues.Add($_.Exception.Message)
} finally {
    $result.finishedAt = Get-Date -Format o
    $result | ConvertTo-Json -Depth 12 | Set-Content -LiteralPath (Join-Path $dir 'result.json') -Encoding UTF8
    Write-Output "$($result.status) | D04=$($result.d04) | D05=$($result.d05) | $dir"
    $issues | ForEach-Object { Write-Output $_ }
}
exit $exitCode
