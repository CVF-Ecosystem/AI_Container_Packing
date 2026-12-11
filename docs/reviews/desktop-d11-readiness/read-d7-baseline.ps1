$base=Join-Path $env:LOCALAPPDATA 'ContainerLabDesktop-D7'
$lnk=Join-Path ([Environment]::GetFolderPath('Programs')) 'Container Lab - Phuong an xep.lnk'
$target=(New-Object -ComObject WScript.Shell).CreateShortcut($lnk).TargetPath
$hashes=[ordered]@{shortcut=(Get-FileHash -LiteralPath $lnk).Hash;app=(Get-FileHash -LiteralPath $target).Hash;data_present=(Test-Path "$base/data");files=@()}
if($hashes.data_present){$hashes.files=@(Get-ChildItem -File -Recurse "$base/data"|Sort-Object FullName|ForEach-Object {[ordered]@{relative=[IO.Path]::GetRelativePath($base,$_.FullName);sha256=(Get-FileHash $_.FullName).Hash}})}
$hashes|ConvertTo-Json -Depth 5
