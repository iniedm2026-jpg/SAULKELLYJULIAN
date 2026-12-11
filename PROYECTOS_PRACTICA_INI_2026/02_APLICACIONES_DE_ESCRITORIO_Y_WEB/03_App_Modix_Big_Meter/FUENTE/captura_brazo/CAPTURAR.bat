@echo off
cd /d "%~dp0"
set "PY8=%LOCALAPPDATA%\Programs\MODIX_8_Principal\_runtime\python.exe"
set "PY7=%~dp0..\MODIX_7_COMPLETO_WINDOWS\01_PRINCIPAL\_runtime\python.exe"
if exist "%PY8%" ( "%PY8%" "%~dp0capturar_camaras.py" & goto :eof )
if exist "%PY7%" ( "%PY7%" "%~dp0capturar_camaras.py" & goto :eof )
where py >nul 2>nul && ( py "%~dp0capturar_camaras.py" & goto :eof )
python "%~dp0capturar_camaras.py"
if errorlevel 1 pause
