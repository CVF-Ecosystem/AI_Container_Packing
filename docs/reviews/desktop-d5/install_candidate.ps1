param()
$ErrorActionPreference='Stop'
$root=(Resolve-Path (Join-Path $PSScriptRoot '../../..')).Path
$projectTemp=(Resolve-Path (Join-Path $root '.cvf/runtime')).Path
$build=Get-Content (Join-Path $PSScriptRoot 'build.json') -Raw | ConvertFrom-Json
$setup=(Resolve-Path $build.installer).Path
if((Get-FileHash -LiteralPath $setup).Hash -ne $build.installer_sha256){throw 'Unexpected installer identity'}
$dll=[Reflection.Assembly]::Load([IO.File]::ReadAllBytes($setup))
$stream=$dll.GetManifestResourceStream('ContainerLab.Desktop.Payload')
$zip=Join-Path $projectTemp 'd5-payload.zip'
try {
    $target=[IO.File]::Open($zip,[IO.FileMode]::Create)
    try {$stream.CopyTo($target)} finally {$target.Dispose()}
} finally {$stream.Dispose()}
if((Get-FileHash -LiteralPath $zip).Hash -ne $build.payload_sha256){throw 'Embedded archive mismatch'}
$p=Start-Process -FilePath $setup -ArgumentList '--quiet' -WindowStyle Hidden -PassThru -Wait
if($p.ExitCode){throw "Setup exited $($p.ExitCode)"}
$link=Join-Path ([Environment]::GetFolderPath('Programs')) 'Container Lab Desktop.lnk'
$exe=(New-Object -ComObject WScript.Shell).CreateShortcut($link).TargetPath
if((Get-FileHash -LiteralPath $exe).Hash -ne $build.app_sha256){throw 'Shortcut does not target the expected program'}
[ordered]@{exe=$exe;shortcut=$link;payload=$zip;setupSha256=$build.installer_sha256;exeSha256=$build.app_sha256} | ConvertTo-Json | Set-Content (Join-Path $PSScriptRoot 'installation.json') -Encoding UTF8
