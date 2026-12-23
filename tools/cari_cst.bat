@echo off
rem Cari CST Studio Suite di semua drive. Hasil: CST_DIR (folder AMD64) dan CST_PY.
if defined CST_DIR if exist "%CST_DIR%\python_cst_libraries\cst\__init__.py" goto python
set "CST_DIR="
for %%d in (C D E F G H I J) do if exist %%d:\ for /d %%i in ("%%d:\CST*" "%%d:\Program Files\CST*" "%%d:\Program Files (x86)\CST*") do if exist "%%~i\AMD64\python_cst_libraries\cst\__init__.py" set "CST_DIR=%%~i\AMD64"
if defined CST_DIR goto python
echo CST tidak ketemu otomatis.
set /p "CST_DIR=Tempel folder AMD64 milik CST, contoh D:\CST\AMD64: "
if exist "%CST_DIR%\python_cst_libraries\cst\__init__.py" goto python
echo Folder itu tidak berisi python_cst_libraries.
exit /b 1
:python
set "CST_PY=python"
if exist "%CST_DIR%\python\python.bat" set "CST_PY=%CST_DIR%\python\python.bat"
set "PYTHONPATH=%CST_DIR%\python_cst_libraries"
exit /b 0
