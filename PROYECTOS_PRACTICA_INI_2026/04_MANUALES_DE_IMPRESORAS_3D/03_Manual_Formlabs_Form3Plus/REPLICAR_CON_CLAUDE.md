# Replicar o continuar con Claude Code: Manual Formlabs Form 3+

## Contexto mínimo
Es el manual de la Formlabs Form 3+ para la División de Ingeniería de la ACP. La autora indicada es Kelly Reyes y la versión es la v1.0.

- **Formato:** PDF y HTML interactivo con el estilo del manual H2S. El repositorio público de referencia es github.com/sbarria1209-droid/H2S_Manual_Fase1.
- **Fuente única:** los capítulos están en `_herramientas\fuente\capitulos\capNN.html` y los datos en `_herramientas\fuente\datos\*.json`. `compilar.py` produce los datos del HTML y `generar_pdf.py` produce el PDF.
- **Estado:** el proyecto quedó a medias. Hay 23 de 41 capítulos escritos, 11 compilados, y falta el ZIP final.

## Requisitos del equipo
- **Windows 10.** Trabaje en `D:\`, porque C: está casi lleno.
- **Python 3.10 o superior**, ejecutado como `py` (el PC tiene 3.12). Necesita Pillow, lxml y PyMuPDF, que ya están instalados. `pip` puede estar bloqueado por el proxy corporativo.
- **Microsoft Edge** en su ruta estándar. Lo usa `generar_pdf.py`.
- **Estructura obligatoria:** `compilar.py` y `generar_pdf.py` calculan la raíz como `Path(__file__).parent.parent`. Por eso necesitan `_herramientas\`, `02_Prototipo_Navegable\`, `03_Recursos_Visuales\` y `01_Manual_PDF\` dentro de la misma carpeta.

## Pasos para reconstruir, ejecutar y probar
1. Arme la carpeta de trabajo:
   ```powershell
   $R = "<RAIZ>\04_MANUALES_DE_IMPRESORAS_3D\03_Manual_Formlabs_Form3Plus"
   $W = "D:\manual formlabs3\Formlabs_Form3Plus_Manual"   # o D:\ClaudeTemp\Form3Plus\Formlabs_Form3Plus_Manual
   robocopy "$R\MANUAL\Formlabs_Form3Plus_Manual" $W /E
   robocopy "$R\FUENTE\Formlabs_Form3Plus_Manual" $W /E
   robocopy "$R\FUENTE\_investigacion" "$W\..\_investigacion" /E
   ```
2. Compile y genere el PDF desde `Formlabs_Form3Plus_Manual`:
   ```bash
   py _herramientas/compilar.py      # escribe 02_Prototipo_Navegable/data y _herramientas/informe_compilacion.md
   py _herramientas/generar_pdf.py   # escribe 01_Manual_PDF/Manual_Formlabs_Form3Plus_V1.0.pdf
   ```
3. Antes de continuar, revise `_herramientas\informe_compilacion.md`. Tiene que terminar **sin errores**.
4. Para probar en el navegador:
   - Sirva la carpeta con `py -m http.server` y abra `_herramientas/pruebas/rutas.html`.
   - También puede abrir `02_Prototipo_Navegable\Manual-Form3Plus.html` y revisar la consola.

## Prompt sugerido
```
Continúa el manual Formlabs Form 3+ (ACP, División de Ingeniería, autora Kelly Reyes, v1.0) en
D:\manual formlabs3\Formlabs_Form3Plus_Manual (si no existe, ármala con MANUAL\ y FUENTE\ de
04_MANUALES_DE_IMPRESORAS_3D\03_Manual_Formlabs_Form3Plus según REPLICAR_CON_CLAUDE.md).
Lee _herramientas\ESPECIFICACION_CONTENIDO.md, 04_Documentacion\Guia_Actualizacion.md y el README.md del
proyecto. Faltan los capítulos 05, 06, 11, 12, 14, 18, 19, 21-24, 31-34, 39, 40 y 41, registrar las imágenes
que citan los capítulos (66 errores en informe_compilacion.md), generar_documentacion.py, README.md,
Control_de_Calidad.md, revisión del PDF página por página y el ZIP FORMLABS_FORM3PLUS_MANUAL_COMPLETO_V1.0.zip.
Reglas: fuente principal = manual oficial Form 3+ ES REV 01 (en _investigacion); no inventes datos; verifica
enlaces y precios; separa Oficial / Recomendación del laboratorio / Pendiente de confirmar; solo procedimientos
válidos para la Form 3+ (Grey V5 es solo Form 4; no uses fotos de Form 4/3L/2); lavado y curado por material,
versión y generación; redacta de usted, con punto decimal. No publiques nada. Responde en español.
```

## Decisiones de diseño y lecciones aprendidas
- **Inspecciones trimestrales:** el manual oficial Form 3+ ES REV 01 no coincide con la guía web. Hay que citar ambos.
- **Vida útil del tanque:** se mide en horas de impresión y días con resina, que son las unidades de Formlabs. No se mide en capas.
- **Capítulos y documentos generados:**
  - El capítulo 41 (referencias) lo arma `compilar.py` a partir de los `referencias_*.json`.
  - No hay que editar a mano `02_Prototipo_Navegable\data\*` ni `Fuente_Editable\Manual_Form3Plus_impresion.html`, porque se regeneran.
- **Agentes de contenido:** en la sesión original, 8 o 9 agentes escribían capítulos, datos y fotos en paralelo. El corte por límite de uso los detuvo, así que hay que revisar lo que entregaron antes de seguir. Por ejemplo, el capítulo 25 cita imágenes que todavía no están registradas.
- **Capturas:** en las capturas de PreForm o de la impresora hay que ocultar contraseñas, direcciones IP y datos internos.

## Cómo verificar que quedó bien
- `informe_compilacion.md` no tiene errores, y aparecen 41 capítulos con todas sus imágenes registradas.
- El PDF tiene índice numerado, marcadores y portada con foto real. Se revisa página por página para que no haya páginas vacías ni tablas partidas.
- La prueba de rutas en el navegador pasa sin errores de JavaScript con el contenido completo.
- Existe `FORMLABS_FORM3PLUS_MANUAL_COMPLETO_V1.0.zip`.
