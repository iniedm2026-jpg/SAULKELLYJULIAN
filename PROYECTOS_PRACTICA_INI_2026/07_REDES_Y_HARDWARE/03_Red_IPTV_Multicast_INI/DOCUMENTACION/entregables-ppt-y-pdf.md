---
name: entregables-ppt-y-pdf
description: Para presentaciones el usuario pide siempre el par PPTX + PDF; en esta máquina hay PowerPoint y python-pptx para producirlo
metadata: 
  node_type: memory
  type: feedback
  originSessionId: 29563135-6847-465b-9b5e-010a40ac3b70
  modified: 2026-09-04T18:42:18.591Z
---

Cuando el usuario pide una presentación, espera **ambos** formatos: `.pptx` editable y `.pdf`. En este equipo (Windows 10, sin LibreOffice ni pandoc) el flujo que funciona es: generar el PPTX con `python-pptx` (instalado vía `py -m pip`) y exportar el PDF con PowerPoint por COM desde PowerShell — `$pres.SaveAs($dst, 32)`; `ExportAsFixedFormat` falla por conversión de tipos. Para revisar el diseño, `$sl.Export($png, "PNG", 1400, 788)` renderiza cada diapositiva (no hay pdftoppm).

**Why:** Sin PDF el material no se puede circular ni proyectar en cualquier equipo, y el PPTX le permite editarlo antes de exponer.

**How to apply:** Entregar los dos archivos en la misma carpeta, con nombre de archivo en ASCII (los acentos en el nombre generaron un archivo duplicado). Escribir los textos en español con tildes y ñ desde el inicio: corregirlos después con regex falla en las palabras que siguen a un escape `\n`. Ver [[plan-tres-canales-iptv-ini]].
