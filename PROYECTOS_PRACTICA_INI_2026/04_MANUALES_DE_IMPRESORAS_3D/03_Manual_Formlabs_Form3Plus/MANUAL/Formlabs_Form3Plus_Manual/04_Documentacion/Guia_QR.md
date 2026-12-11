# Guía del código QR — Manual Formlabs Form 3+ v1.0

Autoridad del Canal de Panamá · División de Ingeniería · Laboratorio de impresión 3D

## 1. Estado actual

El manual **no contiene ninguna URL de publicación inventada**. Mientras no se defina la dirección donde se publicará el manual interactivo:

- En la **portada del PDF**, esquina inferior derecha (misma ubicación que en la colección H2S), aparece un **espacio reservado con borde discontinuo** y el texto «QR pendiente de la URL de publicación».
- En el **manual HTML**, la página *Información del documento* (`#/acerca`) indica que el QR está pendiente.

Los códigos QR de los **vídeos** (capítulo 39 y biblioteca de vídeos) sí se generan, porque apuntan a enlaces de YouTube verificados el 2026-12-03.

## 2. Cómo activar el QR cuando tenga la URL

1. Publique el manual (usted lo hará manualmente) y **compruebe que la URL abre** desde un teléfono y desde una computadora.
2. Abra `_herramientas/configuracion.py` y escriba la URL en el campo:
   ```python
   'url_publicacion': 'https://…',
   ```
3. Ejecute, desde la carpeta `Formlabs_Form3Plus_Manual`:
   ```
   py _herramientas/compilar.py
   py _herramientas/generar_pdf.py
   ```
4. Resultado:
   - PDF: la portada muestra **solo el código QR** (sin la URL escrita), con la leyenda «Versión interactiva».
   - HTML: la página *Información del documento* muestra el QR.
5. Escanee el QR impreso con al menos dos teléfonos distintos antes de distribuir el documento.

## 3. Cómo se genera

- Biblioteca local `qrcode.js` (Kazuhiko Arase, licencia MIT), copiada en `02_Prototipo_Navegable/assets/js/vendor/` y en `01_Manual_PDF/Fuente_Editable/`.
- El código se genera **en la computadora**, sin servicios externos ni conexión a internet.
- Nivel de corrección de errores: M.

## 4. Recomendaciones

- Use una URL estable (que no cambie con cada versión) para no tener que reimprimir.
- No use acortadores de enlaces externos sin autorización institucional.
- Si la URL cambia, repita el paso 2 y registre el cambio en el control de versiones (`configuracion.py` → `versiones`).
