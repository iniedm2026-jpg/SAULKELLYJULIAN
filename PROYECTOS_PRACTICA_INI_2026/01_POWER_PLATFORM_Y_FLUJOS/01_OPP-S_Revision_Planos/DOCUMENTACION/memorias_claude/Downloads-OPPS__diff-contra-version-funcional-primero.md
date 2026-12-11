---
name: diff-contra-version-funcional-primero
description: "Ante una regresión en las pantallas YAML de Power Apps de OPPS, diferenciar contra el archivo que funciona antes de teorizar sobre la causa."
metadata: 
  node_type: memory
  type: feedback
  originSessionId: fb6b6a85-7496-4d35-8008-ef0894c02632
  modified: 2026-09-10T15:31:21.017Z
---

En este proyecto conviven varias versiones de la misma pantalla (por ejemplo
`srcEditorImagenFinal_2.yaml` que funciona, `...Fallida.yaml` que no, y
`PANTALLA-EDITOR-IMAGENES-FUNCIONAL.yaml` como referencia antigua estable).
Cuando algo se rompe, hay que empezar por el diff normalizando los sufijos de
control (`_1`/`_2`/`_3`) y quedarse solo con las diferencias reales.

**Why:** en la sesión del 2026-09-10 propuse tres correcciones seguidas
(temporizador, redondeo de la rejilla, variables de carga) razonando sobre el
código en vez de comparar. Las tres eran erróneas: el bloque de lienzo, rejilla,
mapeo y SVG resultó ser byte a byte idéntico al de la versión funcional, así que
la causa nunca pudo estar ahí. Cada intento costó una ronda de pruebas al
usuario.

**How to apply:** antes de tocar nada, listar los hunks entre la versión buena y
la mala y tratar esa lista como el conjunto cerrado de sospechosos. Si una
hipótesis apunta a código que no aparece en el diff, descartarla. Cuando el diff
no baste, añadir una lectura de diagnóstico y pedir el dato en vez de encadenar
otra suposición.
