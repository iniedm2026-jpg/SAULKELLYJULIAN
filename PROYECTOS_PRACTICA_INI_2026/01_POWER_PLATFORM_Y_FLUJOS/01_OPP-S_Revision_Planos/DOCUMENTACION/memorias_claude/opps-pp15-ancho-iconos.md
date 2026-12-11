---
name: opps-pp15-ancho-iconos
description: "PP-15 OPP-S (26/11/2026): al pegar, Studio dejó Width=1 en imgSimIcono_3 e icoQuitarEditada_3 (no se veían las miniaturas); se devolvió ancho y X; patrón de Studio al pegar"
metadata:
  node_type: memory
  type: project
  originSessionId: d737e975-ab2e-4ace-bc7a-4e12c43083d6
  modified: 2026-11-26T21:31:03.104Z
---

El usuario publicó la PP-14 ([[opps-pp14-otros-simbolos]]) como 20261126T201812Z y avisó: «las imágenes de los símbolos no se ven».
- Causa: en la publicada, imgSimIcono_3 y icoQuitarEditada_3 tenían `Width: =1`. Lo demás era igual a la entrega.

**Patrón de Studio al pegar** (controles de plantilla de galería; visto en las PP-12 a PP-14)
- Si el control trae X > 1, Studio quita la X o la pone en 1, y deja el ancho.
- Si no trae X, Studio pone `Width: =1`. Esto pasó con `=Parent.TemplateHeight` y con `=Self.Height`.
- Los anchos `=Parent.TemplateWidth - N` nunca cambiaron.

**Cambio PP-15** (pp15/generar.py, sobre 201812Z)
- imgSimIcono_3: `Width: =Min(Parent.TemplateHeight, Parent.TemplateWidth - 4)` y `X: =4`.
- icoQuitarEditada_3: `Width: =Min(Self.Height, Parent.TemplateWidth - 4)` y `X: =4`.
- Es la configuración de la PP-13, que se vio bien, más un Min que limita el ancho al de la fila.
- Entrega: D:\FLUJOS OPPS\OPP-S entrega final\01_App_pantallas\PP-15_26-11\scrEditorImagenFinal_2.pa.yaml (735.531 bytes).
- Respaldo de 201812Z en las dos carpetas de respaldo del 26/11, en app\OPP-S.
- PfxBind sin errores nuevos, verificar_pfx 0 errores y PaYaml OK.

**How to apply:** al partir de una publicada, revisar que los controles de plantilla de galería no queden sin X ni con Width=1. Antes de entregar, comparar con hist.py (pp13/hist.py) y pedir que revisen el Width en Studio antes de publicar.
