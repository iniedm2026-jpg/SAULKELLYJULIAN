---
name: opps-pp13-ajustes-simbolos
description: "PP-13 OPP-S (26/11/2026): los 8 de siempre en «Otros símbolos», nombre sin encimarse en galSimbolos_3, zoom 1200 %, papelera en «Editadas»; Studio suele mover X/Width de las plantillas de galería"
metadata:
  node_type: memory
  type: project
  originSessionId: d737e975-ab2e-4ace-bc7a-4e12c43083d6
  modified: 2026-11-26T20:10:00.619Z
---

Pedido 2026-11-26 (tarde), después de publicar la PP-12 ([[opps-pp12-simbolos-estandar]]) como 20261126T171441Z. El usuario la publicó como 20261126T194400Z. Siguiente: [[opps-pp14-otros-simbolos]].
- La publicada difería de la entrega PP-12 solo en imgSimIcono_3.X (sin X) y lblSimNom_3.X=1, por eso el nombre quedaba encima del ícono.
- En galEditadas_3, desde antes de la PP-11, imgEditada_3 e icoQuitarEditada_3 tenían Width=1 y estaban sin X. La papelera (Remove de colEditadas) existía, pero no se veía.

**Entrega:** D:\FLUJOS OPPS\OPP-S entrega final\01_App_pantallas\PP-13_26-11\scrEditorImagenFinal_2.pa.yaml. Es la única pantalla que cambia.
- 734.270 bytes, menos que la PP-11 y la PP-12, que se pegaron bien.
- Respaldo de la publicada 171441Z en las dos carpetas de respaldo del 26/11, en app\OPP-S.

**Cambios** (generador D:\ClaudeTemp\OPPS-final\pp13\generar.py)
- «Otros símbolos» toma toda la lista OPPSsimbolos salvo las filas Inactivo, así que incluye los 8 de siempre.
  - Los 8 de siempre llevan la miniatura y el color de la PP-11 (zc, con un Switch por código). Probado igual que la PP-11 con pfx_eval (pp13/prueba/eval/comparar_pp11.py).
- galSimbolos_3: imgSimIcono_3 tiene Width=Parent.TemplateHeight y X=4. lblSimNom_3 tiene PaddingLeft=Parent.TemplateHeight+12 y Width=Parent.TemplateWidth-2, así que el nombre no se encima aunque Studio le cambie la X.
- Zoom: el máximo pasó de 8 a 12 en btnCelda_3 (herramienta Zoom) y en btnZoomMas_3 (DisplayMode y OnSelect).
- icoQuitarEditada_3: Icon.Trash a la izquierda (X=4, Width=Self.Height, 30 px). OnSelect hace Remove y pone un aviso en gblEstado. Borrar el registro vuelve a habilitar «Guardar edición». lblNombreEditada_3 tiene PaddingLeft=40.
- La sangría de btnCelda_3.OnSelect quedó a la mitad.

**Pruebas:** PfxBind sin errores nuevos, verificar_pfx sin errores y PaYaml OK. Corpus 67/67 igual a la publicada y en ida y vuelta. Sintético de 140 formas idéntico. Maqueta en pp13/prueba/panel.png.

**Why:** Studio (o el usuario) cambia X/Width de los controles de las plantillas de galería después de pegar.
**How to apply:** en las plantillas de galería, separar con PaddingLeft y anchos con fórmula; no depender de X. Para cambios siguientes, partir de la publicada más reciente (scripts/descargar_app_publicada.mjs).
