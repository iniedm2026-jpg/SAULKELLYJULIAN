@echo off
REM ==========================================================================================
REM  CERRO PANDO - STL para impresion 3D en resina (version simplificada, escala 1:200)
REM
REM  Uso:  GENERAR_STL_IMPRESION.bat [escala] [/detallado] ["ruta\a\blender.exe"]
REM        escala: denominador, 200 por defecto (fija los espesores minimos imprimibles)
REM        /detallado: incluye barandillas, escaleras, antenas y tuberias finas
REM  Requisitos: Blender 4.2 o posterior y Python 3 con numpy y manifold3d
REM              (py -3 -m pip install numpy manifold3d)
REM  Pasos: 1) piezas cerradas (Blender)  2) union booleana y STL verificados (Python)
REM         3) vistas previas (Blender)
REM  Salida: Export\Impresion_3D\  y  Renders\Impresion_3D\
REM  Codigo de salida: 0 = correcto; 1 = falta Blender o Python; 2 = fallo en un paso
REM ==========================================================================================
setlocal EnableExtensions
set "BASE=%~dp0"
if "%BASE:~-1%"=="\" set "BASE=%BASE:~0,-1%"
set "BL="
set "ESC=200"
set "MODO=simplificado"
set "SUF=_simplificado"

:args
if "%~1"=="" goto :findblender
if /I "%~1"=="/detallado" (set "MODO=detallado" & set "SUF=" & shift & goto :args)
echo %~1| findstr /R "^[0-9][0-9]*$" >nul && (set "ESC=%~1" & shift & goto :args)
set "BL=%~1"
shift
goto :args

:findblender
if not defined BL if defined BLENDER_EXE set "BL=%BLENDER_EXE%"
if not defined BL for %%V in (5.1 5.0 4.5 4.4 4.3 4.2) do (
    if not defined BL if exist "%ProgramFiles%\Blender Foundation\Blender %%V\blender.exe" set "BL=%ProgramFiles%\Blender Foundation\Blender %%V\blender.exe"
)
if not defined BL for /f "delims=" %%P in ('where blender 2^>nul') do if not defined BL set "BL=%%P"
if not defined BL (
    echo [ERROR] No se encontro Blender. Indique la ruta:  GENERAR_STL_IMPRESION.bat "C:\ruta\a\blender.exe"
    exit /b 1
)
set "PY="
where py >nul 2>nul && set "PY=py -3"
if not defined PY where python >nul 2>nul && set "PY=python"
if not defined PY (
    echo [ERROR] Python 3 no encontrado. Instale Python 3 y ejecute:  py -3 -m pip install numpy manifold3d
    exit /b 1
)
%PY% -c "import numpy, manifold3d" 2>nul || (
    echo [ERROR] Faltan modulos de Python. Ejecute:  %PY% -m pip install numpy manifold3d
    exit /b 1
)
set "OUT=%BASE%\Export\Impresion_3D"
set "NPZ=%OUT%\_piezas%SUF%.npz"
if not exist "%OUT%" mkdir "%OUT%"
echo Blender: %BL%   ^|  escala 1:%ESC%  ^|  version %MODO%

echo [1/3] Piezas cerradas e imprimibles...
"%BL%" -b "%BASE%\Blender\Cerro_Pando_Master.blend" --python "%BASE%\Scripts\stl_1_preparar_piezas.py" -- "%NPZ%" %ESC% %MODO% > "%OUT%\log_stl%SUF%.txt" 2>&1
if errorlevel 1 (echo [ERROR] Fallo el paso 1. Revise %OUT%\log_stl%SUF%.txt & exit /b 2)
if not exist "%NPZ%" (echo [ERROR] El paso 1 no produjo piezas. Revise %OUT%\log_stl%SUF%.txt & exit /b 2)

echo [2/3] Union booleana, STL y verificacion...
%PY% "%BASE%\Scripts\stl_2_unir_y_exportar.py" "%NPZ%" "%OUT%" >> "%OUT%\log_stl%SUF%.txt" 2>&1
if errorlevel 1 (echo [ERROR] Fallo el paso 2. Revise %OUT%\log_stl%SUF%.txt & exit /b 2)
del "%NPZ%" 2>nul

echo [3/3] Vistas previas...
"%BL%" -b --factory-startup --python "%BASE%\Scripts\stl_3_vistas_previas.py" -- "%OUT%\Cerro_Pando_1-%ESC%%SUF%_casco_completo.stl" "%BASE%\Renders\Impresion_3D" stl%SUF% >> "%OUT%\log_stl%SUF%.txt" 2>&1

echo.
echo Listo:
echo   %OUT%\Cerro_Pando_1-%ESC%%SUF%_casco_completo.stl
echo   %OUT%\Cerro_Pando_1-%ESC%%SUF%_linea_flotacion.stl
echo   %OUT%\Cerro_Pando_1-%ESC%%SUF%_verificacion.json
exit /b 0
