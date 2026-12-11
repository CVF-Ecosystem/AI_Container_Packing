param(
    [Parameter(Mandatory)][string]$Edition,
    [Parameter(Mandatory)][string]$ShortcutName,
    [Parameter(Mandatory)][string]$BuildRecord,
    [Parameter(Mandatory)][string]$BaselineRecord
)

$ErrorActionPreference = 'Stop'
if ($Edition -notmatch '\AD11-RC2\z') { throw 'Unexpected release edition' }
if ($ShortcutName -notmatch '\AContainer Lab - Kiem tra RC2\z') { throw 'Unexpected Start shortcut' }
Add-Type -AssemblyName System.IO.Compression
$project = (Resolve-Path (Join-Path $PSScriptRoot '../../../..')).Path
$build = Get-Content -LiteralPath $BuildRecord -Raw -Encoding UTF8 | ConvertFrom-Json
$baseline = Get-Content -LiteralPath $BaselineRecord -Raw -Encoding UTF8 | ConvertFrom-Json
$setup = (Resolve-Path -LiteralPath (Join-Path $project $build.installer)).Path
$dir = Join-Path $env:LOCALAPPDATA ('ContainerLabDesktop-{0}/app/{1}' -f $Edition,$build.payload_sha256.Substring(0,20))
$exe = Join-Path $dir 'ContainerLab.exe'
$lnk = Join-Path ([Environment]::GetFolderPath('Programs')) ($ShortcutName + '.lnk')

function Read-Hash([string]$Path) {
    (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash.ToLowerInvariant()
}
function Compare-Exact($Actual, $Expected, [string]$Label) {
    if ($Actual -cne $Expected) { throw "Mismatch in $Label" }
}

Compare-Exact (Read-Hash $setup) $build.installer_sha256 'installer SHA-256'
Compare-Exact (Read-Hash $exe) $build.app_sha256 'installed executable SHA-256'
Compare-Exact ([Diagnostics.FileVersionInfo]::GetVersionInfo($setup).ProductVersion) $build.version 'setup product version'
Compare-Exact ([Diagnostics.FileVersionInfo]::GetVersionInfo($exe).ProductVersion) $build.version 'installed product version'
Compare-Exact ((New-Object -ComObject WScript.Shell).CreateShortcut($lnk).TargetPath) $exe 'Start shortcut target'
$assembly = [Reflection.Assembly]::Load([IO.File]::ReadAllBytes($setup))
$resource = $assembly.GetManifestResourceStream('ContainerLab.Desktop.Payload')
$sha = [Security.Cryptography.SHA256]::Create()
try {
    $payloadHash = [BitConverter]::ToString($sha.ComputeHash($resource)).Replace('-', '').ToLowerInvariant()
    Compare-Exact $payloadHash $build.payload_sha256 'embedded payload SHA-256'
    $resource.Position = 0
    $zip = [IO.Compression.ZipArchive]::new($resource,[IO.Compression.ZipArchiveMode]::Read,$true)
    try {
        $entry = $zip.GetEntry('PACKAGE-MANIFEST.json')
        $entryStream = $entry.Open()
        try { $manifestHash = [BitConverter]::ToString($sha.ComputeHash($entryStream)).Replace('-', '').ToLowerInvariant() }
        finally { $entryStream.Dispose() }
        Compare-Exact (Read-Hash (Join-Path $dir 'PACKAGE-MANIFEST.json')) $manifestHash 'installed manifest SHA-256'
        $manifest = Get-Content -LiteralPath (Join-Path $dir 'PACKAGE-MANIFEST.json') -Raw -Encoding UTF8 | ConvertFrom-Json
        Compare-Exact $manifest.version $build.version 'manifest product version'
        Compare-Exact $manifest.product ('Container Lab Desktop ' + $Edition) 'manifest edition'
        Compare-Exact $manifest.target 'Windows x64' 'manifest platform'
        Compare-Exact $zip.Entries.Count (@($manifest.files.PSObject.Properties).Count + 1) 'embedded ZIP inventory'
        foreach ($file in $manifest.files.PSObject.Properties) {
            $member = $zip.GetEntry($file.Name)
            Compare-Exact $member.Length $file.Value.bytes ("embedded length " + $file.Name)
            $memberStream = $member.Open()
            try { $memberHash = [BitConverter]::ToString($sha.ComputeHash($memberStream)).Replace('-', '').ToLowerInvariant() }
            finally { $memberStream.Dispose() }
            Compare-Exact $memberHash $file.Value.sha256 ("embedded member " + $file.Name)
            Compare-Exact (Read-Hash (Join-Path $dir $file.Name)) $memberHash ("installed member " + $file.Name)
        }
        $entries = @($zip.Entries)
    } finally { $zip.Dispose() }
} finally { $resource.Dispose(); $sha.Dispose() }

foreach ($source in $manifest.build_source_sha256.PSObject.Properties) {
    Compare-Exact (Read-Hash (Join-Path $project $source.Name)) $source.Value ("source " + $source.Name)
}
foreach ($prior in $baseline.prior_release_and_review_files_sha256.PSObject.Properties) {
    Compare-Exact (Read-Hash (Join-Path $project $prior.Name)) $prior.Value ("inherited artifact " + $prior.Name)
}

[ordered]@{ build=$build; installation_dir_relative=('ContainerLabDesktop-{0}/app/{1}' -f $Edition,$build.payload_sha256.Substring(0,20));
    shortcut_relative=($ShortcutName + '.lnk'); files_verified=$entries.Count; source_files_verified=@($manifest.build_source_sha256.PSObject.Properties).Count;
    frozen_prior_files_verified=@($baseline.prior_release_and_review_files_sha256.PSObject.Properties).Count } | ConvertTo-Json -Depth 5
