@echo off
setlocal
cd /d "%~dp0"

py -3.14 -m PyInstaller --clean --noconfirm ForestSurvivor.spec
if errorlevel 1 (
    echo.
    echo Build failed. Review the PyInstaller output above.
    exit /b 1
)

echo.
echo Build complete: dist\ForestSurvivor.exe
endlocal
