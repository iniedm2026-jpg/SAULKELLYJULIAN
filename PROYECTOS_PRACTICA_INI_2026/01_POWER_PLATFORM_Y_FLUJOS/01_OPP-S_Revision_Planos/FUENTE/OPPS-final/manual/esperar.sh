#!/bin/bash
# Avisa una vez cuando Edge muestra la app (fuera del login) y otra cuando Firefox está cerrado.
edge=0; ff=0
for i in $(seq 1 900); do
  if [ $edge = 0 ]; then
    u=$(curl -s -m 3 http://127.0.0.1:9222/json/list | grep -o '"url": "[^"]*"' | grep -m1 -E 'apps.powerapps.com/play' || true)
    if [ -n "$u" ]; then echo "EDGE listo: app cargada"; edge=1; fi
    curl -s -m 3 http://127.0.0.1:9222/json/version >/dev/null || { echo "EDGE cerrado"; edge=2; }
  fi
  if [ $ff = 0 ]; then
    tasklist //FI "IMAGENAME eq firefox.exe" 2>/dev/null | grep -qi firefox.exe || { echo "FIREFOX cerrado"; ff=1; }
  fi
  [ $edge != 0 ] && [ $ff != 0 ] && exit 0
  sleep 2
done
echo "tiempo agotado edge=$edge ff=$ff"
