# Replicar o continuar el Simulador del Pasamanos de Pedro Miguel con Claude Code

## Contexto mínimo
Simulador 3D del pasamanos retráctil de la pasarela sobre las compuertas Miter de Pedro Miguel. Uso interno ACP. La
entrega es un HTML único (`PASAMANOS_PEDRO_MIGUEL.html`) y un APK para Meta Quest.

La 5.8.4 **no se compila desde React**. Parte del HTML original 5.1.2, que ya trae compilados React, three.js, el
modelo CAD, los datos y las fotos (`FUENTE\fuente\base\PASAMANOS_BASE_5.1.2.html`, SHA-256 `38621356…`, que no se
modifica). Sobre esa base se aplican:
1. parches exactos al script de la app (`parches\`; cada uno debe coincidir exactamente una vez);
2. extensiones legibles en `extensiones\pm-*.js` y `pm.css`, que usan los enganches de los parches y la API interna
   `window.__sim`;
3. recursos incrustados: catálogo, plano PDF, pdf.js, vínculos pieza → plano, escalera del CAD y referencias.

El código React y el pipeline CAD (Inventor → Blender → GLB) que produjeron esa base están en
`FUENTE\app_base_5.1.2_react_y_pipeline_cad\`. Solo hacen falta para cambiar el núcleo 3D.

## Requisitos del equipo
- **Node.js 18 o superior:** en este PC, 26.4. El proxy corporativo inspecciona TLS: si Node lo necesita, usa
  `NODE_OPTIONS=--use-system-ca`. Para git se usa schannel.
- **Navegador:** Chrome o Edge, para las pruebas (se abren sin ventana por CDP). No se necesita internet.
- **Vínculos del plano:** Python 3 (`py`) con PyMuPDF (`fitz`) y Pillow. En este PC ya están para el usuario; con
  `py -I` no se ven los paquetes del usuario.
- **Grabación:** ffmpeg (en `PATH` o en `PM_FFMPEG`) y Python con Pillow (`PM_PYTHON`). En este PC, ffmpeg viene de
  imageio_ffmpeg, en las site-packages de Python 3.12.
- **APK:**
  - JDK 17 y SDK de Android portables en una carpeta que contenga `jdk-17*` y `sdk\`. En este PC están en
    `D:\project_pasamanos\tools\android`.
  - La clave `pasamanos_quest.jks` + `.pass`, que **no se incluye** y está en esa misma carpeta original. Siempre la
    misma clave: con otra, el visor no actualiza la app.
- **Conversión del CAD de la escalera** (solo si cambia el ensamblaje): FreeCAD 1.1.3 portable
  (`D:\project_pasamanos\tools\FreeCAD_1.1.3-Windows-x86_64-py311`, no se copia) y el complemento InventorLoader
  (incluido en `FUENTE\herramientas_externas`). Autodesk Inventor no está instalado en la estación.
- **Disco C: casi lleno:** ejecuta la construcción y las pruebas con `TEMP` y `TMP` en D:, por ejemplo
  `D:\PMPM_trabajo\tmp\t`, porque Chrome crea perfiles en `%TEMP%`. El 20/10 C: llegó a 0 bytes y una copia del APK
  se truncó. Mira el espacio libre antes de copiar a C:.

## Pasos para reconstruir, ejecutar y probar
Los scripts esperan la disposición de la entrega original: una carpeta raíz con `fuente\` y, junto a ella, el HTML,
`Documentacion\` y `Capturas\`. Arma una carpeta de trabajo así:
```powershell
$R = 'D:\PMPM_trabajo\rearmado'
robocopy "<esta carpeta>\FUENTE\fuente" "$R\fuente" /E
robocopy "<esta carpeta>\DOCUMENTACION\Documentacion" "$R\Documentacion" /E
robocopy "<esta carpeta>\DOCUMENTACION\Capturas" "$R\Capturas" /E
robocopy "<esta carpeta>\ENTREGABLE" $R INICIAR_PASAMANOS_PEDRO_MIGUEL.bat INSTALAR_EN_QUEST.bat LEEME.txt
robocopy "<esta carpeta>\ENTREGABLE\platform-tools" "$R\platform-tools" /E
cd "$R\fuente"
$env:TEMP = 'D:\PMPM_trabajo\tmp\t'; $env:TMP = $env:TEMP
```
Luego, desde `fuente\`:
```powershell
# (opcional) regenerar los vínculos del plano y las hojas de verificación
py -I plano\extraer_vinculos.py "plano\5184-0002-M-(0001-0014).pdf" catalogo\catalogo_piezas.json plano\vinculos_plano.json
py -I plano\hojas_verificacion.py "plano\5184-0002-M-(0001-0014).pdf" plano\vinculos_plano.json ..\Documentacion\VERIFICACION_PLANO

node herramientas\construir.mjs          # genera ..\PASAMANOS_PEDRO_MIGUEL.html (unos 171 MB)
node pruebas\ejecutar_todas.mjs          # batería completa → ..\Documentacion\RESULTADOS_PRUEBAS.txt
node pruebas\capturas.mjs                # capturas → ..\Capturas
node pruebas\grabar_secuencia.mjs        # grabación de un tránsito

# APK (misma clave), prueba del APK y manifiesto
powershell -ExecutionPolicy Bypass -File android\construir_apk.ps1 -Herramientas D:\project_pasamanos\tools\android -KeyDir D:\project_pasamanos\tools\android
node pruebas\apk_e2e.mjs D:\project_pasamanos\tools\android
node herramientas\manifiesto.mjs         # ..\MANIFIESTO.json
```
Para instalar el APK, conecta el visor y ejecuta `INSTALAR_EN_QUEST.bat`, que usa el `platform-tools\adb.exe` incluido.

Para cambiar el núcleo React, en `FUENTE\app_base_5.1.2_react_y_pipeline_cad`:
- lee su `README.md`;
- recompila con `run_pipeline.ps1 -SkipCad -SkipBlender` o con `npm install` y `npm run build` en `06_web`;
- genera el HTML único con `node tools/build_single_html.mjs 06_web/dist <salida.html> --videos-dentro`.

La compilación necesita los modelos y datos de `06_web\public\models` y `public\data`. No se copiaron porque son
pesados y generados. Se regeneran con el pipeline completo, que requiere el CAD original de
`D:\project_pasamanos\00_original`, o se toman del original `D:\PASAMANOS_FINAL\NUEVA VERSIÓN\fuente\06_web\public`.

Después habría que actualizar `fuente\base` y revisar que los parches sigan coincidiendo. Es un cambio delicado, porque
los parches dependen del bundle exacto.

## Prompt sugerido
```
Trabaja en el «Simulador del pasamanos de Pedro Miguel» versión 5.8.4 (uso interno ACP). La copia está en <ruta de
esta carpeta>; lee README.md, REPLICAR_CON_CLAUDE.md y FUENTE\fuente\LEEME_FUENTE.txt. Arma la carpeta de trabajo en
D: como dice REPLICAR (fuente\ junto a Documentacion\ y Capturas\), pon TEMP y TMP en D: (C: está casi lleno), compila
con «node herramientas\construir.mjs» y ejecuta «node pruebas\ejecutar_todas.mjs» antes de tocar nada. La entrega debe
seguir siendo un HTML único que abre con doble clic (file://) en Edge o Chrome, sin internet, todo en español y sin
leyendas de IA en la interfaz. Si pido una corrección visible, entrégala implementada y verificable (no solo una
pregunta) y explica qué piezas cambian y cuánto. Para el APK usa la clave original
(D:\project_pasamanos\tools\android); nunca muestres su contraseña. Respóndeme en español.
Lo que quiero cambiar: <describir aquí>.
```

## Decisiones de diseño
- **HTML único y reproducible:** la base 5.1.2 no se toca. Todo se agrega con parches verificados (deben coincidir
  exactamente una vez) y extensiones legibles. El resultado no depende de archivos externos: el plano PDF, pdf.js, las
  fotos y los videos van incrustados.
- **Worker de pdf.js clásico (5.8.4):** `file://` no admite workers de módulo. Por eso las pruebas ya no usan
  `--allow-file-access-from-files`.
- **App del visor:** un servidor local en `127.0.0.1:8765` dentro del APK abre el navegador del visor
  (`com.oculus.browser`). El HTML se guarda sin comprimir en `assets/site/index.html`, para servirlo en flujo y por
  rangos (videos).
- **Modelo sin Inventor:** la geometría sale de la caché OGS de cada `.iam` y las ocurrencias de UFRxDoc (ver
  `tools\inv_ole.py` y `tools\ogs_extract.py` del código base). Las restricciones de Inventor no se pudieron
  decodificar. La cinemática se dedujo de los taladros y de la geometría y está marcada como PROPUESTA.
- **Escalera (Inventor 2013, sin caché OGS):** se lee pieza a pieza con FreeCAD e InventorLoader en `freecadcmd`.
  - Hay que anular `writeThumbnail` y `chooseImportStrategy` y forzar `setStrategy(2)`.
  - El B-rep ACIS se pasa a STEP con Acis2Step, corrigiendo con una expresión regular
    `) B_SPLINE_CURVE_WITH_KNOTS('',.F.,` → `) B_SPLINE_CURVE_WITH_KNOTS(`. Sin esa corrección, OCC da «Access
    violation».
  - La estrategia SAT nativa pierde un 40 % de las caras.
  - Las posiciones salen del segmento AmRx, nodos 232792BC, en centímetros.

  Detalle completo en `fuente\herramientas\escalera_cad\LEEME.txt`.
- **Una sola experiencia por modo:** el modo «pasamanos» muestra solo las hojas MG 57 y MG 56; el modo «esclusas»
  muestra las 24 hojas. Hay un solo tránsito a la vez, que es una regla del simulador y no de la operación real.
- **Organización:** sin leyendas de «apoyo de IA» en la interfaz, por regla de la organización.

## Lecciones aprendidas y errores a evitar
- Si el usuario pide una corrección visible, entrégala corregida y verificable en el HTML. Dejarla igual con una
  pregunta de diseño no sirve: en la esquina de los barandales, el usuario respondió «no hiciste nada». Después explica
  qué piezas cambian y cuánto.
- El usuario prefiere entregas rápidas: no rehagas capturas ni documentación salvo que lo pida.
- En react-three-fiber, una excepción dentro de `useFrame` mata el bucle XR para siempre.
- La física y los rayos deben usar la geometría base (`lod.baseOf`), porque el LOD cambia `mesh.geometry`.
- La carpeta del usuario puede tener material de corrección: imágenes y CAD dentro de `C:\PASAMANOS_PEDRO_MIGUEL`. No
  la borres al copiar.
- Verifica siempre la entrega con `MANIFIESTO.json`, con tamaño y SHA-256 de cada archivo.
- No ejecutes a la vez un servidor de inspección y la batería de pruebas: chocan los puertos y la GPU.
- La 5.4 se instaló como otra app («Simulador Pasamanos 5.4»). Las demás versiones (5.1.2 a 5.8.x) comparten paquete
  y firma, así que se actualizan encima.

## Cómo verificar que quedó bien
1. **Compilación:** `node herramientas\construir.mjs` termina sin errores. El HTML abre con doble clic en Edge y el
   botón «Ver en plano» lleva el plano a la pieza, sin quedarse en «Cargando».
2. **Pruebas:** `node pruebas\ejecutar_todas.mjs` termina con «TOTAL: todas las pruebas correctas». Como referencia
   (5.8.2):
   - pasamanos 24/24, plano 18/18, tránsitos 39/39;
   - física 27/27, regresión 45/45, piezas y líneas 19/19;
   - tutorial completo y menú de las gafas correcto.
3. **APK:** `apk_e2e.mjs` da 15/15, y el certificado del APK es `e100fbb1…`, el mismo de las versiones anteriores.
4. **Manifiesto:** `MANIFIESTO.json` coincide con los archivos entregados.
