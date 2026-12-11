# Simulador del Pasamanos de Pedro Miguel (versión 5.8.4)

## Qué es
Simulador 3D del pasamanos (barandal retráctil) de la pasarela que va sobre las compuertas Miter de las esclusas de
Pedro Miguel. El modelo se hizo con este flujo: CAD de Autodesk Inventor → Blender → GLB → web. Uso interno ACP.

Es un único archivo HTML (171 MB) que se abre con doble clic en Edge o Chrome, sin instalación, servidor ni internet.
Contiene:
- **El mecanismo de la hoja MG 57:** subir y bajar el pasamanos, la escalera del CAD con su cinemática, desarme por
  niveles y fichas de las piezas.
- **El plano 5184-0002 con visor propio:** el botón «Ver en plano» lleva cada pieza a su llamada en el plano.
- **«Ver esclusas completas»:** las 24 hojas, con barcos y tránsitos guiados.
- **Recorrido a pie con colisiones,** tutorial y galería de fotos y videos de referencia.
- **Realidad virtual:** desde la PC, con Quest Link o Air Link. También hay un APK para Meta Quest que sirve el
  simulador en `127.0.0.1:8765` dentro del visor y lo abre en su navegador.

## Autores y fechas
- **Autores:** según la presentación final de la práctica, es un trabajo **en conjunto** de Julián Fumarola, Saúl
  Barría y Kelly Reyes. Los commits del código base son de la cuenta git de Julián Fumarola. Lo hecho por cada uno no
  se puede confirmar.
- **Fechas:**
  - pipeline v1: 28 y 29/09/2026;
  - v2 y FINAL2: 29/09 y 02/10;
  - 4.0: 05/10;
  - 5.0: 06/10;
  - 5.1.2: 14/10;
  - 5.2 a 5.8.3: 15 a 23/10;
  - **5.8.4: 23/10/2026**. La guía PDF de descarga y uso es del 26/10/2026.

## Versión incluida
- **5.8.4 del 23/10/2026.** El APK es la 5.8.4 (código 22) del paquete `local.pasamanos.simulador`. El HTML y el APK
  coinciden con el SHA-256 de `MANIFIESTO.json`.
- **Ruta original:** `D:\Pasamanos versión 7\`. «versión 7» es solo el nombre de la carpeta; su contenido es la 5.8.4.
- **Es la última versión:** el 11/12/2026 se buscó en todo C: y D: y no hay ninguna versión más nueva.

## Estructura de la carpeta
```
MANUAL\
  FUNCIONES_SIMULADOR_PASAMANOS_5.8.4.pdf   funciones del simulador, 21 páginas
  guía pasamanos.pdf                        guía ilustrada de descarga y uso, 12 páginas
ENTREGABLE\
  PASAMANOS_PEDRO_MIGUEL.html    simulador completo en un solo archivo
  PASAMANOS_PEDRO_MIGUEL.apk     app para Meta Quest (5.8.4)
  INICIAR_PASAMANOS_PEDRO_MIGUEL.bat, INSTALAR_EN_QUEST.bat, platform-tools\ (adb oficial)
  LEEME.txt (instrucciones originales), MANIFIESTO.json (tamaño y SHA-256 de cada archivo de la entrega original)
FUENTE\
  fuente\                                5.8.4: base 5.1.2 + parches + extensiones + recursos + pruebas
                                         (ver fuente\LEEME_FUENTE.txt)
  app_base_5.1.2_react_y_pipeline_cad\   código de la app React/three.js que produjo la base, con el pipeline
                                         Inventor → Blender → GLB (tools\, 04_blender\, 03_metadata\, 06_web\src, 07_tests)
  herramientas_externas\InventorLoader\  complemento de FreeCAD que se usó para convertir el CAD de la escalera
DOCUMENTACION\
  Documentacion\   cambios, pruebas y limitaciones, resultados de pruebas (PC y APK), fuentes consultadas,
                   relación plano-modelo, verificación del plano y esquema de compuertas
  Capturas\        66 capturas de los estados importantes y video de un tránsito (mp4)
```
`MANIFIESTO.json` usa las rutas de la entrega original: el HTML, el APK, `fuente\`, `Documentacion\` y `Capturas\`
estaban en la misma carpeta.

## Cómo abrir o usar
- **En la PC:** doble clic en `ENTREGABLE\INICIAR_PASAMANOS_PEDRO_MIGUEL.bat`, o arrastrar el HTML a Edge o Chrome.
  Basta con el HTML, que se puede copiar solo. Requisitos: Windows 10 u 11 y una tarjeta gráfica con WebGL 2.
- **Ratón:**
  - arrastrar: girar la vista;
  - rueda: acercar o alejar;
  - botón derecho: desplazar la vista;
  - clic: seleccionar una pieza (con Ctrl + clic se agregan más).
- **Barra inferior:** Bajar o Subir pasamanos, Pausar, Vistas, Piezas, Desarmar o Armar, Ver en plano, Ver esclusas
  completas, Controles técnicos y Ayuda.
- **VR desde la PC:** con Quest Link o Air Link activos, pulsar el botón «VR» de la barra superior.
- **Meta Quest sin PC:** con el modo desarrollador activo y un cable USB-C de datos, ejecuta
  `ENTREGABLE\INSTALAR_EN_QUEST.bat` y acepta «Permitir depuración USB». En el visor, ve a Biblioteca > Fuentes
  desconocidas > «Simulador Pasamanos». En las gafas, el botón X abre el menú.
- **Más detalles:** `ENTREGABLE\LEEME.txt` y los dos PDF de `MANUAL\`.

## Manual
- `MANUAL\FUNCIONES_SIMULADOR_PASAMANOS_5.8.4.pdf`
- `MANUAL\guía pasamanos.pdf`

## Tecnologías y librerías
- **Base 5.1.2:** React y three.js, compilados con Vite.
- **5.2 a 5.8.4:** extensiones en JavaScript y CSS que se inyectan en el HTML base con parches verificados.
- **Plano:** pdf.js 6.3.289 (Apache-2.0).
- **Construcción y pruebas:** Node.js 18 o superior (probado con 26); pruebas con Chrome o Edge sin ventana por CDP.
- **App para el visor:** Android en Java, con JDK 17 y SDK de Android portables y adb.
- **Pipeline CAD:** Python, que lee la caché OGS y el OLE de Inventor sin tener Inventor instalado. Luego Blender 5.0,
  gltf-transform (meshopt), FreeCAD 1.1.3 con InventorLoader para la escalera, y PyMuPDF con Pillow para los vínculos
  del plano.

## Archivos no incluidos
| Original | Motivo |
|---|---|
| `D:\project_pasamanos\tools\android\pasamanos_quest.jks` y `pasamanos_quest.pass` | **Secreto:** clave de firma del APK. Hay que usar siempre la misma, o el visor no actualiza la app. Su certificado empieza por `e100fbb1…`. |
| `D:\Pasamanos versión 7\.git` (274 MB) y `.gitattributes` | Regla: no se copian carpetas `.git`. |
| `D:\Pasamanos versión 7\Final entrega\` | El HTML y el PDF son idénticos a los incluidos (se comprobó con `cmp`). |
| `D:\Pasamanos versión 7\fuente\indow.__pmVeto = function (accion, n) {p` | Archivo suelto creado por error el 26/10: es una copia de un fragmento de `pm-operacion.js`. No se usa. |
| `D:\Pasamanos versión 7\planos modelos 3D\` y `KIT_SIMULADOR_COMPONENTES_ESCLUSA.zip` (48 MB) | Proyecto aparte, la herramienta «Planos y modelos 3D», con su kit y skill para repetir el proceso en otros componentes de la esclusa. Lo copia otro agente. |
| `D:\Pasamanos versión 7\PA Sist. Intrusion.png` | No es del simulador: es un plano de un sistema de intrusión, usado como prueba de la herramienta de planos. |
| `D:\project_pasamanos\tools\android\jdk-17.0.20.1+1` y `sdk` (unos 890 MB con la descarga) | Herramientas externas grandes: JDK y SDK portables, necesarios solo para compilar el APK. |
| `D:\project_pasamanos\tools\FreeCAD_1.1.3-Windows-x86_64-py311` | FreeCAD portable completo (grande); solo hace falta para reconvertir la escalera. |
| `D:\project_pasamanos\tools\node` (97 MB) | Node portable. |
| `D:\project_pasamanos\00_original` (506 MB) y `01_inventor` (259 MB) | CAD original de Inventor (Saul.zip, raíz `PasamanoMoves Assem BP V5.iam`). Es la entrada del pipeline, pero no hace falta para la 5.8.4: el modelo ya viene en la base 5.1.2. Se omite por tamaño. |
| `C:\PASAMANOS_PEDRO_MIGUEL\Escalera` (696 MB) | CAD de Inventor de la escalera, entrada de `herramientas\escalera_cad`. Su resultado ya está en `fuente\recursos\escalera_cad.bin`. Se omite por tamaño. |
| `C:\PASAMANOS_PEDRO_MIGUEL\imágenesCorreción`, `NuevasCorreciones`, `Correciones2` y `CorrecionesEscaleraPistón` | Imágenes de correcciones pedidas por el usuario, ya aplicadas. |
| Carpetas `08_logs`, `node_modules`, `dist`, `public\models`, `public\data`, `public\referencias` y `07_tests\screens` del código base | Registros, dependencias y datos generados o pesados. Las referencias originales están en `fuente\recursos\referencias`. |
| **Versiones anteriores** | `C:\PASAMANOS_PEDRO_MIGUEL` (5.8.0); `D:\PMPM_trabajo` (copia de trabajo y respaldos de la 5.5.0 a la 5.8.3); `D:\PASAMANOS_FINAL\NUEVA VERSIÓN` (5.0 a 5.1.2) y `D:\PASAMANOS_FINAL\PASAMANOS_NUEVA_VERSION_5.1.2*`; `D:\PASAMANOS_FINAL` (4.0); `D:\project_pasamanos` (v1, v2 y FINAL2); `D:\project_pasamanos_backups`; `D:\PASAMANOS_FINAL.zip` (4,8 GB, respaldo de la 5.1.2, más de 2 GB). |

## Archivos solo en la copia local (>100 MB)
- `ENTREGABLE\PASAMANOS_PEDRO_MIGUEL.html` (171 MB)
- `ENTREGABLE\PASAMANOS_PEDRO_MIGUEL.apk` (171 MB)

## Estado y pendientes
- **Entregada:** la 5.8.4 se entregó el 23/10/2026.
- **Pruebas documentadas:** `DOCUMENTACION\Documentacion\RESULTADOS_PRUEBAS.txt` (21/10, versión 5.8.2) dice que
  todas las pruebas son correctas. La prueba del APK sobre el servidor local del PC dio 15/15 (5.8.2).
- **Cambios de la 5.8.3 y la 5.8.4:** fueron entregas rápidas. No se rehicieron ni las capturas ni el documento de
  cambios:
  - **5.8.3:** textura de oleaje en el agua; HTML 100 % autocontenido, con las referencias dentro.
  - **5.8.4:** el plano se quedaba en «Cargando» al abrir el HTML con doble clic. Ahora el worker de pdf.js es clásico,
    porque `file://` no admite workers de módulo.
- **Visor físico:** ninguna prueba documentada de la 5.8.x se hizo en un Meta Quest físico.
- **Pendiente de validar con diseño (estado «PROPUESTA»):**
  - la posición deducida del pistón;
  - los radios de manivela distintos (16,10 frente a 19,14 cm);
  - los contrapesos modelados como péndulo;
  - 32 interferencias registradas con el barandal a ras de piso;
  - el ajuste de los tubos de la esquina Miter (las piezas de diseño deben actualizarse).
