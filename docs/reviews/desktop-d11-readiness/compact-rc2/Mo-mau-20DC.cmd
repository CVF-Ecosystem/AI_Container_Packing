@echo off
setlocal
set "CONTAINER_LAB_TEST_LIBRARY_ID=5ed40440ef1b4d79a84e71f08c159287"
powershell.exe -NoProfile -Command "Start-Process -FilePath (Join-Path ([Environment]::GetFolderPath('Programs')) 'Container Lab - Kiem tra RC2.lnk')"
