# Presentación de la práctica INI 2026 (Julián, Saúl y Kelly)

## Qué es
Presentación no técnica de todo lo que hicieron los tres practicantes en la División de Ingeniería (INI) de la ACP:
apps, tableros, modelos 3D, realidad virtual, apoyo al laboratorio de impresión 3D y actividades extracurriculares.

Se generó como **PowerPoint editable** de 39 diapositivas (Arial, solo cuadros de texto, formas e imágenes) y se
importó a **Canva**. Incluye además una **explicación técnica** en texto para responder preguntas de ingenieros que no
son de sistemas: OPP-S y SVG, revisión de planos con visión artificial, app de Modix y Planos a 3D.

## Autores y fechas
- Contenido: Julián Fumarola, Saúl Barria y Kelly Reyes. Cada uno aportó su material según
  `DATOS/reparticion/repartición de archivos.txt`.
- La presentación (PPTX, capturas e importación a Canva) la hizo Claude Code el **09/12/2026**.
- 10/12/2026: el equipo siguió en una **copia en Canva**. Claude llenó su página 11 (Bóveda de planos) con el contenido
  del proyecto `03_Boveda_de_Planos_Manual_y_Videos`.
- 11/12/2026: «Explicación técnica - librerías y cómo se hizo.txt».

## Versión incluida
- `ENTREGABLE/Presentación práctica INI 2026 - Julián, Saúl y Kelly.pptx`: 39 diapositivas, 09/12/2026, de
  `C:\Users\FABLAB\Downloads\Presentación viernes\`. Es idéntico a `D:\ClaudeTemp\PresentacionViernes\salida\Presentacion_practica.pptx`.
- **La versión más reciente está solo en línea, en Canva**. No hay una exportación local de esa copia.
  - Diseño original, importado del PPTX (39 págs.): https://www.canva.com/design/DAHdRQIaSyY/3ZCewFxZokif4ZAO544dBQ/edit
  - **Copia del equipo**, la que se presenta («Copia de Práctica INI 2026…», 44 págs.; la pág. 11 es la Bóveda de
    planos): https://www.canva.com/design/DAHdWgyY2AA/gb_wxTEF2YsLbhH0EkbdFQ/edit
- Generador: `D:\ClaudeTemp\PresentacionViernes\` (`generar_ppt.py`, `PLAN.md`…).

## Estructura de la carpeta
```text
ENTREGABLE/
  Presentación práctica INI 2026 - Julián, Saúl y Kelly.pptx
  Explicación técnica - librerías y cómo se hizo.txt
DOCUMENTACION/
  Pendientes y notas de la presentación.txt     espacios reservados, material faltante, decisiones a revisar
  vista_previa_diapositivas/s01…s39.png         exportación con PowerPoint (control de calidad)
FUENTE/
  generar_ppt.py        genera el PPTX (python-pptx)
  PLAN.md               plan, fuentes de cada ítem y estado
  exportar_png.ps1      PowerPoint COM → PNG por diapositiva
  canva.mjs             Canva por CDP: estado, clic por texto, importar PPTX
  cdp.mjs, paso.mjs, preview.mjs, studio_barra.mjs   capturas de Power Apps Studio por CDP (Edge 9222)
  bidi.mjs              cliente WebDriver BiDi para Firefox (misma interfaz que cdp.mjs)
  html_cap.mjs, captura_ventana.ps1, clic_pantalla.ps1, hoja_contacto.py, titulos.sh, _lista_act.txt
  herramientas_navegador/   copia del perfil de Edge por VSS, utilidades de pestañas y edgereal (C#)
DATOS/
  capturas/             capturas de las apps tomadas por Claude (VMO, OPP-S, Marcaciones, INI-PY, Planos a 3D, Tour 360, bitácora)
  logos/                logos de la ACP usados en las diapositivas (de los recursos del OBS Manager de Kelly)
  reparticion/          lista de qué va en la presentación y de dónde sale (txt + 2 fotos de las notas a mano)
```

## Cómo abrir o usar
- Abra el PPTX con PowerPoint, o use el enlace de Canva de la **copia del equipo**, que es la versión vigente.
- La explicación técnica (`.txt`) es un guion de apoyo para responder preguntas.
- Para regenerar el PPTX, ver `REPLICAR_CON_CLAUDE.md`. Necesita las imágenes de origen, que no se incluyen.

## Manual
No aplica.

## Tecnologías y librerías
- Python 3.12:
  - python-pptx 1.0.2, para el PPTX;
  - Pillow 12, para recortar y escalar imágenes y respetar el EXIF;
  - WIC de Windows desde PowerShell, para convertir HEIC a JPG.
- PowerPoint por COM: exportación a PNG para revisar las diapositivas.
- Node.js 26 y Chrome DevTools Protocol (CDP), sobre la copia del perfil de Edge con `--remote-debugging-port=9222`:
  - capturas de Power Apps Studio en vista previa;
  - manejo de Canva: importar el PPTX y copiar y pegar páginas.
- `edgereal.exe` (C#, .NET 4) para capturas en el Edge real (SharePoint e INI-PY).

## Archivos no incluidos
| Ruta original | Motivo |
|---|---|
| `D:\ClaudeTemp\PresentacionViernes\perfil_html\` | **Perfil de navegador** (cookies y sesión) |
| `D:\ClaudeTemp\EdgeSesion\perfil\`, `perfil_ff\`, `cookies_diag.mjs`, `copia.log` | Perfiles con sesión, diagnóstico de cookies y registro de copia |
| `D:\ClaudeTemp\PresentacionViernes\fuentes\` (384 MB) | Material de origen de Saúl y Kelly extraído de sus zips (fotos, manuales, láminas). No se hizo con Claude; el PPTX ya contiene lo usado |
| `C:\Users\FABLAB\Downloads\Presentación viernes\` (Saul\, Kelly\, Actividades\, Saul kelly Julian\, Saúl y julian\, saul y kelly\, plantilla PPT canva\) | Material de origen de los practicantes. Incluye `Saul\PARA PRESENTACION - Saúl Barria(…).zip` (**2,7 GB, > 2 GB**) e `Instalador_SafePilot.zip` (1,7 GB) |
| `D:\ClaudeTemp\PresentacionViernes\img\` | Caché de imágenes ya recortadas que regenera `generar_ppt.py` |
| `D:\ClaudeTemp\PresentacionViernes\capturas\_*.png/jpg`, `qa\_rev_*.png` | Hojas de contacto y capturas de control temporales |
| `D:\ClaudeTemp\PresentacionViernes\salida\Presentacion_practica.pptx` | Duplicado idéntico del PPTX entregado |
| `generar_ppt_v1.py.bak`, `parche_v2.py`, `parche_v3.py` | Versión anterior y parches ya aplicados en `generar_ppt.py` |
| `D:\ClaudeTemp\PresentacionViernes\boveda\` | Va en el proyecto `03_Boveda_de_Planos_Manual_y_Videos`. Su subcarpeta `hh\` (video de horas hombre interrumpido) no se copió |

## Archivos solo en la copia local (>100 MB)
Ninguno.

## Estado y pendientes
Lista completa en `DOCUMENTACION/Pendientes y notas de la presentación.txt`. Lo principal:
- Espacios reservados en el PPTX:
  - diapositiva 10: Modix BIG-Meter V4 (Julián);
  - diapositiva 19: Bóveda de planos y limpieza de la Bambu Lab (Saúl). La Bóveda ya está en la página 11 de la copia de Canva.
- Faltó material de Kelly para la diapositiva 25: render de pasamanos, UltiMaker, tela del comedor y despedida.
- La diapositiva 31 (boquilla de la H2S) usa imágenes de referencia del manual; conviene cambiarlas por fotos propias.
- Revisar con el equipo:
  - la asignación de las fotos de las actividades (diapositivas 37 y 38);
  - el Tour 360 usado para «Miraflores (Metaquest)».
- No se puede confirmar qué cambios manuales hizo el equipo en la copia de Canva después del 10/12/2026.
