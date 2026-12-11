---
name: no-puede-importar-pcf
description: El entorno de Power Apps del usuario no admite importar componentes de código (PCF); las soluciones deben ser 100% con controles nativos
metadata: 
  node_type: memory
  type: project
  originSessionId: a803658b-ecc8-4628-bbd2-e54b75bc1a96
  modified: 2026-08-05T20:28:24.819Z
---

El usuario no puede importar el componente de código `OPPS.ImageEditor` (ni ningún PCF) en su entorno de Power Apps, aunque el `.zip` compilado exista en `dist\`. La carpeta del PCF queda solo como referencia de la lógica deseada.

**Why:** cualquier propuesta que dependa de insertar un componente de código no es aplicable; hay que resolverlo con controles nativos (SVG compuesto por fórmulas, Entrada de lápiz, rejilla de botones para colocar formas) y aceptar sus límites — sobre todo que Power Apps no puede aplanar imagen + anotaciones en un PNG dentro del dispositivo.

**How to apply:** al proponer soluciones de imagen/edición en esta app, partir de controles nativos + flujos de Power Automate con conectores estándar. Tampoco existen flujos creados todavía: hay que dar la receta del flujo, no asumir que está. Ver [[pantalla-editor-nativa-opps]].
