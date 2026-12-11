@echo off
chcp 65001 >nul
rem Instala o actualiza Miraflores Locks VR en el Quest conectado por USB y lo abre.
rem Para recompilar el juego y el APK antes de instalar:  INSTALAR_EN_QUEST.bat -Reconstruir
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0instalar_quest.ps1" %*
pause
