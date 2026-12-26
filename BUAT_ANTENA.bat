@echo off
rem Tanpa perintah: buka tampilan aplikasi. Dengan perintah: langsung simulasi, contoh BUAT_ANTENA.bat 2x2 FR4 2.4
setlocal
cd /d "%~dp0"
call tools\cari_cst.bat
if errorlevel 1 (
  pause
  exit /b 1
)
echo CST: %CST_DIR%
if "%~1"=="" (
  call "%CST_PY%" -u tools\aplikasi.py
) else (
  call "%CST_PY%" -u tools\buat_antena.py %*
)
pause
