@echo off
REM ==========================================================================================
REM  CERRO PANDO - generador reproducible del modelo 3D (Blender 4.2 LTS o posterior)
REM
REM  Uso:  GENERAR_MODELO_WINDOWS.bat ["ruta\a\blender.exe"] [/sinrender]
REM        o defina la variable de entorno BLENDER_EXE con la ruta de blender.exe
REM
REM  Pasos: 1) modelo + .blend + GLB/FBX + LODs + colision + validacion   (obligatorio)
REM         2) renders EEVEE de comprobacion                              (se omite con /sinrender)
REM         3) laminas comparativas (requiere Python 3 con numpy y Pillow; opcional)
REM  Registro: Documentacion\log_blender.txt, Documentacion\log_generacion.txt
REM  Codigo de salida: 0 = correcto; 1 = Blender no encontrado; 2 = fallo en la generacion; 3 = fallo en renders
REM ==========================================================================================
setlocal EnableExtensions
set "BASE=%~dp0"
if "%BASE:~-1%"=="\" set "BASE=%BASE:~0,-1%"
set "BL="
set "SINRENDER="

:args
if "%~1"=="" goto :findblender
if /I "%~1"=="/sinrender" (set "SINRENDER=1") else (set "BL=%~1")
shift
goto :args

:findblender
if not defined BL if defined BLENDER_EXE set "BL=%BLENDER_EXE%"
if not defined BL for %%V in (5.1 5.0 4.5 4.4 4.3 4.2) do (
    if not defined BL if exist "%ProgramFiles%\Blender Foundation\Blender %%V\blender.exe" set "BL=%ProgramFiles%\Blender Foundation\Blender %%V\blender.exe"
)
if not defined BL for /f "delims=" %%P in ('where blender 2^>nul') do if not defined BL set "BL=%%P"
if not defined BL (
    echo [ERROR] No se encontro Blender. Instale Blender 4.2 LTS o posterior ^(https://www.blender.org/download/^)
    echo         y ejecute:  GENERAR_MODELO_WINDOWS.bat "C:\ruta\a\blender.exe"
    exit /b 1
)
if not exist "%BL%" (
    echo [ERROR] No existe: %BL%
    exit /b 1
)
echo Blender: %BL%
if not exist "%BASE%\Documentacion" mkdir "%BASE%\Documentacion"

echo [1/3] Generando modelo, exportaciones, LODs y validacion...
"%BL%" -b --factory-startup --python "%BASE%\Scripts\generar_cerro_pando.py" -- --salida "%BASE%" > "%BASE%\Documentacion\log_blender.txt" 2>&1
if errorlevel 1 (
    echo [ERROR] Fallo la generacion. Revise Documentacion\log_generacion.txt y log_blender.txt
    exit /b 2
)
findstr /C:"FIN OK" "%BASE%\Documentacion\log_generacion.txt" >nul || (
    echo [ERROR] La generacion no termino correctamente. Revise Documentacion\log_generacion.txt
    exit /b 2
)

if defined SINRENDER goto :fin
echo [2/3] Renders de comprobacion ^(EEVEE^)...
"%BL%" -b "%BASE%\Blender\Cerro_Pando_Master.blend" --python "%BASE%\Scripts\renders_cerro_pando.py" -- --salida "%BASE%" >> "%BASE%\Documentacion\log_blender.txt" 2>&1
if errorlevel 1 (
    echo [ERROR] Fallo en los renders. Revise Documentacion\log_blender.txt
    exit /b 3
)

echo [3/3] Laminas comparativas...
set "PY="
where py >nul 2>nul && set "PY=py -3"
if not defined PY where python >nul 2>nul && set "PY=python"
if defined PY (
    %PY% "%BASE%\Scripts\comparativas.py" "%BASE%" || echo [AVISO] No se pudieron componer las laminas ^(requiere numpy y Pillow^).
) else (
    echo [AVISO] Python 3 no encontrado: se omiten las laminas comparativas.
)

:fin
echo.
echo Listo. Resultado en %BASE%
echo   Blender\Cerro_Pando_Master.blend  ^|  Export\Cerro_Pando.glb / .fbx  ^|  Renders\  ^|  Documentacion\
exit /b 0
