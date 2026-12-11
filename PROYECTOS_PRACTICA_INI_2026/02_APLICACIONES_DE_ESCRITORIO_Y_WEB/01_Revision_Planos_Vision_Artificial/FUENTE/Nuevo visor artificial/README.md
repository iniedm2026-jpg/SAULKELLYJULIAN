# Visor de planos: revisión de planos de Diseño de Máquinas (ACP)

Proyecto portable para revisar y proponer planos de Diseño de Máquinas según la *Guía para el desarrollo de planos* (ACP, 2025), sus Anexos 32-34, ASME Y14.5-2018 y los estilos de Inventor de la División.

## Mover o copiar el proyecto

Se copia la carpeta completa. Todas las rutas internas son relativas. Requisitos del equipo destino:

```
Python 3.10 o superior
pip install pymupdf
```

## Estructura

| Carpeta | Contenido |
|---|---|
| `CLAUDE.md` | Instrucciones del asistente (se cargan solas al abrir Claude Code en esta carpeta) |
| `00_control/` | CONFIGURACION, INDICE y documentos base del proyecto |
| `01_casos/<caso>/rev_<X>/` | Planos por caso y revisión: `original/` (solo lectura), `render/`, `zonas/` |
| `02_referencias_validadas/` | Planos de ejemplo elegidos por el senior |
| `03_normas_y_bibliografia/` | Guía ACP, ASME Y14.5-2018, escalas, extractos y registro de normas |
| `04_plantillas_vigentes/` | Estilos `.styxml` de Inventor y sus reglas |
| `05_conocimiento/` | Lista de verificación DM, criterios, decisiones y cobertura |
| `06_resultados/<caso>/rev_<X>/<fecha>/` | Informes de revisión |
| `07_herramientas/` | Scripts locales |
| `99_archivo_original/` | Paquetes recibidos sin modificar |

## Flujo para un plano nuevo

1. Registrar el plano (copia el original, lo deja en solo lectura, calcula el hash, renderiza las hojas y lo agrega al índice):
   ```
   py -I 07_herramientas/registrar_plano.py "<ruta>\plano.pdf" <caso> <revision>
   ```
   Si la revisión es desconocida, se usa `PENDIENTE`. Cada nueva revisión del mismo plano va en su propia carpeta `rev_<X>`.
2. Completar `01_casos/<caso>/CONTEXTO.md`.
3. Ampliar zonas cuando haga falta (cajetín, lista de partes, notas). Ejemplo para la hoja 1, cuadrante inferior derecho a 300 dpi:
   ```
   py -I 07_herramientas/render_pdf.py "01_casos/<caso>/rev_<X>/original/plano.pdf" "01_casos/<caso>/rev_<X>/zonas" --zona 1 0.5 0.5 1 1 --dpi 300
   ```
4. Pedir la revisión al asistente. El informe se genera desde `06_resultados/_plantilla/REVISION_PLANTILLA.md` aplicando `05_conocimiento/LISTA_VERIFICACION_DM.md`.
5. Revisión del senior, registro en `DECISIONES.md` y actualización de `CRITERIOS.md` y `COBERTURA.md`.

## Aplicación de revisión (Revisión de Planos 2.1)

La aplicación de escritorio de la carpeta superior (`../salida/RevisionPlanos_Setup_2.2.0.exe`) aplica `05_conocimiento/LISTA_VERIFICACION_DM.md` como datos y lee `.idw` de Inventor sin Inventor. En escaneos y PDF, un detector de símbolos entrenado ubica globos, marcos GD&T, símbolos de dato, soldaduras y el símbolo de proyección. Sus detecciones son «Inferencia» y se revisan en la capa «Símbolos reconocidos».

- **Informes:** genera informes con la estructura de `06_resultados/_plantilla/REVISION_PLANTILLA.md`; en Configuración, la «Carpeta de reportes» puede apuntar a `06_resultados`.
- **Decisiones:** exporta las validaciones del revisor como decisiones propuestas con la ficha de `DECISIONES.md`, mediante Aprendizaje → Exportar decisiones. El senior decide qué se incorpora.
- **Base de verdad:** la plantilla Excel de la revisión independiente del senior se genera e importa desde Aprendizaje. Debe completarse antes de leer los informes de la aplicación (CLAUDE.md §9.1).
- **Primer caso:** `01_casos/cv2010_5029` (30 planos). Informes en `06_resultados/cv2010_5029/rev_PENDIENTE/2026-10-29/`.

## Otras herramientas

- `py -I 07_herramientas/resumen_styxml.py 04_plantillas_vigentes/inventor_styxml --md salida.md` resume un estilo de Inventor (unidades, escalas, fuentes y cotas).
