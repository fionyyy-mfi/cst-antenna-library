@echo off
rem Pilih antena, bahan, dan frekuensi. CST terbuka dengan hasilnya.
setlocal
cd /d "%~dp0"
call tools\cari_cst.bat
if errorlevel 1 (
  pause
  exit /b 1
)
echo CST: %CST_DIR%
call "%CST_PY%" -u tools\buat_antena.py %*
pause
