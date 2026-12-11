#!/bin/bash
# Convierte todos los .idw de una carpeta a PDF sin Inventor.
# Uso: bash convertir.sh <carpeta_con_idw> <carpeta_salida_pdf>
# Requiere FreeCAD portable + InventorLoader en D:\project_pasamanos\tools y Python 3.12 con PyMuPDF.
set -e
AQUI="$(cd "$(dirname "$0")" && pwd)"
SRC="$1"; OUT="$2"
FC="D:/project_pasamanos/tools/FreeCAD_1.1.3-Windows-x86_64-py311/bin/freecadcmd.exe"
# FreeCAD no se lleva bien con rutas con tildes: se trabaja en una carpeta temporal ASCII
TMP="$(mktemp -d)"
W() { cygpath -m "$1"; }
mkdir -p "$TMP/idw" "$TMP/json"
cp "$AQUI/fc_idw_dump.py" "$TMP/"
: > "$TMP/mapa.tsv"
i=0
for f in "$SRC"/*.idw; do
  i=$((i+1)); id=$(printf "%03d" $i)
  cp "$f" "$TMP/idw/$id.idw"
  printf "%s\t%s\n" "$id" "$(basename "$f")" >> "$TMP/mapa.tsv"
  (cd "$TMP/idw" && INV_FILE="$(W "$TMP/idw/$id.idw")" OUT_JSON="$(W "$TMP/json/$id.json")" "$FC" "$(W "$TMP/fc_idw_dump.py")" > "$TMP/json/$id.log" 2>&1)
  if grep -q '^OK' "$TMP/json/$id.log"; then echo "leido $(basename "$f")"; else echo "FALLO $(basename "$f") (ver $TMP/json/$id.log)"; fi
done
mkdir -p "$OUT"
py -3.12 -I "$(W "$AQUI/exportar.py")" "$(W "$TMP/json")" "$(W "$TMP/mapa.tsv")" "$(W "$OUT")"
rm -rf "$TMP"
