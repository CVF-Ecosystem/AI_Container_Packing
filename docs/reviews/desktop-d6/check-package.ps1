param([switch]$Installed)

$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.IO.Compression
$root = (Resolve-Path (Join-Path $PSScriptRoot '../../..')).Path
$build = Get-Content -LiteralPath (Join-Path $PSScriptRoot 'build.json') -Raw | ConvertFrom-Json
$setup = (Resolve-Path -LiteralPath (Join-Path $root $build.installer)).Path
$expectedVersion = (Get-Content -LiteralPath (Join-Path $root 'desktop/d6/RELEASE_VERSION') -Raw).Trim()

function Assert-Equal($Actual, $Expected, [string]$Description) {
    if ($Actual -cne $Expected) { throw "Mismatch in $Description" }
}

function Assert-X64Executable([string]$Path) {
    $reader = [IO.BinaryReader]::new([IO.File]::OpenRead($Path))
    try {
        $reader.BaseStream.Position = 0x3c
        $reader.BaseStream.Position = $reader.ReadUInt32()
        Assert-Equal $reader.ReadUInt32() 0x4550 'PE signature'
        Assert-Equal $reader.ReadUInt16() 0x8664 'x64 PE machine type'
    } finally { $reader.Dispose() }
}

Assert-Equal (Get-FileHash -LiteralPath $setup).Hash.ToLowerInvariant() $build.installer_sha256 'setup digest'
Assert-Equal $build.version $expectedVersion 'build version'
Assert-Equal ([IO.Path]::GetFileName($setup)) "Container-Lab-Desktop-$expectedVersion-Windows-x64-Setup.exe" 'setup filename'
Assert-Equal ([Diagnostics.FileVersionInfo]::GetVersionInfo($setup).ProductVersion) $expectedVersion 'setup PE product version'

$assembly = [Reflection.Assembly]::Load([IO.File]::ReadAllBytes($setup))
Assert-X64Executable $setup
$payload = $assembly.GetManifestResourceStream('ContainerLab.Desktop.Payload')
$sha = [Security.Cryptography.SHA256]::Create()
try {
    $payloadHash = [BitConverter]::ToString($sha.ComputeHash($payload)).Replace('-', '').ToLowerInvariant()
    Assert-Equal $payloadHash $build.payload_sha256 'embedded payload digest'
    $payload.Position = 0
    $zip = [IO.Compression.ZipArchive]::new($payload, [IO.Compression.ZipArchiveMode]::Read, $true)
    try {
        $reader = [IO.StreamReader]::new($zip.GetEntry('PACKAGE-MANIFEST.json').Open())
        try { $manifest = $reader.ReadToEnd() | ConvertFrom-Json } finally { $reader.Dispose() }
        Assert-Equal $manifest.target 'Windows x64' 'package architecture'
        Assert-Equal $manifest.version $expectedVersion 'manifest version'
        Assert-Equal $manifest.files.'ContainerLab.exe'.sha256 $build.app_sha256 'manifest application digest'
        Assert-Equal $manifest.files.'huong-dan.html'.sha256 $manifest.build_source_sha256.'desktop/d6/huong-dan.html' 'guide provenance'
        if (-not $manifest.build_source_sha256.'desktop/d6/RELEASE_VERSION') { throw 'Version source is missing' }

        $installedDirectory = $null
        if ($Installed) {
            $shortcutPath = Join-Path ([Environment]::GetFolderPath('Programs')) 'Container Lab Desktop.lnk'
            if (-not (Test-Path -LiteralPath $shortcutPath -PathType Leaf)) { throw 'Start menu shortcut is missing' }
            $shortcut = (New-Object -ComObject WScript.Shell).CreateShortcut($shortcutPath)
            $installedDirectory = Join-Path $env:LOCALAPPDATA ('ContainerLabDesktop-D2/app/' + $payloadHash.Substring(0, 20))
            $installedDirectory = (Resolve-Path -LiteralPath $installedDirectory).Path
            Assert-Equal $shortcut.TargetPath (Join-Path $installedDirectory 'ContainerLab.exe') 'Start menu target'
            Assert-Equal $shortcut.WorkingDirectory $installedDirectory 'Start menu working directory'
            Assert-Equal ([Diagnostics.FileVersionInfo]::GetVersionInfo($shortcut.TargetPath).ProductVersion) $expectedVersion 'app PE product version'
            Assert-X64Executable $shortcut.TargetPath
        }

        $entries = @($manifest.files.PSObject.Properties)
        Assert-Equal $zip.Entries.Count ($entries.Count + 1) 'ZIP member count'
        foreach ($item in $entries) {
            $entry = $zip.GetEntry($item.Name)
            Assert-Equal $entry.Length $item.Value.bytes "ZIP length for $($item.Name)"
            $stream = $entry.Open()
            try { $entryHash = [BitConverter]::ToString($sha.ComputeHash($stream)).Replace('-', '').ToLowerInvariant() }
            finally { $stream.Dispose() }
            Assert-Equal $entryHash $item.Value.sha256 "ZIP digest for $($item.Name)"
            if ($Installed) {
                $installedFile = Join-Path $installedDirectory $item.Name
                Assert-Equal (Get-FileHash -LiteralPath $installedFile).Hash.ToLowerInvariant() $entryHash "installed digest for $($item.Name)"
            }
        }
        if ($Installed) {
            $stream = $zip.GetEntry('PACKAGE-MANIFEST.json').Open()
            try { $manifestHash = [BitConverter]::ToString($sha.ComputeHash($stream)).Replace('-', '').ToLowerInvariant() }
            finally { $stream.Dispose() }
            Assert-Equal (Get-FileHash -LiteralPath (Join-Path $installedDirectory 'PACKAGE-MANIFEST.json')).Hash.ToLowerInvariant() $manifestHash 'installed manifest digest'
        }
        $sources = @($manifest.build_source_sha256.PSObject.Properties)
        foreach ($item in $sources) {
            $source = Join-Path $root $item.Name
            Assert-Equal (Get-FileHash -LiteralPath $source).Hash.ToLowerInvariant() $item.Value "source digest for $($item.Name)"
        }
        [ordered]@{
            version = $expectedVersion
            setup_sha256 = $build.installer_sha256
            app_sha256 = $build.app_sha256
            payload_sha256 = $payloadHash
            verified_zip_files = $zip.Entries.Count
            verified_source_files = $sources.Count
            checked_installed_files_and_start_shortcut = $Installed.IsPresent
            installed_payload_id = if ($Installed) { $payloadHash.Substring(0, 20) } else { $null }
        } | ConvertTo-Json
    } finally { $zip.Dispose() }
} finally {
    $sha.Dispose()
    $payload.Dispose()
}
