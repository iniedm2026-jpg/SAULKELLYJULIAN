@echo off
chcp 65001 >nul
rem Actualiza la copia PÚBLICA (sin datos internos de la ACP) en github.com/iniedm2026-jpg/SAULKELLYJULIAN.
rem Ejecútelo después de SUBIR_A_GITHUB.bat, que actualiza la copia interna privada (SAULKELLYJULIAN_INTERNO).
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0_HERRAMIENTAS_REPO\publicar_copia_publica.ps1" %*
pause
