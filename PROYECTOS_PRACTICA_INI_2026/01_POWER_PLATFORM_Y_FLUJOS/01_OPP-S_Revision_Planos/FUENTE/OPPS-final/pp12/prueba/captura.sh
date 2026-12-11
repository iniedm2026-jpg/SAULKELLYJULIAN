#!/bin/bash
# captura.sh <nombre.html> <ancho,alto>  -> <nombre>.png en la misma carpeta (Edge sin ventana, perfil aparte)
EDGE="/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"
n="${1%.html}"
"$EDGE" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=1 \
  --user-data-dir="D:/ClaudeTemp/OPPS-final/pp12/edgeprof" --window-size="$2" \
  --screenshot="D:/ClaudeTemp/OPPS-final/pp12/prueba/$n.png" "file:///D:/ClaudeTemp/OPPS-final/pp12/prueba/$n.html" 2>&1 | grep -c written
