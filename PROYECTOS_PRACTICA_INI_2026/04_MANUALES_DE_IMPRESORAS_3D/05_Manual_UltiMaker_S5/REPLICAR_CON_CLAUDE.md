# Replicar o continuar con Claude Code: Manual UltiMaker S5

## Contexto mínimo
Este proyecto tiene dos partes:

1. **Manual en Word, terminado el 02/12/2026:** «Manual de uso, mantenimiento y solución de problemas de la UltiMaker S5», de 97 páginas. Se genera con docx-js y después se procesa en Word.
2. **Versión 2, en progreso desde el 03/12/2026:** PDF más HTML interactivo con el estilo del manual H2S. Están hechos el contenido de 28 capítulos, los datos de los módulos y un PDF borrador de 182 páginas. Faltan el HTML, la revisión, la documentación y el ZIP.

## Requisitos del equipo
- **Windows 10 con Microsoft Word instalado.** Word se usa por COM para el posproceso. Trabaje en `D:\`, porque C: está casi lleno.
- **Node.js** (el PC tiene la v26.4.0) con el paquete npm `docx@9.16.2`. Se instala dentro de `build\` con `npm install docx@9.16.2`. Si npm está bloqueado por el proxy, reutilice un `node_modules` existente.
- **Python 3.12**, ejecutado como `py -I`, con matplotlib, Pillow, PyMuPDF y numpy. Ya están instalados.
- **Chrome o Edge** para el PDF de la versión 2.
- **VBScript:** `post.vbs` tiene que convertirse a UTF-16 (`post16.vbs`) para que `cscript` lea bien las tildes. La versión en PowerShell (`post.ps1`) **no funciona**, porque `SetPlaceholderText` no acepta argumentos omitidos. Use la de VBScript.

## Pasos para reconstruir el Word
Trabaje en una copia de `FUENTE\Generador_DOCX` (por ejemplo `D:\ClaudeTemp\S5docx`). `main.js` y `lib.js` buscan las figuras en `..\work\fig`.

1. Recree `build\dims.json`, que contiene el tamaño en píxeles de las 48 figuras y se perdió con la limpieza del scratchpad:
   ```bash
   cd D:/ClaudeTemp/S5docx
   py -I -c "import json,os;from PIL import Image;d={f:list(Image.open(os.path.join('work/fig',f)).size) for f in os.listdir('work/fig')};json.dump(d,open('build/dims.json','w'),indent=0)"
   ```
2. Genere el `.docx` base:
   ```bash
   cd build && npm install docx@9.16.2 && node main.js && cd ..   # crea build/out.docx
   ```
3. Haga el posproceso en Word (PowerShell). Esto pone el idioma es-ES, crea los controles de contenido de la portada con selector de fecha, actualiza el índice y los campos, guarda el `.docx` y exporta el PDF:
   ```powershell
   $S = "D:\ClaudeTemp\S5docx"; New-Item -ItemType Directory -Force "$S\qa" | Out-Null
   cscript //nologo "$S\tools\post16.vbs" "$S\build\out.docx" "$S\qa\manual.docx" "$S\qa\manual.pdf"
   ```
4. Si edita esquemas, regenérelos con `SCHEM_K=1.8 py -I tools/schematics.py <carpeta_raíz>`. Las figuras de fotos con `tools\photos.py` necesitan los originales, que no están incluidos: `dl\commons\orig` y `cura\shots`.
5. Para el control de calidad:
   - `py -I tools/render.py qa/manual.pdf qa/pages` pasa las páginas del PDF a PNG.
   - `tools/sheet.py` arma hojas de contacto de 8 páginas.
   - `py -I tools/links.py qa/manual.docx qa/links.tsv` comprueba los enlaces.

## Pasos para continuar la versión 2
```powershell
robocopy "<RAIZ>\04_MANUALES_DE_IMPRESORAS_3D\05_Manual_UltiMaker_S5\FUENTE\Ultimaker_S5_Manual_v2" "D:\Ultimaker_S5_Manual" /E
```
Después, desde `01_Manual_PDF\Fuente_Editable`:
```bash
node generar.js                 # datos del HTML, imágenes, manual_s5_impresion.html, _informe_generacion.txt
py -I generar_pdf.py            # PDF carta con índice paginado y marcadores
```

## Prompt sugerido
```
Continúa el manual UltiMaker S5 (ACP, División de Ingeniería). Hay dos partes en
04_MANUALES_DE_IMPRESORAS_3D\05_Manual_UltiMaker_S5: el Word final (MANUAL\*.docx, generador en
FUENTE\Generador_DOCX) y la versión 2 PDF+HTML en progreso (FUENTE\Ultimaker_S5_Manual_v2, cópiala a
D:\Ultimaker_S5_Manual). Lee README.md y REPLICAR_CON_CLAUDE.md. Para la v2 falta: revisar el catálogo de
accesorios y precios, terminar la revisión del PDF página por página, construir el HTML (Manual-S5.html,
index.html, buscador, diagnóstico, calendario, registro, calculadora, checklists, tema claro/oscuro, móvil)
siguiendo el manual H2S, 04_Documentacion, README y el ZIP ULTIMAKER_S5_MANUAL_COMPLETO_V1.0.zip.
Reglas: solo contenido válido para la S5; omite Modix, Duet, IDEX Auto Dual, BLTouch y ZC0/ZC1; no generes
imágenes que simulen fotos o menús; cada imagen con crédito y enlace; verifica enlaces. El QR queda vacío
hasta que te dé la URL. No publiques nada. Responde en español.
```

## Decisiones de diseño y lecciones aprendidas
- **Imágenes:**
  - No se usaron imágenes de UltiMaker en el Word: sus condiciones prohíben reproducirlas sin permiso escrito.
  - Las fotos son de Wikimedia Commons (CC BY-SA, CC0 o dominio público), cada una con crédito y enlace.
  - Las capturas de Cura son propias, tomadas en la versión 5.1.0 en español. La versión se indica en cada pie.
- **Esquemas:**
  - Se hacen con matplotlib y llevan la etiqueta «ESQUEMA — no es una fotografía».
  - La fuente se escala con `SCHEM_K=1.8`, y `KF` permite ajustar figuras concretas.
- **docx-js:**
  - Se arma en dos pasadas: la primera recoge los números de figura y la segunda resuelve las referencias con `figRef`.
  - Error conocido: `'texto'.sub` es una función de JavaScript (`String.prototype.sub`). Hay que comprobar `typeof it === 'object' && Array.isArray(it.sub)`.
  - Para que no se partan las fichas de procedimiento, se usa `keepNext` en todas las filas salvo la última.
- **Contenido:**
  - Cada procedimiento indica cuándo hacerlo, herramientas, condiciones previas, pasos, resultado esperado y qué revisar si no sale.
  - Los avisos van justo antes del paso al que se refieren.
- **Privacidad:** el correo del usuario no debe enviarse a servicios externos. Los scripts usan un User-Agent genérico.
- **Python:** escriba los parches de Python con la herramienta Write. Los heredoc de Bash alteran las barras invertidas.

## Cómo verificar que quedó bien
- Word abre el `.docx` sin errores, con las 46 imágenes incrustadas, el índice actualizado y con enlaces, y los campos de la portada editables.
- El PDF exportado tiene unas 97 páginas, sin tablas pequeñas ni fichas partidas.
- `links.py` no muestra enlaces rotos. Algunos sitios, como Wikimedia y la página de Cura, rechazan clientes que no se identifican.
- **Versión 2:** `_informe_generacion.txt` no muestra referencias sin resolver y el PDF se revisa página por página.
