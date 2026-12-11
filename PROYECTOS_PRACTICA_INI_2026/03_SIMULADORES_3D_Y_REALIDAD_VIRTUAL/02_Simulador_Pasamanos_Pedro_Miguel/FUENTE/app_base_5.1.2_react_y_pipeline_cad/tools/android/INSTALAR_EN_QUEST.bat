@echo off
rem INSTALAR_EN_QUEST.bat - instala (o actualiza) el Simulador del pasamanos en un visor Meta Quest por USB.
rem Requisitos: modo desarrollador activado en el visor (autorizado por TI) y cable USB-C de datos.
chcp 65001 >nul
setlocal
set "ADB=%~dp0platform-tools\adb.exe"
set "APK="
for %%f in ("%~dp0*.apk") do set "APK=%%~ff"
title Instalar Simulador Pasamanos en Meta Quest
echo.
echo  ==========================================================
echo   Simulador del pasamanos - instalacion en Meta Quest
echo  ==========================================================
echo.
echo  1. Enciende el Quest y conectalo a este PC con el cable USB-C.
echo  2. Ponte el visor: si aparece "Permitir depuracion USB", marca
echo     "Permitir siempre desde este equipo" y pulsa PERMITIR.
echo.
if not exist "%ADB%" ( echo  ERROR: falta platform-tools\adb.exe junto a este archivo. & goto fin )
if not defined APK ( echo  ERROR: falta el archivo .apk junto a este instalador. & goto fin )
"%ADB%" start-server >nul 2>&1
echo  Esperando al visor (acepta el aviso dentro del Quest si aparece)...
"%ADB%" wait-for-device
"%ADB%" devices -l | findstr /I "device product"
echo.
echo  Instalando la app (18 MB, unos segundos)...
"%ADB%" install -r "%APK%"
if errorlevel 1 (
  echo.
  echo  La instalacion fallo. Revisa: modo desarrollador activo, aviso de depuracion USB aceptado
  echo  y cable de datos. Si el visor esta gestionado por TI, la instalacion la hace TI.
  goto fin
)
echo.
echo  LISTO. En el visor: Biblioteca ^> filtro "Fuentes desconocidas" ^> "Simulador Pasamanos".
echo  Se abre el simulador en el Navegador; pulsa el boton VR cuando cargue la maquina.
echo  Ya puedes desconectar el cable: la app queda guardada y funciona sin PC ni Internet.
:fin
echo.
"%ADB%" kill-server >nul 2>&1
pause
