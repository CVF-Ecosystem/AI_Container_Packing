param([string]$CompareTo)

$ErrorActionPreference = 'Stop'
$project = (Resolve-Path (Join-Path $PSScriptRoot '../../..')).Path
$programs = [Environment]::GetFolderPath('Programs')
$shell = New-Object -ComObject WScript.Shell
$editions = @(
    @('D2', 'Container Lab Desktop', 'desktop-d6'),
    @('D7', 'Container Lab - Phuong an xep', 'desktop-d7-result'),
    @('D8', 'Container Lab - Thu vien', 'desktop-d8-library'),
    @('D9', 'Container Lab - Nhap hang', 'desktop-d9-cargo'),
    @('D10', 'Container Lab - So sanh', 'desktop-d10-comparison')
)

function Read-Hash([string]$Path) {
    if (Test-Path -LiteralPath $Path -PathType Leaf) {
        return (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash.ToLowerInvariant()
    }
    return $null
}

$observed = [ordered]@{}
foreach ($entry in $editions) {
    $edition, $shortcutName, $evidenceName = $entry
    $buildPath = Join-Path $project "docs/reviews/$evidenceName/build.json"
    $build = Get-Content -LiteralPath $buildPath -Raw -Encoding utf8 | ConvertFrom-Json
    $shortcut = Join-Path $programs ($shortcutName + '.lnk')
    $root = Join-Path $env:LOCALAPPDATA ('ContainerLabDesktop-' + $edition)
    $data = Join-Path $root 'data/library.sqlite3'
    $installed = Join-Path $root ('app/' + $build.payload_sha256.Substring(0,20) + '/ContainerLab.exe')
    $installer = Join-Path $project $build.installer
    $actual = $shell.CreateShortcut($shortcut)
    if ($actual.TargetPath -ne $installed -or (Read-Hash $installed) -ne $build.app_sha256 -or
        (Read-Hash $installer) -ne $build.installer_sha256) {
        throw "Prior identity missing or changed for $edition"
    }
    $observed[$edition] = [ordered]@{ shortcut=Read-Hash $shortcut; application=Read-Hash $installed;
        installer=Read-Hash $installer; normal_library=Read-Hash $data;
        normal_library_wal=Read-Hash ($data + '-wal'); target_payload=$build.payload_sha256.Substring(0,20) }
}

$result = $observed | ConvertTo-Json -Depth 6
if ($CompareTo) {
    $expected = Get-Content -LiteralPath $CompareTo -Raw -Encoding utf8 | ConvertFrom-Json | ConvertTo-Json -Depth 6
    if (($result | ConvertFrom-Json | ConvertTo-Json -Depth 6) -cne $expected) { throw 'Prior edition baseline changed' }
}
$result
