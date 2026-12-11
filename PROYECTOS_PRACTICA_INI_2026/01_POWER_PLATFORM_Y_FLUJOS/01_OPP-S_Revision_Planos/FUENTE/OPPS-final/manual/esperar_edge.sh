#!/bin/bash
for i in $(seq 1 600); do
  j=$(curl -s -m 3 http://127.0.0.1:9222/json/list) || { echo "EDGE cerrado"; exit 1; }
  [ -z "$j" ] && { echo "EDGE cerrado"; exit 1; }
  echo "$j" | grep -q '"url": "https://apps.powerapps.com/play' && { echo "EDGE listo: app cargada"; exit 0; }
  sleep 2
done
echo "tiempo agotado"
