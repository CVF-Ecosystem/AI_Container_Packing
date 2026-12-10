@echo off
setlocal
"%~dp0runtime\python\python.exe" -I -B "%~dp0packaging\start_windows_portable.py" %*
set "app_exit=%errorlevel%"
if not "%app_exit%"=="0" if "%~1"=="" pause
exit /b %app_exit%
