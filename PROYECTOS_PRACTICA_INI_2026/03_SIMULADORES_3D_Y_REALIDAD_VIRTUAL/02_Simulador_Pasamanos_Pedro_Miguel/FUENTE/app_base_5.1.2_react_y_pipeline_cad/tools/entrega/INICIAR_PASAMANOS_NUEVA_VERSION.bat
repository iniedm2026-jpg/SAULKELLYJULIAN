@echo off
rem INICIAR_PASAMANOS_NUEVA_VERSION.bat - abre el simulador del pasamanos y el recorrido de las instalaciones (PC).
rem El simulador es un unico archivo HTML autocontenido: no necesita servidor, instalacion ni Internet.
rem Los videos de referencia estan en la carpeta "referencias", junto al HTML.
rem Se abre directamente como archivo local (file://), que Edge y Chrome tratan como contexto seguro:
rem asi tambien funciona la realidad virtual por Quest Link / Air Link desde este PC.
setlocal EnableExtensions
title Simulador del pasamanos - Nueva version
set "HERE=%~dp0"
set "HTML=%~dp0PASAMANOS_NUEVA_VERSION.html"

if exist "%HTML%" goto buscar
echo.
echo  ERROR: no se encuentra PASAMANOS_NUEVA_VERSION.html junto a este archivo.
echo  Carpeta: "%HERE%"
echo  Copia la carpeta completa, sin separar sus archivos ni la carpeta referencias.
echo.
pause
exit /b 1

:buscar
rem navegador con WebGL 2 y WebXR: Microsoft Edge (incluido en Windows 10/11) o Google Chrome
set "BROWSER="
rem opcional: PASAMANOS_BROWSER = ruta de otro navegador a usar
if defined PASAMANOS_BROWSER call :probar "%PASAMANOS_BROWSER%"
call :probar "%ProgramFiles(x86)%\Microsoft\Edge\Application\msedge.exe"
call :probar "%ProgramFiles%\Microsoft\Edge\Application\msedge.exe"
call :probar "%LocalAppData%\Microsoft\Edge\Application\msedge.exe"
call :probar "%ProgramFiles%\Google\Chrome\Application\chrome.exe"
call :probar "%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe"
call :probar "%LocalAppData%\Google\Chrome\Application\chrome.exe"

echo.
echo  Simulador del pasamanos - Recorrido de las instalaciones
echo  --------------------------------------------------------
if not defined BROWSER goto predeterminado
echo  Abriendo con: "%BROWSER%"
start "" "%BROWSER%" --new-window "%HTML%"
goto fin

:predeterminado
echo  AVISO: no se encontro Microsoft Edge ni Google Chrome.
echo  Se abrira con el navegador predeterminado. Si la escena no carga o no aparece el boton VR,
echo  instala Microsoft Edge o Google Chrome actualizado: el simulador necesita WebGL 2 y, para VR, WebXR.
start "" "%HTML%"

:fin
echo.
echo  La carga inicial tarda unos segundos (el modelo y las instalaciones van dentro del archivo).
echo  Realidad virtual desde este PC: conecta el Meta Quest por Quest Link o Air Link y pulsa "Entrar en VR".
echo  Meta Quest sin PC: instala PASAMANOS_NUEVA_VERSION.apk con INSTALAR_EN_QUEST.bat (ver LEEME.txt).
echo.
timeout /t 8 >nul
endlocal
exit /b 0

:probar
if defined BROWSER exit /b 0
if exist "%~1" set "BROWSER=%~1"
exit /b 0
