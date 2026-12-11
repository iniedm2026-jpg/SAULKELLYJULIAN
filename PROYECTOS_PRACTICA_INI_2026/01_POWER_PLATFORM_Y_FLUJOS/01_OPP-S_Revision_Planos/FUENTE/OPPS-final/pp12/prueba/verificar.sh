#!/bin/bash
# Todas las pruebas de PP-12 sobre pp12/borradores/scrEditorImagenFinal_2.pa.yaml
B=/d/ClaudeTemp/OPPS-final/pp12; R=/d/ClaudeTemp/OPPS-final/pfx_run/bin/Release/net8.0/PfxRun.dll
cd $B/prueba
echo "== 1. Dibujo Power Fx = Python (176 casos)"; (cd eval && py -I probar.py | grep casos)
echo "== 2. Tipos (PfxBind)"; py -I ../../pfx_bind/extraer.py $B/borradores/scrEditorImagenFinal_2.pa.yaml bind/nuevo.json >/dev/null
dotnet ../../pfx_bind/bin/Release/net8.0/PfxBind.dll bind/nuevo.json > bind/nuevo.txt 2>&1; grep "^ERR" bind/nuevo.txt | cut -c1-120; tail -1 bind/nuevo.txt
echo "== 3. Corpus de 67 archivos: igual que la publicada y ida y vuelta"
py -I corpus/preparar.py >/dev/null
(cd corpus && rm -f nuevo/*.svg nuevo/*.json rt/*.svg rt/*.json && dotnet $R f_nuevo.json pares_nuevo.txt > nuevo.log 2>&1 && dotnet $R f_nuevo.json pares_rt.txt > rt.log 2>&1)
i=0; d=0; for f in corpus/pub/*.svg; do n=$(basename $f); cmp -s $f corpus/nuevo/$n && i=$((i+1)) || d=$((d+1)); done; echo "   publicada vs nueva: $i iguales, $d distintos ($(grep -c ': ok' corpus/nuevo.log) ok)"
i=0; d=0; for f in corpus/nuevo/*.svg; do n=$(basename $f); cmp -s $f corpus/rt/$n && i=$((i+1)) || d=$((d+1)); done; echo "   ida y vuelta: $i iguales, $d distintos ($(grep -c ': ok' corpus/rt.log) ok)"
echo "== 4. Archivo de prueba con los 22 símbolos"
(cd sint && py -I preparar.py >/dev/null && dotnet $R f_sint.json pares.txt >/dev/null && dotnet $R f_rt.json pares_rt.txt >/dev/null && py -I -c "
import json
a = json.load(open('s1.json', encoding='utf-8')); b = json.load(open('s1_rt.json', encoding='utf-8'))
err = [k for k in list(a) + list(b) if 'error' in k or 'excep' in k]
print('   errores:', err or 'ninguno', '| formas', len(a['formas']), '| objetos iguales al reabrir:', a['formas'] == b['formas'])" && (cmp -s s1.svg s1_rt.svg && echo "   ida y vuelta: idéntico" || echo "   ida y vuelta: DISTINTO"))
