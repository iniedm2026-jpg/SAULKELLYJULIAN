---
name: opps-pp17-grupos-oficiales
description: "PP-17 OPP-S (30/11/2026): grupos y símbolos oficiales (SVG) desde la pantalla Símbolos; último pegado del editor; columnas nuevas Clase/Grupo/Dibujo/Gira en OPPSsimbolos"
metadata:
  node_type: memory
  type: project
  originSessionId: d737e975-ab2e-4ace-bc7a-4e12c43083d6
  modified: 2026-11-30T21:06:18.730Z
---

Pedido 2026-11-30. Se sigue de [[opps-pp16-adjuntos-opps]].
- Crear grupos y símbolos oficiales (SVG) desde scrSimbolos, sin volver a pegar el editor. El usuario aceptó pegar el editor «esta última vez».
- Pueden crearlos OPPS e INI; btnSimbolosInicio no tiene Visible.
- Los 3 grupos estándar solo reciben símbolos; no se renombran.
- No había SVG oficial de ejemplo, así que se hicieron 3 de prueba.

**Lista OPPSsimbolos: 4 columnas nuevas**, que crea el usuario y luego actualiza el origen de datos en Studio antes de pegar.
- Clase ("Grupo" u "Oficial"; vacío = genérico).
- Grupo: nombre estándar o "g<ID>".
- Dibujo: varias líneas, texto sin formato.
- Gira: "Sí" o "No".

**Editor** (pp17/generar_editor.py, sobre 20261130T191559Z; 737.227 bytes; solo OnVisible y sldRot_3)
- colSimGrupos tiene los 3 estándar, los de la lista (n = 3 + i, k = "g"&ID) y Otros (n = 9999, k = "-").
- Los oficiales de la lista se suman a colSimEst (CodE = Codigo "s|e:o<ID>||#000000|e", Dib, Gira, Ver). Entran todos para dibujar; en el panel solo salen los visibles.
- colSimOtros deja fuera Grupo y Oficial. Las carpetas salen de colSimGrupos. Gira la rotación si LookUp(colSimEst…).Gira.

**scrSimbolos** (pp17/generar_simbolos.py; 220.937 bytes; 69 controles nuevos)
- Pestañas. galSimArbol usa X = 1, anchos por fórmula y PaddingLeft.
- ctnFormGrupoSim y ctnFormOfiSim. El archivo se elige con frmOfiArchivo, un formulario de adjuntos sobre OPPSproyectos que no se envía.
- imgOfiArchivo, y tmrOfiLeer, que decodifica base64/UTF-8 (pfx/base64.pfx, con ParseJSON \u).
- btnOfiConvertir tiene el convertidor pfx/convertir.pfx, por pasos: colOfiTk/2/3 y gblOfiCaja.
- Cambiar el dibujo crea una fila nueva; la anterior queda "Reemplazado".

**Convertidor:** ajusta el viewBox a 100 × 100 y lleva las transformaciones (M T M⁻¹). Relleno oscuro → {k}, claro → blanco; las letras con {t}. Rechaza image/use/style/degradados/defs no vacíos/url(.

**Lecciones del intérprete y de Power Fx**
- Límite de anidamiento: se probó con MaxCallDepth = 50. Hay que hacer pasos con colecciones y usar Concatenate.
- En el intérprete 1.8.1, First(MatchAll(…)).FullMatch y Index(MatchAll(…), n) dan «Runtime type mismatch». Se usa Concat(FirstN(MatchAll, 1), FullMatch) o With.
- En el intérprete, Collect devuelve la tabla.

**Pruebas** (pp17/prueba)
- Conversión: igual al original (comparar.png).
- Base64: 4/4 idénticos.
- Catálogo del editor y giro, con catalogo.py.
- Corpus de 67 archivos: 67/67 iguales a la publicada y en ida y vuelta.
- Archivo sintético con los oficiales: idéntico al reabrir.
- recorrido.py hace el flujo completo de la pantalla y termina en el panel real del editor.
- Tipos: editor sin errores nuevos; scrSimbolos solo con huecos del modelo (tarjeta de formulario, TextMode).

**Entrega:** D:\FLUJOS OPPS\OPP-S entrega final\01_App_pantallas\PP-17_30-11, con las 2 pantallas, la carpeta «SVG de prueba» y vista_previa_panel_editor.png.
- Respaldo completo previo: 08_Respaldo_30-11-2026 y …\Respaldo OPP-S 30-11-2026.

**Primer pegado (30/11):** PA1011 «Variant is required» en ctnFormGrupoSim y ctnFormOfiSim. Faltaba Variant: AutoLayout y ya se agregó. Ahora generar_simbolos.py falla si un GroupContainer, Gallery, Form o TypedDataCard queda sin Variant.

**Prueba en la app real (30/11, al hacer el manual)**
- Con "0.##", Text de canvas escribe "25." y "1.". Edge lee mal esos números en el SVG: la «F» quedaba corrida. El interpretador no lo muestra. Corregido: el convertidor usa "0.00" y "0.0000". Regla: en SVG, nunca formatear con "0.##".
- frmOfiArchivo, sin DefaultMode, mostraba «No item to display» y el selector de archivos no se veía. Corregido con DefaultMode = FormMode.New.
- El convertidor sí funcionó en la app real, con el código pegado.

**How to apply:** el editor ya no se pega para símbolos. Si se toca, partir de la publicada y conservar colSimGrupos y el Collect de oficiales.

**Publicada 01/12: 20261201T122528Z**
- scrSimbolos difiere de la 221735Z solo en rctSimColor. Studio guardó Height 27, Width 31 e Y 12: convirtió la fórmula de Y en una constante. La paleta ya se ve en la app real (Firefox, Kelly).
- Las demás pantallas son idénticas a la 221735Z.
- La pestaña «Otros símbolos (genéricos)» muestra 7 filas porque la lista no tiene «Lector de acceso (Prox.)». El editor sigue mostrando los 8 (PP-14).
