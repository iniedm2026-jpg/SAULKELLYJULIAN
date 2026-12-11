# SafePilot Log Visualizer: documentación formal

- **Fecha:** 3 de diciembre de 2026.
- **Versión documentada:** 6.5, con identificador de compilación `a7c4940d186c`, del 21-10-2026.
- **Modelo seguido:** el manual de usuario de OPP-S (`D:\FLUJOS OPPS\OPP-S entrega final\05_Manual_usuario\Manual_usuario_OPP-S.pdf`). Se repiten su sistema de diseño (portada institucional, índice, figuras con marcadores numerados y leyendas, notas) y su método de generación (Python → HTML → PDF con Edge).
- Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).

## Qué contiene

| Ruta | Contenido |
|---|---|
| `Manual_SafePilot_v6.5.pdf` | Manual de usuario y documentación técnica (38 páginas, 29 figuras). |
| `fuentes_manual\` | `manual.py` (genera el HTML), `generar.ps1` (HTML → PDF), `capturas\` (PNG y JSON con la posición de cada control), tipografía y logo. |
| `herramientas_capturas\` | Guiones que tomaron las capturas reales de la versión 6.5 sin mostrar ventanas en pantalla. |
| `ejemplos\SafePilot_Transit_ARCOLA_prueba.mp4` | Vídeo de prueba generado con la 6.5: 6 s, H.264, 1280 × 720. |

## Estructura del manual

1. **Introducción:** propósito, datos de entrada, resultados (4 CSV), requisitos e instalación.
2. **Parte A, uso de la aplicación (A1–A9):**
   - Ventana principal, carga y procesamiento.
   - Mapa de Navegación: embarcaciones, capas, ajustes, buque a escala, selección, reproducción.
   - Tablas, Resumen, filtros y exportación, vídeo, ayuda y configuración.
   - Atajos y solución de problemas.
3. **Parte B, documentación técnica (B1–B13):**
   - Arquitectura, pila tecnológica, estructura del código.
   - Procesamiento del log, representación en el mapa, mapas base, rendimiento.
   - Compilación y distribución, registro del desarrollo (24-sep a 23-oct-2026) y variante en Rust.
   - Estado de la 6.5 y pendientes, columnas de los CSV, ubicación de los archivos.

## Cómo se hizo

- Las figuras de la Parte A son **capturas reales de la versión 6.5**. Los módulos se extrajeron del propio `SafePilot_Log_Visualizer.exe` (`extraer_pyz.py`) y se ejecutaron con su carpeta `_internal`. Cada control se capturó con `grab()` de Qt y su posición se guardó junto a la imagen para colocar los marcadores.
- Log de ejemplo: `D:\entrega_6_5\SafePilot Files\2026-10-16 05-34 (ARCOLA) 2h32m.log`.
- Las opciones de cada desplegable se leyeron de la aplicación en ejecución (`capturas\datos_ui.json`). Las columnas de los CSV se tomaron de una exportación real (`capturas\columnas_csv.json`).
- El registro del desarrollo (B9) se reconstruyó a partir del historial de instrucciones de Claude Code y de los `LEEME` / `INFORME` de cada carpeta de entrega. Las sesiones originales ya no existen en el equipo: la limpieza automática borra las de más de 30 días.

## Probado con la versión 6.5 para este documento

| Prueba | Resultado |
|---|---|
| Procesar un log de 24 MB (ARCOLA) por primera vez | Unos 19 s. Resultado: 458 embarcaciones, 9 217 filas de navegación, 52 424 AIS y 173 482 de bitácora. |
| Procesar un log de 33 MB (VITA KOUAN) por primera vez | Unos 43 s. |
| Exportar los CSV completos | 4 archivos de 54, 23, 15 y 42 columnas, en UTF-8 con BOM. |
| Generar un vídeo de 3 min a 30× | Correcto, en menos de 2 s. |
| Cancelar una generación de vídeo | No deja ningún archivo. |
| Marcar «Todas» (458 embarcaciones) | Unos 300 s hasta «Selección actualizada». |

Lo que encontré al verificar (detalle en el apartado B11 del manual):

- El botón **Satélite** está deshabilitado en la 6.5, también en `D:\SafePilot_Satelite`.
- No hay en disco código fuente editable de la 6.5. La versión más cercana es la 6.1, en `D:\SafePilot_LineaOptima\FUENTE`.
- El diagnóstico del ejecutable informa «Pruebas suavizado: HAY FALLOS».
- La ventana sigue mostrando la versión «6.0».

## Regenerar el PDF

Después de editar `fuentes_manual\manual.py`, ejecute en PowerShell:

```powershell
& 'D:\SafePilot_Documentacion\fuentes_manual\generar.ps1'
```

Requiere Python 3.12 con Pillow y Microsoft Edge. El PDF se genera en `fuentes_manual\Manual_SafePilot.pdf`.

## Volver a tomar las capturas (solo si cambia la aplicación)

1. Copie la carpeta `_internal` del portable a `D:\SafePilot_Documentacion\trabajo\runtime65`.
2. Extraiga los módulos del ejecutable:

   ```
   py -3 -I herramientas_capturas\extraer_pyz.py <exe> trabajo\runtime65
   ```

3. Copie a esa carpeta un `main.py` de la fuente (se usa para el indexado en un proceso aparte).
4. Ejecute, en este orden:
   - `py -3 -I herramientas_capturas\capturas.py`
   - `captura_progreso.py <log>`
   - `datos_ui.py`
   - `captura_video_progreso.py`

Requiere PySide6 6.11.2, la misma versión que el ejecutable. Las ventanas no aparecen en pantalla y las preferencias reales del usuario no se tocan.
