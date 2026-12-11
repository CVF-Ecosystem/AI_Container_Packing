param(
    [ValidateSet('Fresh','Upgrade')][string]$Mode = 'Fresh',
    [switch]$DevelopmentHost,
    [switch]$PreflightOnly
)

$ErrorActionPreference = 'Stop'
$identityInfo = Get-Content -LiteralPath (Join-Path $PSScriptRoot 'identity.json') -Raw | ConvertFrom-Json
$programRoot = Join-Path ([Environment]::GetFolderPath('LocalApplicationData')) 'ContainerLabDesktop-D2'
$shortcut = Join-Path ([Environment]::GetFolderPath('Programs')) 'Container Lab Desktop.lnk'
$working = Join-Path $PSScriptRoot ('results-' + [Guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $working | Out-Null
$utf8 = New-Object Text.UTF8Encoding($false)

function Save-Json([string]$Name, $Data) {
    [IO.File]::WriteAllText((Join-Path $working $Name), ($Data | ConvertTo-Json -Depth 8) + "`n", $utf8)
}

function File-Hash([string]$Path) { (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash.ToLowerInvariant() }

function Test-Host {
    $os = Get-CimInstance Win32_OperatingSystem
    $processor = Get-CimInstance Win32_Processor | Select-Object -First 1
    $windowsIdentity = [Security.Principal.WindowsIdentity]::GetCurrent()
    $principal = New-Object Security.Principal.WindowsPrincipal($windowsIdentity)
    $adminSid = 'S-1-5-32-544'
    $adminMembership = ($windowsIdentity.Groups.Value -contains $adminSid) -or $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
    $devTools = @(Get-Command python.exe, py.exe, git.exe, node.exe, dotnet.exe, msbuild.exe -ErrorAction SilentlyContinue |
        Where-Object { $_.Source -notlike '*\Microsoft\WindowsApps\*' } | Select-Object -ExpandProperty Name -Unique)
    $activeAdapters = @(Get-NetAdapter -ErrorAction Stop | Where-Object Status -eq 'Up')
    $defaultRoutes = @(Get-NetRoute -ErrorAction Stop | Where-Object { $_.DestinationPrefix -in ('0.0.0.0/0', '::/0') })
    $machineGuid = (Get-ItemProperty -LiteralPath 'HKLM:\SOFTWARE\Microsoft\Cryptography' -Name MachineGuid).MachineGuid
    $hash = [Security.Cryptography.SHA256]::Create()
    try { $installationId = [BitConverter]::ToString($hash.ComputeHash($utf8.GetBytes($machineGuid))).Replace('-', '').ToLowerInvariant() }
    finally { $hash.Dispose() }
    [ordered]@{
        os = $os.Caption
        version = $os.Version
        build = $os.BuildNumber
        architecture = if ($processor.Architecture -eq 9) {'x64'} else { [string]$processor.Architecture }
        installation_id_sha256 = $installationId
        admin_account_observed = $adminMembership
        available_development_tools = $devTools
        non_loopback_adapters_up = $activeAdapters.Count
        default_routes = $defaultRoutes.Count
        local_installation_already_present = [bool]((Test-Path -LiteralPath $programRoot) -or (Test-Path -LiteralPath $shortcut))
        utc = [DateTime]::UtcNow.ToString('o')
    }
}

function Install-Exact([string]$SetupName, [string]$SetupHash, [string]$AppHash, [string]$Version) {
    $setup = Join-Path $PSScriptRoot $SetupName
    if ((File-Hash $setup) -cne $SetupHash) { throw "Unexpected installer SHA-256 for $SetupName" }
    $setupVersion = [Diagnostics.FileVersionInfo]::GetVersionInfo($setup).ProductVersion
    if ($Version -and $setupVersion -cne $Version) { throw 'Installer product version differs.' }
    if (([Reflection.AssemblyName]::GetAssemblyName($setup)).ProcessorArchitecture -ne 'Amd64') { throw 'Installer is not x64.' }
    $installed = Start-Process -FilePath $setup -ArgumentList '--quiet' -WindowStyle Hidden -PassThru -Wait
    if ($installed.ExitCode -ne 0) { throw "Setup exited $($installed.ExitCode)" }
    $link = (New-Object -ComObject WScript.Shell).CreateShortcut($shortcut)
    if ((File-Hash $link.TargetPath) -cne $AppHash) { throw 'Start shortcut targets another application.' }
    $folder = Split-Path $link.TargetPath
    if ($link.WorkingDirectory -ne $folder) { throw 'Start shortcut uses another working directory.' }
    if (([Reflection.AssemblyName]::GetAssemblyName($link.TargetPath)).ProcessorArchitecture -ne 'Amd64') { throw 'Installed app is not x64.' }
    $actualVersion = [Diagnostics.FileVersionInfo]::GetVersionInfo($link.TargetPath).ProductVersion
    if ($Version -and $actualVersion -cne $Version) { throw 'App product version differs.' }
    [ordered]@{ setup_sha256 = $SetupHash; setup_version = $setupVersion; app_sha256 = $AppHash; app_version = $actualVersion;
        target = $link.TargetPath; directory = $folder; payload_id = Split-Path $folder -Leaf }
}

function Invoke-Replay([string]$Phase, [string]$Package, [string]$Data) {
    $python = Join-Path $Package 'runtime/python/python.exe'
    & $python -E -s -B (Join-Path $PSScriptRoot 'verify_installed.py') $Phase $Package $Data $working
    if ($LASTEXITCODE -ne 0) { throw "Installed replay failed during $Phase" }
}

$before = Test-Host
Save-Json 'host-before.json' $before
$isCleanOffline = $before.architecture -eq 'x64' -and !$before.admin_account_observed -and
    !$before.available_development_tools -and !$before.non_loopback_adapters_up -and
    !$before.default_routes -and !$before.local_installation_already_present
if ($before.architecture -ne 'x64' -or (!$DevelopmentHost -and !$isCleanOffline)) {
    Write-Output "Preflight refused the requested clean offline check. See $working"
    exit 2
}
if ($PreflightOnly) { Write-Output $working; exit 0 }
if (Get-Process ContainerLab -ErrorAction SilentlyContinue) { throw 'Close the running Container Lab window before setup.' }

$libraryId = [Guid]::NewGuid().ToString('N')
$data = Join-Path $programRoot "test-libraries/$libraryId/data"
$localRun = [ordered]@{ mode = $Mode; development_host = [bool]$DevelopmentHost; clean_offline_preflight = $isCleanOffline;
    synthetic_library_id = $libraryId; synthetic_library_path = $data; setup = [ordered]@{} }
try {
    if ($Mode -eq 'Upgrade') {
        $d5 = Install-Exact $identityInfo.d5_setup_name $identityInfo.d5_setup_sha256 $identityInfo.d5_app_sha256 ''
        $localRun.setup.d5 = $d5
        Invoke-Replay 'd5-seed' $d5.directory $data
    }
    $d6 = Install-Exact $identityInfo.d6_setup_name $identityInfo.d6_setup_sha256 $identityInfo.d6_app_sha256 $identityInfo.d6_version
    $localRun.setup.d6 = $d6
    if ($d6.payload_id -cne $identityInfo.d6_payload_sha256.Substring(0,20)) { throw 'Installed payload identity differs.' }
    if ($Mode -eq 'Upgrade') {
        if ((File-Hash $d5.target) -cne $identityInfo.d5_app_sha256) { throw 'Prior installed app changed.' }
        Invoke-Replay 'd6-upgrade' $d6.directory $data
    } else {
        Invoke-Replay 'd6-fresh' $d6.directory $data
    }
    $after = Test-Host
    Save-Json 'host-after.json' $after
    if (!$DevelopmentHost -and ($after.non_loopback_adapters_up -or $after.default_routes)) { throw 'Network policy differed after replay.' }
    $localRun.status = 'AUTOMATED_REPLAY_PASSED_UI_CHECKS_PENDING'
} catch {
    $localRun.status = 'REPLAY_FAILED'
    $localRun.error = $_.Exception.Message
    throw
} finally {
    Save-Json 'replay.json' $localRun
    Write-Output $working
}
