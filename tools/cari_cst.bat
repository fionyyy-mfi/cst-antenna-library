@echo off
rem Cari CST Studio Suite di semua drive. Hasil: CST_DIR (folder AMD64) dan CST_PY.
if defined CST_DIR if exist "%CST_DIR%\python_cst_libraries\cst\__init__.py" goto python
set "CST_DIR="
for %%d in (C D E F G H I J) do if exist %%d:\ for /d %%i in ("%%d:\CST*" "%%d:\Program Files\CST*" "%%d:\Program Files (x86)\CST*") do if exist "%%~i\AMD64\python_cst_libraries\cst\__init__.py" set "CST_DIR=%%~i\AMD64"
if defined CST_DIR goto python
echo CST tidak ketemu otomatis.
set /p "CST_DIR=Tempel folder AMD64 milik CST, contoh D:\CST\AMD64: "
if not defined CST_DIR exit /b 1
rem Buang tanda kutip dari "Copy as path", dan terima juga folder induknya
set "CST_DIR=%CST_DIR:"=%"
if exist "%CST_DIR%\AMD64" set "CST_DIR=%CST_DIR%\AMD64"
if exist "%CST_DIR%\python_cst_libraries\cst\__init__.py" goto python
echo.
echo Folder itu tidak punya python_cst_libraries, jadi simulasi otomatis tidak bisa jalan.
echo Pustaka itu baru ada di CST 2021 ke atas. CST yang lebih lama tetap bisa memakai desainnya:
echo buka BuatAntena.exe, simpan desainnya, lalu jalankan file .bas di CST lewat Macros.
exit /b 1
:python
set "CST_PY=python"
if exist "%CST_DIR%\python\python.bat" set "CST_PY=%CST_DIR%\python\python.bat"
set "PYTHONPATH=%CST_DIR%\python_cst_libraries"
exit /b 0
