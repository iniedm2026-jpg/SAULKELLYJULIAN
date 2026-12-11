# Replicar o continuar con Claude: presentación de la práctica INI 2026

## Contexto mínimo
Presentación no técnica de lo hecho por Julián Fumarola, Saúl Barria y Kelly Reyes. Se armó así:
1. Se leyó `repartición de archivos.txt`, que dice qué ítem va y de qué carpeta sale.
2. Se tomaron capturas de las apps y de las páginas.
3. Se generó el PPTX con python-pptx, se revisó exportándolo a PNG con PowerPoint y se importó a Canva.

La versión vigente es la **copia del equipo en Canva**:
https://www.canva.com/design/DAHdWgyY2AA/gb_wxTEF2YsLbhH0EkbdFQ/edit

El diseño original, importado del PPTX, es https://www.canva.com/design/DAHdRQIaSyY/3ZCewFxZokif4ZAO544dBQ/edit.

## Requisitos del equipo
- Windows 10, **Python 3.12 con `py`**, python-pptx 1.0.2 y Pillow 12, ya instalados. **pip está bloqueado** por el
  proxy (falla SSL) y pptxgenjs no está instalado.
- PowerPoint de escritorio (COM) para la exportación de control.
- Node.js 26, que trae `WebSocket` y `fetch` nativos, para los scripts CDP (`*.mjs`).
- Disco C: casi lleno (~4 GB libres): trabajar en `D:\ClaudeTemp\PresentacionViernes`.
- Para capturas y Canva:
  - **Copia del perfil de Edge** con depuración remota en el puerto 9222. Se crea con
    `herramientas_navegador/copiar_perfil_vss.ps1`, que necesita administrador (UAC, lo acepta el usuario) porque copia
    desde una instantánea VSS. Se abre con
    `msedge.exe --remote-debugging-port=9222 --user-data-dir=D:\ClaudeTemp\EdgeSesion\perfil`.
    Sirve para Power Apps y Canva y **caduca en unas 24 h**.
  - **SharePoint no funciona en la copia** (pide contraseña por ADFS). Se usa el Edge real con
    `herramientas_navegador/edgereal/edgereal.exe`. Se compila en Bash con el csc de .NET 4 (el comando que se usó):
    `W=/c/Windows/Microsoft.NET/Framework64/v4.0.30319; $W/csc.exe -nologo -out:edgereal.exe -r:System.Management.dll -r:System.Drawing.dll -r:$W/WPF/UIAutomationClient.dll -r:$W/WPF/UIAutomationTypes.dll -r:$W/WPF/WindowsBase.dll edgereal.cs`.
    Sus pasos (`ventanas`, `frente`, `nueva:URL`, `pagina:png`, `clic:x,y`, `tecla:Ctrl+W`…) están al inicio del .cs.
  - Un Firefox controlado por BiDi o Marionette recibe el bloqueo de Cloudflare («Verify you are human») en Canva, y eso
    **no se salta**.

## Regenerar el PPTX
`generar_ppt.py` lee las imágenes de varias rutas absolutas del equipo original. Ninguna se copió aquí, salvo
`DATOS/capturas` y `DATOS/logos`:

| Constante o ruta | Contenido |
|---|---|
| `CAP = D:/ClaudeTemp/PresentacionViernes/capturas` | = `DATOS/capturas` |
| `ASSETS = …/Presentación viernes/Kelly/OBS manager/obs_manager/assets` | logos (= `DATOS/logos`) |
| `F = D:/ClaudeTemp/PresentacionViernes/fuentes` | fotos y material extraído de los zips de Saúl y Kelly (actividades, fotos INI-PY, HEIC→JPG, OBS, SIA, maquetas, Miraflores) |
| `PV = C:/Users/FABLAB/Downloads/Presentación viernes` | carpetas Saul\, Kelly\, Actividades\, «Saúl y julian», «saul y kelly», «Saul kelly Julian» |
| `ENT = D:/ClaudeTemp/Entregables/manual/capturas` | capturas del manual de Gestión de Entregables |
| `OPM = D:/ClaudeTemp/OPPS-final/manual/capturas` | capturas de OPP-S con datos |
| Otras | `D:/Proyectos práctica JFUMAROLA/Planos visión artificial/docs/capturas`, `D:/Maqueta`, `D:/manual BAMBULAB H2S/...`, `D:/Pasamanos versión 7/Capturas` |

```powershell
cd D:\ClaudeTemp\PresentacionViernes
py -I generar_ppt.py D:\ClaudeTemp\PresentacionViernes\salida\Presentacion_practica.pptx
powershell -ExecutionPolicy Bypass -File exportar_png.ps1 -Pptx D:\ClaudeTemp\PresentacionViernes\salida\Presentacion_practica.pptx -Salida D:\ClaudeTemp\PresentacionViernes\qa
```

Para cambiar solo el texto o una diapositiva **no hace falta regenerar**: edite la copia de Canva o el PPTX entregado.

Estructura de `generar_ppt.py`:
- **Helpers:** `diapositiva()`, `lead()`, `vinetas()`, `imagen()`, `reservado()`, `divisor()`, `galeria()` y `logo()`.
- **Bloques**, separados por comentarios `# ====`: Portada, Equipo, Recorrido, 01 Julián, 02 Saúl, 03 Kelly,
  04 En pareja, 05 En conjunto, 06 Actividades y Cierre.
- **Colores por persona** en `COLOR`.

## Canva por CDP (copia de Edge, puerto 9222)
- `node canva.mjs estado x.png` captura la pestaña de Canva.
- `node canva.mjs importar <ruta.pptx> "<texto del menú>" x.png` intercepta el selector de archivos con
  `Page.setInterceptFileChooserDialog` y `DOM.setFileInputFiles`.
- Para copiar una página entera de un diseño auxiliar a otro se usa `cv.mjs`, que está en el proyecto 03, en `FUENTE/`:
  `TAB=<id del diseño> CMDS=1 node cv.mjs "tecla:Ctrl+A" "tecla:Ctrl+C"`. Luego, en el otro diseño, `"tecla:Ctrl+V"`.
  Con `commands` copy y paste funciona y **respeta las posiciones**.
- En esa pestaña, las coordenadas de la captura son coordenadas CSS. **Verifique «N de 39» (o de 44) después de cada
  clic**: un clic mal puesto agregó una vez una página en blanco.

## Prompt sugerido
```text
Lee README.md y REPLICAR_CON_CLAUDE.md de esta carpeta. Es la presentación de la práctica INI 2026 de Julián, Saúl y
Kelly (PPTX de 39 diapositivas generado con python-pptx e importado a Canva). La versión vigente es la copia del equipo
en Canva: https://www.canva.com/design/DAHdWgyY2AA/gb_wxTEF2YsLbhH0EkbdFQ/edit
Trabaja en D:\ClaudeTemp\PresentacionViernes y no sobrescribas el PPTX entregado (genera uno nuevo).
Lo que necesito ahora es: <p. ej., llenar el espacio reservado de la diapositiva 10 (Modix) con las fotos de la carpeta X>.
Si necesitas Canva o Power Apps, usa la copia de Edge con depuración en el puerto 9222 (si caducó, pídeme aceptar el UAC
para copiarla de nuevo); nunca elijas cuentas ni escribas contraseñas. Fuente Arial, lenguaje no técnico.
Revisa el resultado exportando a PNG con exportar_png.ps1. Responde en español y dame la ruta exacta al terminar.
```

## Decisiones de diseño y lecciones aprendidas
- **Editable en Canva:** solo cuadros de texto, formas simples e imágenes, todo en Arial, para que Canva lo importe como
  diseño editable y muestre la letra igual que PowerPoint.
- **Imágenes:** `preparar()` respeta el EXIF, recorta en modo `cover` o `contain` y reduce a 165 ppp, para que el PPTX
  pese unos 5 MB.
- **Fuentes de cada ítem:** se siguieron al pie de la letra de `repartición de archivos.txt`. Donde decía «dejar espacio»
  se puso un recuadro con `reservado()`. Lo que faltó o se decidió por cuenta propia se anotó en el txt de pendientes
  y no se inventó.
- **Imagen de internet:** solo la Form 3+, como se pidió, con su crédito (Wikimedia Commons, CC BY-SA 4.0).
- **Power Apps:** solo se usó la vista previa; nunca se guardó ni se publicó nada. En OPP-S la vista salía vacía con
  esa cuenta, así que se usaron las capturas con datos del manual.
- **HEIC:** se convierte con WIC de Windows (PresentationCore desde PowerShell), sin instalar nada.
- **Pestañas:** se abren pestañas nuevas y se cierran con Ctrl+W al terminar. No se tocan las pestañas que abrió el
  usuario.

## Cómo verificar que quedó bien
1. `generar_ppt.py` termina con «ok <ruta> 39 diapositivas ~5.2 MB».
2. `exportar_png.ps1` informa «exportadas 39». Revisar los PNG: texto sin desbordes, imágenes sin deformar, numeración
   correlativa y logos visibles.
3. Al importar a Canva, comprobar el número de páginas y que el texto siga siendo editable (Arial).
