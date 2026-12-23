@echo off
rem Simulasi antena yang belum punya hasil. Mengulang antena tertentu: JALANKAN_CST.bat 06
setlocal
cd /d "%~dp0"
if "%CST_DIR%"=="" set "CST_DIR=D:\CST\AMD64"
if not exist "%CST_DIR%\python\python.bat" (
  echo Python bawaan CST tidak ketemu di %CST_DIR%\python
  pause
  exit /b 1
)
set "PYTHONPATH=%CST_DIR%\python_cst_libraries"
echo Simulasi berjalan. Jangan tutup CST. Catatan: results\log.txt
call "%CST_DIR%\python\python.bat" -u tools\run_cst.py %* > results\log.txt 2>&1
type results\log.txt
pause
