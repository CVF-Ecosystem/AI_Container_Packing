@echo off
setlocal
cd /d "%~dp0.."
if not exist ".cvf\runtime\m1-native\venv\Scripts\python.exe" (
  echo Khong tim thay moi truong solver cua du an.
  pause
  exit /b 1
)
".cvf\runtime\m1-native\venv\Scripts\python.exe" -B "app\container_app.py"
