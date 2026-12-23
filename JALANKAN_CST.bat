@echo off
rem Simulasi antena yang belum punya hasil. Mengulang antena tertentu: JALANKAN_CST.bat 06
setlocal
cd /d "%~dp0"
call tools\cari_cst.bat
if errorlevel 1 (
  pause
  exit /b 1
)
echo Simulasi berjalan. Jangan tutup CST. Catatan: results\log.txt
call "%CST_PY%" -u tools\run_cst.py %* > results\log.txt 2>&1
type results\log.txt
pause
