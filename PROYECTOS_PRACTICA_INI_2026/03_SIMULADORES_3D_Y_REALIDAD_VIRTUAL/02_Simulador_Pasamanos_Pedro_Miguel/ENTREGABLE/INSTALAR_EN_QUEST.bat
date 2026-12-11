@echo off
rem INSTALAR_EN_QUEST.bat - instala (o actualiza) el Simulador del pasamanos 5.5.0 en un visor Meta Quest por cable USB.
rem Requisitos: modo desarrollador activado en el visor (autorizado por TI) y cable USB-C de datos.
chcp 65001 >nul
setlocal
set "ADB=%~dp0platform-tools\adb.exe"
set "APK=%~dp0PASAMANOS_PEDRO_MIGUEL.apk"
set "PKG=local.pasamanos.simulador"
set "LOG=%TEMP%\pasamanos_instalar.log"
set "INFO=%TEMP%\pasamanos_paquete.txt"
title Instalar Simulador Pasamanos 5.5.0 en Meta Quest
echo.
echo  ==========================================================
echo   Simulador del pasamanos 5.5.0 - instalacion en Meta Quest
echo  ==========================================================
echo.
echo  1. Enciende el Quest y conectalo a este PC con el cable USB-C.
echo  2. Ponte el visor: si aparece "Permitir depuracion USB", marca
echo     "Permitir siempre desde este equipo" y pulsa PERMITIR.
echo.
if not exist "%ADB%" ( echo  ERROR: falta platform-tools\adb.exe junto a este archivo. & goto fin )
if not exist "%APK%" ( echo  ERROR: falta PASAMANOS_PEDRO_MIGUEL.apk junto a este instalador. & goto fin )
"%ADB%" start-server >nul 2>&1
echo  Esperando al visor (acepta el aviso dentro del Quest si aparece)...
"%ADB%" wait-for-device
"%ADB%" devices -l | findstr /I "device product"
echo.
set "ANTES="
"%ADB%" shell dumpsys package %PKG% > "%INFO%" 2>nul
for /f "tokens=2 delims==" %%v in ('findstr /C:"versionName=" "%INFO%"') do if not defined ANTES set "ANTES=%%v"
if defined ANTES ( echo  Version instalada: %ANTES% - se actualizara a 5.5.0. ) else ( echo  La app no esta instalada: se instalara la version 5.5.0. )
echo.
echo  Instalando la app (unos 140 MB; puede tardar unos minutos)...
"%ADB%" install -r "%APK%" > "%LOG%" 2>&1
set "RC=%errorlevel%"
type "%LOG%"
if not "%RC%"=="0" goto fallo
findstr /C:"Success" "%LOG%" >nul || goto fallo
set "AHORA="
"%ADB%" shell dumpsys package %PKG% > "%INFO%" 2>nul
for /f "tokens=2 delims==" %%v in ('findstr /C:"versionName=" "%INFO%"') do if not defined AHORA set "AHORA=%%v"
echo.
echo  LISTO. Version instalada en el visor: %AHORA%
echo.
echo  En el visor: Biblioteca ^> filtro "Fuentes desconocidas" ^> "Simulador Pasamanos".
echo  La app abre el simulador en el Navegador: empieza en el pasamanos; para la realidad virtual pulsa "VR"
echo  en la barra superior. Ya puedes desconectar el cable: funciona sin PC ni Internet.
echo  Si el Navegador muestra la version anterior, cierra la pestana del simulador y vuelve a abrir la app.
echo  Si tenias instalada la version 5.4 ("Simulador Pasamanos 5.4"), es otra app: puedes desinstalarla.
goto fin
:fallo
echo.
echo  La instalacion fallo. Revisa: modo desarrollador activo, aviso de depuracion USB aceptado
echo  y cable de datos. Si el visor esta gestionado por TI, la instalacion la hace TI.
findstr /C:"INSTALL_FAILED_UPDATE_INCOMPATIBLE" "%LOG%" >nul && echo  La app instalada esta firmada con otra clave: desinstalala en el visor y vuelve a ejecutar este instalador.
findstr /C:"INSTALL_FAILED_INSUFFICIENT_STORAGE" "%LOG%" >nul && echo  El visor no tiene espacio libre suficiente: libera al menos 400 MB.
:fin
del "%LOG%" "%INFO%" >nul 2>&1
echo.
pause
