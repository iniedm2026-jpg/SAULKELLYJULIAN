@echo off
rem ============================================================================
rem  MIRAFLORES LOCKS SIMULATOR v1.6 - Simulador Interactivo 3D ^| Canal de Panama
rem  Abre el simulador (un solo archivo HTML autocontenido) en Microsoft Edge o
rem  Google Chrome, en una ventana de aplicacion sin barras del navegador.
rem  No necesita instalacion, servidor ni Internet.
rem ============================================================================
setlocal EnableExtensions
title MIRAFLORES LOCKS SIMULATOR v1.6
set "HTML=%~dp0MIRAFLORES_LOCKS.html"

if not exist "%HTML%" (
  echo.
  echo  ERROR: no se encuentra MIRAFLORES_LOCKS.html junto a este archivo.
  echo  Carpeta: "%~dp0"
  echo.
  pause
  exit /b 1
)

rem Ruta del archivo convertida a URL file:/// (admite espacios y acentos)
set "URL="
for /f "usebackq delims=" %%U in (`powershell -NoProfile -ExecutionPolicy Bypass -Command "[Uri]::new('%HTML%').AbsoluteUri"`) do set "URL=%%U"
if not defined URL set "URL=%HTML%"

set "BROWSER="
if defined MIRAFLORES_BROWSER call :probar "%MIRAFLORES_BROWSER%"
call :probar "%ProgramFiles(x86)%\Microsoft\Edge\Application\msedge.exe"
call :probar "%ProgramFiles%\Microsoft\Edge\Application\msedge.exe"
call :probar "%LocalAppData%\Microsoft\Edge\Application\msedge.exe"
call :probar "%ProgramFiles%\Google\Chrome\Application\chrome.exe"
call :probar "%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe"
call :probar "%LocalAppData%\Google\Chrome\Application\chrome.exe"

echo.
echo  MIRAFLORES LOCKS SIMULATOR v1.6 - Simulador Interactivo 3D ^| Canal de Panama
echo  -----------------------------------------------------------------------
if not defined BROWSER goto predeterminado
echo  Abriendo con: "%BROWSER%"
start "" "%BROWSER%" --app="%URL%" --start-maximized --autoplay-policy=no-user-gesture-required --ignore-gpu-blocklist
goto fin

:predeterminado
echo  AVISO: no se encontro Microsoft Edge ni Google Chrome.
echo  Se abrira con el navegador predeterminado (necesita WebGL 2).
start "" "%HTML%"

:fin
echo.
echo  La carga inicial tarda unos segundos (el mundo se genera al abrir).
echo  Consejo: F11 alterna pantalla completa. Esc abre el menu de pausa.
echo.
timeout /t 6 >nul
endlocal
exit /b 0

:probar
if defined BROWSER exit /b 0
if exist "%~1" set "BROWSER=%~1"
exit /b 0
