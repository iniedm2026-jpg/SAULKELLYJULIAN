---
name: opps-pp14-otros-simbolos
description: "PP-14 OPP-S (26/11/2026): «Otros símbolos» muestra siempre los 8 de siempre aunque la lista OPPSsimbolos no los tenga (colSimOtros); solo OnVisible del editor"
metadata:
  node_type: memory
  type: project
  originSessionId: d737e975-ab2e-4ace-bc7a-4e12c43083d6
  modified: 2026-11-26T20:09:54.771Z
---

Pedido 2026-11-26 (tarde): «dame en el apartado de Otros símbolos todos los símbolos anteriores también». Llegó después de que el usuario publicara la PP-13 ([[opps-pp13-ajustes-simbolos]]) como 20261126T194400Z.
- En la publicada 194400Z, Studio quitó `X: =4` de imgSimIcono_3 y de icoQuitarEditada_3. Se dejó así.
- Causa: en la PP-13, «Otros símbolos» salía solo de las filas activas de OPPSsimbolos. Si la lista no tiene los 8 (vacía, filas inactivas o editadas con código s|…), no aparecen. La lista real no se pudo ver.

**Cambio** (generador D:\ClaudeTemp\OPPS-final\pp14\generar.py): solo en OnVisible.
- `ClearCollect(colSimOtros, filas activas)`, seguido de `Collect` con los 8 de siempre que no estén activos en la lista. Llevan Orden -8…-1, así que van primero, con su nombre de la PP-11.
- `lst` usa colSimOtros. La miniatura y el color salen del Switch de la PP-13.
- Se escribió con `IsEmpty(Filter(colSimLista, … && Codigo = c))`, el patrón que ya usa la app. `Filter(...).Codigo` no se puede probar con el intérprete.

**Entrega:** D:\FLUJOS OPPS\OPP-S entrega final\01_App_pantallas\PP-14_26-11\scrEditorImagenFinal_2.pa.yaml (735.373 bytes). La publicada 194400Z quedó respaldada en las dos carpetas de respaldo del 26/11, en app\OPP-S.

**Pruebas** (pp14/prueba)
- eval/catalogo.py usa pfx_mut, una copia de PfxEval con Collect. Una línea `@var=expr` declara la variable.
- Con la lista vacía, el resultado es igual a colSimBase de la PP-11. Con la lista que ya tiene los 8, es igual a la PP-13. En los 6 casos aparecen los 8.
- PfxBind (Program.cs.antes_pp14, modela colSimOtros): sin errores nuevos. verificar_pfx: 0 errores. PaYaml: OK.

**How to apply:** si se vuelve a tocar el editor, partir de la publicada más reciente y conservar colSimOtros.
