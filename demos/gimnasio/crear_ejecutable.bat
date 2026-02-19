@echo off
echo ==========================================
echo GENERANDO EJECUTABLE GYM PRO (VENV)
echo ==========================================

REM Comprobar si existe el entorno virtual
if not exist "venv" (
    echo Creando entorno virtual...
    python -m venv venv
)

echo Instalando dependencias en el entorno virtual...
.\venv\Scripts\python -m pip install pyinstaller pywebview

echo.
echo Limpiando construcciones anteriores...
if exist "build" rmdir /s /q build
if exist "dist" rmdir /s /q dist
if exist "*.spec" del /q *.spec

echo.
echo Creando ejecutable...
.\venv\Scripts\python -m PyInstaller --noconfirm --onefile --windowed --name "GymPro" ^
    --icon "icon.ico" ^
    --add-data "index.html;." ^
    --add-data "script.js;." ^
    --add-data "style.css;." ^
    --add-data "license-system.js;." ^
    --hidden-import=webview ^
    app.py

echo.
if exist "dist\GymPro.exe" (
    echo ==========================================
    echo EXITO: El ejecutable se creo en la carpeta 'dist'
    echo ==========================================
) else (
    echo ==========================================
    echo ERROR: No se pudo crear el ejecutable.
    echo ==========================================
)
pause
