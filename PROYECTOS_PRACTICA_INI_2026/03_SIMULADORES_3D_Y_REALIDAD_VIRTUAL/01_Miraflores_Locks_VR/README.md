# Miraflores Locks VR (versión 1.8 para Meta Quest)

## Qué es
Simulador interactivo 3D de las esclusas de Miraflores (Canal de Panamá), hecho con three.js. Es un único archivo HTML
autocontenido (40,7 MB, con modelos GLB, texturas y sonidos dentro) que se abre con doble clic en Edge o Chrome, sin
servidor ni internet. Incluye recorrido guiado, exploración a pie, vista aérea, tránsito de buques con simulación
autónoma, compuertas con enclavamientos, el túnel PE-3 (réplica del Tour 360) y el nicho PC-4.

La versión 1.8 agrega **realidad virtual inmersiva con WebXR para Meta Quest 3**, sin cambiar de motor. También
agrega un **APK** que lleva el juego dentro: lo sirve en `127.0.0.1:18730` dentro del propio visor y lo abre en Quest
Browser. No necesita PC ni internet. En la PC el juego funciona igual que antes.

## Autores y fechas
- **Juego original (hasta la 1.7):** Saúl Barría. Según la presentación final de la práctica, el túnel PE-3 replicado
  del Tour 360 fue trabajo en conjunto. La réplica del túnel PE-3 se integró al juego el 30/11/2026.
- **Adaptación a realidad virtual (1.8):** 10 y 11/12/2026, con Claude Code en el PC del FabLab. Se instaló y abrió en
  el Quest 3 el 11/12/2026. No consta cuál de los practicantes la pidió.

## Versión incluida
- **1.8.0 VR.** `package.json` 1.8.0; APK con versionName 1.8.0, versionCode 3 y paquete `com.mirafloreslocks.vr`.
- **Ruta original en el PC:** `D:\ClaudeTemp\MirafloresVR\trabajo\`. Es una copia de trabajo; el código está en la rama
  git `vr-quest` de `CODIGO_FUENTE`.

## Estructura de la carpeta
```
ENTREGABLE\
  JUEGO\   MIRAFLORES_LOCKS.html (juego para PC y para el visor) + INICIAR_MIRAFLORES_LOCKS.bat
  QUEST\   MirafloresLocksVR.apk (+ .idsig), INSTALAR_EN_QUEST.bat, instalar_quest.ps1
FUENTE\
  CODIGO_FUENTE\       código three.js (src\, incluido src\xr\ de la VR), herramientas\construir.mjs, pruebas\,
                       recursos\, documentación y CAMBIOS/LEEME de las versiones anteriores (v1.5 a v1.6)
  MODELOS_EXPORTADOS\  GLB del túnel PE-3, del nicho PC-4 y del actuador (la compilación los toma de aquí)
  QUEST\               apk_fuente\ (Lanzador.java, Servidor.java, AndroidManifest.xml, construir_apk.py, version.json)
                       e instaladores, en la misma disposición que el original
  herramientas_quest\  quest_cdp.mjs (inspección de Quest Browser por USB) y medir_grupos.mjs
DOCUMENTACION\
  CAMBIOS_PE3_TUNEL_EN_JUEGO.md, CAPTURAS_PE3_REPLICA\ (láminas y resultados del túnel),
  registros_pruebas\ (pruebas_pc.log y prueba_e2e.log de la 1.8)
```
Las capturas de la VR emulada están en `FUENTE\CODIGO_FUENTE\pruebas\capturas_vr\`.

## Cómo abrir o usar
**En la PC:** doble clic en `ENTREGABLE\JUEGO\INICIAR_MIRAFLORES_LOCKS.bat`, o abrir el HTML en Edge o Chrome. Se
necesita una GPU con WebGL 2.
- **Teclado y ratón:** WASD para moverse, Shift para correr, Espacio para saltar y el ratón para mirar.
- **Cámaras y vistas:** C cambia de cámara, F activa la cámara libre, V la vista aérea y M el mapa.
- **Acciones:** E interactúa (puertas, ascensor, fichas), G opera las compuertas, R vuelve al punto seguro y Esc abre
  el menú.

**En el Meta Quest 3:**
1. **Instalar:** el visor necesita el modo desarrollador. Conéctalo por USB y ejecuta
   `ENTREGABLE\QUEST\INSTALAR_EN_QUEST.bat`. En el visor, acepta «Permitir depuración USB» y marca «Permitir siempre».
2. **Abrir:** en el visor, ve a Biblioteca > Fuentes desconocidas > «Miraflores Locks VR». Espera la carga y elige
   «Realidad virtual».
3. **Controles en el visor:**
   - **Stick izquierdo:** adelante y atrás para caminar; a los lados para girar. Al pulsarlo, corres.
   - **Stick derecho:** desplazamiento lateral.
   - **Gatillo:** selecciona y abre puertas.
   - **X:** abre y cierra el menú en la mano izquierda; se apunta y se pulsa con la otra mano.
   - **B o Y:** vuelve atrás o detiene el recorrido guiado.
   - **Comodidad (en el menú):** giro por pasos o continuo, viñeta, sentado o de pie y el otro esquema de controles.

## Manual
No hay un manual de usuario formal (PDF). Las instrucciones de uso en la PC están en
`FUENTE\CODIGO_FUENTE\LEEME_v1.6.txt` y los controles de la VR están en esta página.

## Tecnologías y librerías
- **Juego:** three.js 0.170.0 y esbuild 0.24.0 (genera el HTML único), con Node.js (probado con 26.4).
- **Realidad virtual:** WebXR.
- **APK:** Java sin Gradle (javac, d8, aapt2, zipalign y apksigner del SDK y JDK que trae Unity 6000.3.7f1). Los
  iconos se generan con Python 3.12 y Pillow.
- **Instalación en el visor:** adb (el de SideQuest o Android Platform Tools).
- **Pruebas:** Edge o Chrome sin ventana controlados por CDP; la VR se prueba con WebXR emulado
  (`pruebas\xr_emulado.js`).
- **Modelos:** Blender 5.0. Los `.blend` son de la v1.6 y no se incluyen aquí.

## Archivos no incluidos
| Original | Motivo |
|---|---|
| `D:\ClaudeTemp\MirafloresVR\trabajo\QUEST\apk_fuente\firma\` (`miraflores_vr.jks` y `clave.txt`) | **Secreto** (clave de firma del APK). Sin ella no se puede actualizar la app instalada en el visor: con otra firma habría que desinstalarla y perder sus datos. |
| `...\trabajo\CODIGO_FUENTE\.git` (230 MB) | Regla: no se copian carpetas `.git`. |
| `...\trabajo\CODIGO_FUENTE\node_modules` (39 MB) | Se regenera con `npm install`. |
| `...\trabajo\CODIGO_FUENTE\MIRAFLORES_LOCKS.html` | Duplicado del juego compilado. Es idéntico al de `ENTREGABLE\JUEGO` y se regenera al compilar. |
| `...\trabajo\QUEST\apk_fuente\obra\` (123 MB) | Intermedios de la compilación del APK; `construir_apk.py` los recrea. |
| `D:\ClaudeTemp\MirafloresVR\respaldo_MIRAFLORES_LOCKS_V1.7_original.zip` (332 MB) y `html_original_30nov.html` | Respaldo de la versión anterior. |
| `C:\Users\FABLAB\Downloads\Presentación viernes\Saul\PARA PRESENTACION - Saúl Barria\MIRAFLORES_LOCKS_V1_6_FASES` (+ `MIRAFLORES_LOCKS_V1.7.zip`) | **Versión anterior 1.7** (original de Saúl, sin VR). |
| `C:\Users\FABLAB\Music\MIRAFLORES LOCKS\` | **Versiones anteriores:** v1.5, v1.6, V5.0, `MIRAFLORES_LOCKS_V1_6_FASES` y fases PE-3 en Blender. Aquí están los `.blend`, TEXTURAS y SONIDOS originales. |

## Archivos solo en la copia local (>100 MB)
Ninguno. El archivo más grande es el APK, de 42,7 MB.

## Estado y pendientes
- **Instalado en el Quest 3** el 11/12/2026 y abierto en el visor.
- **Prueba física no hecha:** el usuario pidió «solo ponlo y listo», así que en el visor no se midieron el
  rendimiento ni la consola. La fluidez y la comodidad quedan por confirmar jugando.
- **Pruebas automáticas:**
  - Modo PC: 99/99 (`prueba_v16` 25, galerías 20, túnel PE-3 18 y prueba funcional completa).
  - VR con WebXR emulado: 46/46 (`pruebas\prueba_vr_emulada.mjs`).
- **Riesgos conocidos en el visor:**
  - unas 500 llamadas de dibujo por ojo, porque no hay multiview;
  - tiempo de carga y memoria (HTML de 40 MB);
  - para entrar en VR hay que tocar la opción «Realidad virtual» de la página.
- **Sin registro de cambios propio:** no se escribió un `CAMBIOS_V1_8_VR.md`. Los cambios de la 1.8 están resumidos
  en `REPLICAR_CON_CLAUDE.md`.
