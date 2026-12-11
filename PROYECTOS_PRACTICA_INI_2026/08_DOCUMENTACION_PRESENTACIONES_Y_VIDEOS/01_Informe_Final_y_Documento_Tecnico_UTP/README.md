# Informe final de la práctica profesional y documento técnico (UTP-FISC)

## Qué es
Documentos del trabajo de graduación (modalidad práctica profesional, UTP, Facultad de Ingeniería de Sistemas
Computacionales) de **Julián Fumarola**, generados por programa a partir del anteproyecto, el reglamento de la FISC de
2018 y el inventario real de las soluciones (apps de Power Apps, flujos de Power Automate y la app de escritorio de
revisión de planos):

- **Informe final** (Word y PDF): 108 páginas; cuerpo de 81 (capítulo I a recomendaciones), 41 tablas, 18 figuras y
  63 referencias IEEE generadas por Word.
- **Documento técnico de las soluciones** (Word y PDF): 76 páginas, 47 tablas y 9 figuras. Explica cómo se hizo cada app:
  servicios, lenguajes, modelos de datos, flujos, despliegue y mantenimiento.
- **Informe de avance** (octubre de 2026): subproyectos 1 y 3 añadidos al final del anteproyecto.

Subproyectos documentados: 1 Marcaciones, 3 OPP-S y 4 Revisión de planos con visión artificial. El subproyecto 2,
Gestión de Entregables, quedó con **espacio reservado**: secciones 3.3.2, 4.2.2 y anexo F del informe, y capítulo 4
del documento técnico.

## Autores y fechas
- Autor de los documentos: Julián Fumarola. Los textos y figuras se generaron con Claude Code a pedido suyo.
- Informe de avance: 23/10/2026. El usuario corrigió un «}» el 03/12/2026.
- Informe final y documento técnico: 03/12 y 04/12/2026, versión entregada el **04/12/2026**.
- Práctica: del 11/05 al 30/10/2026. Las versiones finales de las soluciones son las del 02/12/2026.

## Versión incluida
- Entregables del 04/12/2026, copiados de `D:\Proyectos práctica JFUMAROLA\Proyecto\`.
- Generadores copiados de `D:\ClaudeTemp\InformeFinal\` (informe final y documento técnico) y de
  `D:\ClaudeTemp\Anteproyecto\` (informe de avance de octubre).

## Estructura de la carpeta
```text
ENTREGABLE/
  Informe final - Fumarola Julián - Práctica profesional.docx / .pdf
  Documento técnico de las soluciones - Fumarola Julián.docx / .pdf
  Anteproyecto Fumarola Julián Final FISC - con informe de avance.docx   (avance de octubre)
DATOS/
  Anteproyecto Fumarola Julián Final FISC.docx      anteproyecto original del usuario (base de todo)
  reglamento_trabajo_graduacion_2018_junta_facultad_12-11-2018.pdf
  capturas_planos/hallazgos.png, juego.png          únicas capturas de la app de planos usadas en los documentos
FUENTE/
  InformeFinal/     PLAN_CONTINUAR.md (estado y reglas), scripts/, figuras/, inventario/, fuentes/*.txt
  Anteproyecto/     scripts/ (contenido.py, construir_docx.py, figuras.py…), figuras/, inventario/, unpacked/, web/
```

## Cómo abrir o usar
- Los documentos finales están en `ENTREGABLE/`. El PDF es la versión que se entrega; el .docx sirve para editar.
- Para regenerarlos, ver `REPLICAR_CON_CLAUDE.md`. Se necesitan Python 3.12 (`py`) y Microsoft Word, que actualiza los
  campos, índices y bibliografía y exporta el PDF.

## Manual
No aplica: es documentación académica. Los manuales de usuario de cada app están en sus proyectos.

## Tecnologías y librerías
- Python 3.12: el generador propio de WordprocessingML (`ooxml.py`) escribe el .docx sin python-docx. Pillow da el
  tamaño de las imágenes y matplotlib dibuja las figuras (`fig_util.py`, `figuras_final.py`, `figuras.py`).
- Word por COM desde PowerShell (`actualizar_word.ps1`): fija el estilo IEEE, actualiza campos, índices y bibliografía,
  cuenta las páginas del cuerpo y exporta el PDF.
- Node.js con el servidor MCP `power-automate` (solo lectura) para el inventario de flujos y apps
  (`inventario/*.mjs`, `_trabajo_opps/*.py`).

## Archivos no incluidos
| Ruta original | Motivo |
|---|---|
| `D:\ClaudeTemp\InformeFinal\inventario\_aux\actual\CorrectExcel+Message v6 HTTP AUTO INIE-DM__….json` | **Secreto**: el flujo trae el secreto de cliente de Azure AD de su acción HTTP |
| `D:\ClaudeTemp\Anteproyecto\inventario\flujos_marc\` los JSON `CorrectExcel+Message_INIE-DM_v4_HTTP`, `…_v1_HTTP_AUTOM_TICO`, `…_v6_HTTP_AUTO_INIE-DM`, `…_v6_HTTP_AUTO_INIE-SUPERVISORES`, `descargaarchivo`, `Get_Teams_TimeCards_INI-PY` y `HTTP_request` | **Secreto**: el mismo secreto de cliente. Sí se copiaron sus resúmenes `.txt` |
| `D:\ClaudeTemp\Anteproyecto\inventario\app_*.json` (4) | **URL firmadas** (SAS) de descarga de los .msapp. Los .msapp sí se copiaron |
| `D:\ClaudeTemp\InformeFinal\tmp\`, `prueba\` | Temporales de trabajo: extractos de los agentes y documentos de prueba |
| `D:\ClaudeTemp\InformeFinal\fuentes\avance\`, `fuentes\oct\` | Docx descomprimidos; su texto está en `fuentes/*.txt` |
| `D:\ClaudeTemp\Anteproyecto\revision\`, `trabajo\`, `cronograma_zoom*.png` | Capturas de control y copia de trabajo que regenera el script |
| `D:\ClaudeTemp\Anteproyecto\borrador_informe.docx`, `informe_actualizado.docx/.pdf` | Versiones anteriores del informe de avance; la vigente está en `ENTREGABLE/` |
| `D:\ClaudeTemp\Anteproyecto\original.pdf`, `original_2026-10-23.docx` | Copias del anteproyecto original; el .docx es idéntico al de `DATOS/` |
| `__pycache__/`, `~$*.docx` | Cachés y archivos de bloqueo de Word |

## Archivos solo en la copia local (>100 MB)
Ninguno.

## Estado y pendientes
- **Terminado y entregado** el 04/12/2026.
- Pendiente del autor: redactar el subproyecto 2 (Gestión de Entregables) en los espacios reservados.
- Tras pulsar F9 en Word, la bibliografía vuelve a decir «Available»; `actualizar_word.ps1` lo cambia a «Disponible».
- Los scripts usan rutas absolutas (`D:/ClaudeTemp/InformeFinal`, `D:/ClaudeTemp/Anteproyecto`). Para regenerar,
  ver `REPLICAR_CON_CLAUDE.md`.
