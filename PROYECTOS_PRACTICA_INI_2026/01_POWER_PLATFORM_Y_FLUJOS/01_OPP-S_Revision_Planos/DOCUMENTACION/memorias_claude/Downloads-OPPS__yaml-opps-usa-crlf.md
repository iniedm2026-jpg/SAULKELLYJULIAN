---
name: yaml-opps-usa-crlf
description: Los .txt/.yaml de pantallas OPPS usan CRLF; hay que preservarlo al editarlos por script.
metadata:
  type: project
---

Los archivos de pantalla de OPPS (`editor img.txt`, `pdf.txt`, `inicio.txt` en
`C:\Users\FABLAB\Downloads\OPPS`) están guardados con finales de línea CRLF y sin BOM.

**Why:** Al parchearlos con Python en modo texto, la lectura universal-newlines
convierte CRLF a LF y el fichero se reescribe entero con LF. El diff pasa a mostrar
las 3000 líneas como cambiadas y se pierde la revisión de un cambio quirúrgico.

**How to apply:** Leer/escribir en binario, o reconvertir al final
(`b.replace(b'\r\n', b'\n').replace(b'\n', b'\r\n')`) y comprobar el conteo antes de
enseñar el diff. Ver también [[diff-contra-version-funcional-primero]].
