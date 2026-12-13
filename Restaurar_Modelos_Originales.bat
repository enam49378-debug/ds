@echo off
chcp 65001 >nul
echo =========================================================
choice /M "Esto borra los mods de modelos 3DS. Continuar"
if errorlevel 2 exit /b 0
echo Restaurando modelos originales de 3DS...
echo =========================================================
set MOD_DIR1=%APPDATA%\Citra\load\mods\000400000008c400\romfs\model\body
if exist "%MOD_DIR1%" (
    rmdir /S /Q "%MOD_DIR1%"
    echo [1/5] Mod en AppData Citra eliminado.
)

set MOD_DIR2=%~dp0Logica\HOME-original\Citra\user\load\mods\000400000008C400\romfs\model\body
if exist "%MOD_DIR2%" (
    rmdir /S /Q "%MOD_DIR2%"
    echo [2/5] Mod en F:\Seagate Citra eliminado.
)

set MOD_DIR3=%~dp0Logica\Azahar-2126.2\user\load\mods\000400000008C400\romfs\model\body
if exist "%MOD_DIR3%" (
    rmdir /S /Q "%MOD_DIR3%"
    echo [3/5] Mod en F:\Seagate Azahar eliminado.
)

set MOD_DIR4=%~dp0Logica\Puente-3DS\datos\mods\000400000008C400\romfs\model\body
if exist "%MOD_DIR4%" (
    rmdir /S /Q "%MOD_DIR4%"
    echo [4/5] Mod en Zakuro Puente-3DS datos eliminado.
)

set MOD_DIR5=%~dp0Logica\Puente-3DS\HOME\datos\mods\000400000008C400\romfs\model\body
if exist "%MOD_DIR5%" (
    rmdir /S /Q "%MOD_DIR5%"
    echo [5/5] Mod en Zakuro HOME datos eliminado.
)

echo.
echo =========================================================
echo El juego de 3DS ha vuelto al 100%% a sus modelos originales de fabrica.
echo Todos los respaldos originales se conservan intactos en:
echo %~dp0Respaldo_Modelos_Originales_3DS
echo =========================================================
pause
