@echo off
chcp 65001 >nul
rem Sube o actualiza esta carpeta en GitHub (privado). Lo de mas de 100 MB queda solo en la copia local.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0_HERRAMIENTAS_REPO\subir_a_github.ps1" %*
pause
