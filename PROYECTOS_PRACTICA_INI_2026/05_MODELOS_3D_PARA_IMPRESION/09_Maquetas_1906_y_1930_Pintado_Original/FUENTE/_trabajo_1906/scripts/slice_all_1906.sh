#!/bin/bash
# Corta cada 3MF individual con la CLI de Bambu Studio (3 en paralelo) y conserva sólo result.json.
W="/d/Maqueta/_trabajo_1906"
export TEMP='D:\Maqueta\_trabajo_1906\cli_test\tmp' TMP='D:\Maqueta\_trabajo_1906\cli_test\tmp'
one() {
  n="$1"
  d="$W/cli_test/ind_$n"
  [ -f "$d/result.json" ] && return
  mkdir -p "$d"
  timeout 1800 "/c/Program Files/Bambu Studio/bambu-studio.exe" --slice 1 --outputdir "D:\\Maqueta\\_trabajo_1906\\cli_test\\ind_$n" \
    "D:\\Maqueta\\_trabajo_1906\\out\\MAQUETA_1906_PIEZAS_PINTADAS\\$n.3mf"
  echo "$n exit=$?"
  rm -f "$d"/*.gcode
}
export -f one
export W
ls "$W/out/MAQUETA_1906_PIEZAS_PINTADAS" | sed 's/\.3mf$//' | xargs -P 3 -I{} bash -c 'one {}'
