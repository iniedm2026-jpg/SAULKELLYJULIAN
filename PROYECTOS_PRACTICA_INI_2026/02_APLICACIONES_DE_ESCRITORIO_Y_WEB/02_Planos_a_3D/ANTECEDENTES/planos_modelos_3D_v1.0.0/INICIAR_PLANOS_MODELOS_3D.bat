@echo off
rem INICIAR_PLANOS_MODELOS_3D.bat - abre la herramienta "Planos y modelos 3D" en el PC.
rem La herramienta es un unico archivo HTML (three.js, pdf.js y la aplicacion van dentro): no necesita servidor,
rem instalacion ni Internet. Las carpetas "complementos" (lector STEP/IGES) y "ejemplos" (pasamanos MG 57) son
rem opcionales y deben estar junto al HTML.
setlocal EnableExtensions
title Planos y modelos 3D
set "HERE=%~dp0"
set "HTML=%~dp0PLANOS_MODELOS_3D.html"

if exist "%HTML%" goto buscar
echo.
echo  ERROR: no se encuentra PLANOS_MODELOS_3D.html junto a este archivo.
echo  Carpeta: "%HERE%"
echo.
pause
exit /b 1

:buscar
rem navegador con WebGL 2: Microsoft Edge (incluido en Windows 10/11) o Google Chrome
set "BROWSER="
rem opcional: PLANOS3D_BROWSER = ruta de otro navegador a usar
if defined PLANOS3D_BROWSER call :probar "%PLANOS3D_BROWSER%"
call :probar "%ProgramFiles(x86)%\Microsoft\Edge\Application\msedge.exe"
call :probar "%ProgramFiles%\Microsoft\Edge\Application\msedge.exe"
call :probar "%LocalAppData%\Microsoft\Edge\Application\msedge.exe"
call :probar "%ProgramFiles%\Google\Chrome\Application\chrome.exe"
call :probar "%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe"
call :probar "%LocalAppData%\Google\Chrome\Application\chrome.exe"

echo.
echo  Planos y modelos 3D - Esclusas (uso interno ACP)
echo  -------------------------------------------------
if not defined BROWSER goto predeterminado
echo  Abriendo con: "%BROWSER%"
start "" "%BROWSER%" --new-window "%HTML%"
goto fin

:predeterminado
echo  AVISO: no se encontro Microsoft Edge ni Google Chrome.
echo  Se abrira con el navegador predeterminado. Si la vista 3D no aparece, usa Edge o Chrome actualizado (WebGL 2).
start "" "%HTML%"

:fin
echo.
echo  Para empezar: anade un plano (PDF o imagen) o abre uno de los ejemplos de la pantalla de inicio.
echo  Haz clic en una pieza del modelo 3D: el plano de la derecha se centra en su ubicacion.
echo.
timeout /t 6 >nul
endlocal
exit /b 0

:probar
if defined BROWSER exit /b 0
if exist "%~1" set "BROWSER=%~1"
exit /b 0
