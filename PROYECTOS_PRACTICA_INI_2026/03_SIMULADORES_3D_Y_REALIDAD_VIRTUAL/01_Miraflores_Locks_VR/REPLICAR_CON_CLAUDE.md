# Replicar o continuar Miraflores Locks VR con Claude Code

## Contexto mínimo
Simulador 3D de las esclusas de Miraflores en three.js. Se distribuye como un único HTML autocontenido para PC (Edge o
Chrome) y, desde la 1.8, también para Meta Quest 3:
- **Realidad virtual:** WebXR dentro del mismo HTML.
- **Instalación en el visor:** un APK propio sirve el HTML en `http://127.0.0.1:18730` desde el visor y lo abre en
  Quest Browser.

El código está en `FUENTE\CODIGO_FUENTE`. La VR está en `src\xr\` (`vr.js`, `panel.js` y `dispositivo.js`) y se
engancha en `src\main.js`, el renderizador y el jugador. El APK está en `FUENTE\QUEST\apk_fuente`.

## Requisitos del equipo
- **Sistema y navegador:** Windows 10 u 11, con Edge o Chrome para jugar y para las pruebas automáticas (CDP sin
  ventana).
- **Node.js 18 o superior:** en este PC, 26.4. Las dependencias se instalan con `npm install` (three 0.170.0 y esbuild
  0.24.0). La red corporativa inspecciona TLS: si npm falla por certificados, usa
  `set NODE_OPTIONS=--use-system-ca`.
- **Python 3.12:** con `py`. Para el APK hace falta Pillow. Ejecuta los scripts con `py -I`. Con `-I`, Python ignora
  `PYTHONIOENCODING`, por eso los scripts llaman a `sys.stdout.reconfigure(encoding="utf-8")`.
- **APK:** Unity 6000.3.7f1 con el módulo Android. `construir_apk.py` usa el SDK (build-tools 36, android-34) y el
  OpenJDK que trae Unity en `C:\Program Files\Unity\Hub\Editor\6000.3.7f1\Editor\Data\PlaybackEngines\AndroidPlayer`.
  No se usa Gradle ni Android Studio.
- **adb:** el de SideQuest
  (`%LOCALAPPDATA%\Programs\SideQuest\resources\app.asar.unpacked\build\platform-tools\adb.exe`) o Android Platform
  Tools.
- **Visor:** Meta Quest 3 con el modo desarrollador activo.
- **Clave de firma:** `miraflores_vr.jks` y `clave.txt`. **No está en esta copia.** El original está en
  `D:\ClaudeTemp\MirafloresVR\trabajo\QUEST\apk_fuente\firma\`. Si `construir_apk.py` no encuentra la carpeta `firma\`,
  crea una clave NUEVA. El APK sale firmado, pero no actualiza la app ya instalada.
- **Limitaciones de este PC:**
  - **Disco C: casi lleno:** trabaja en D: (por ejemplo, `D:\ClaudeTemp\...`) y apunta TEMP y TMP a D: si una prueba
    crea perfiles de navegador.
  - **GPU Quadro RTX 4000 de 8 GB, compartida:** ejecuta las pruebas de navegador **de una en una**; con varias
    instancias se pierde el contexto WebGL.
  - **Procesos que quedan vivos:** `TaskStop` no mata los procesos hijos de una prueba. Los node o msedge sobrantes
    (perfil `ml-cdp-`) se cierran a mano.

## Pasos para reconstruir, ejecutar y probar
1. Arma una carpeta de trabajo con la misma disposición que el original. Los instaladores esperan
   `<raíz>\CODIGO_FUENTE`, `<raíz>\JUEGO` y `<raíz>\QUEST\apk_fuente`.
   ```powershell
   $R = 'D:\ClaudeTemp\MirafloresVR_rearmado'
   robocopy "<esta carpeta>\FUENTE" $R /E
   robocopy "<esta carpeta>\ENTREGABLE\JUEGO" "$R\JUEGO" /E
   robocopy 'D:\ClaudeTemp\MirafloresVR\trabajo\QUEST\apk_fuente\firma' "$R\QUEST\apk_fuente\firma" /E   # solo si vas a firmar
   ```
2. Compila el juego. El resultado es `CODIGO_FUENTE\MIRAFLORES_LOCKS.html`:
   ```powershell
   cd $R\CODIGO_FUENTE
   npm install
   node herramientas/construir.mjs           # --legible genera una versión sin minificar
   ```
   `construir.mjs` llama a `sincronizar_v16.mjs`, que copia los GLB de `..\MODELOS_EXPORTADOS` a `recursos\v16`. Los
   GLB que comparten texturas con `pe3_replica.glb` se copian sin esas imágenes, y el juego las vuelve a enlazar al
   cargar.
3. Ejecuta las pruebas (desde `CODIGO_FUENTE`, una por una):
   ```powershell
   node pruebas/prueba_e2e.mjs                                   # funcional completa
   node pruebas/prueba_v16.mjs MIRAFLORES_LOCKS.html             # puertas, nicho PC-4 y túnel (25)
   node pruebas/prueba_galerias.mjs MIRAFLORES_LOCKS.html        # galerías (20)
   node pruebas/prueba_pe3_replica.mjs MIRAFLORES_LOCKS.html     # túnel PE-3 (18)
   node pruebas/prueba_vr_emulada.mjs MIRAFLORES_LOCKS.html      # VR con WebXR emulado (46); capturas en pruebas\capturas_vr
   ```
4. Genera el APK e instálalo en el visor, conectado por USB:
   ```powershell
   cd $R\QUEST
   .\INSTALAR_EN_QUEST.bat -Reconstruir
   ```
   Este paso compila el juego, lo copia a `JUEGO\`, sube `versionCode` en `apk_fuente\version.json`, firma el APK con
   la clave de `firma\`, ejecuta `adb install -r` (conserva los datos) y abre el juego. Sin `-Reconstruir`, solo
   instala el APK que ya está en la carpeta. Para solo construir: `py -I QUEST\apk_fuente\construir_apk.py`.
5. Para revisar el visor de forma remota:
   - Activa el reenvío de puertos: `adb forward tcp:9230 localabstract:chrome_devtools_remote`.
   - Consulta el estado: `node FUENTE\herramientas_quest\quest_cdp.mjs 9230 estado`. El script también acepta
     `consola 20`, `eval <expresión>` y `captura <archivo>`.

## Prompt sugerido
```
Trabaja en el simulador «Miraflores Locks» versión 1.8 VR. La copia está en <ruta de esta carpeta>; lee primero
README.md y REPLICAR_CON_CLAUDE.md. Arma una carpeta de trabajo en D: con la disposición CODIGO_FUENTE / JUEGO /
QUEST\apk_fuente (como explica REPLICAR), haz npm install y compila con «node herramientas/construir.mjs». Antes de
cambiar nada, ejecuta las pruebas de PC y la de VR emulada una por una y confirma que pasan. Mantén el juego en PC sin
regresiones, no bajes la calidad gráfica, no uses el botón Meta ni botones reservados del sistema y no declares una
prueba como superada sin ejecutarla. Para el APK usa la MISMA firma (D:\ClaudeTemp\MirafloresVR\trabajo\QUEST\
apk_fuente\firma); si no está, avísame antes de crear otra. Respóndeme en español.
Lo que quiero cambiar: <describir aquí>.
```

## Decisiones de diseño
- **La cabeza solo la mueve el visor (6 grados de libertad).** La locomoción artificial mueve y gira un «rig», el
  grupo padre de la cámara XR. three.js aplica la pose XR relativa a `camera.parent.matrixWorld`.
- **Cámara lógica:** `app.camera` copia la pose real de la cabeza después de cada render. Así siguen funcionando el
  audio, las puertas, el minimapa y el LOD. El cuerpo sigue a la cabeza con colisiones (`Player.empujar`) y el rig se
  realinea.
- **Render en XR:**
  - se omite el EffectComposer (el mapeo tonal va en los shaders);
  - en el Quest se desactiva el buffer de profundidad logarítmico (`ES_QUEST`);
  - hay un perfil gráfico propio «quest», con foveación fija y elección de la frecuencia de refresco.
- **Mandos (mapeo xr-standard):**
  - `buttons[0]` es el gatillo, `[1]` el agarre, `[3]` la pulsación del stick, `[4]` X o A y `[5]` Y o B.
  - El menú izquierdo `[7]` queda reservado: no se usan el botón Meta ni los botones del sistema.
  - La vibración usa `hapticActuators[0].pulse`.
- **Comodidad:** giro por pasos por defecto, viñeta y modo sentado o de pie, según las guías de Meta. Meta desaconseja
  los menús anclados a la mano, pero el usuario lo pidió expresamente. Por eso el menú se suaviza y siempre mira a la
  cabeza.
- **Distribución:**
  - Se descartó la PWA de Meta (Bubblewrap), porque exige un sitio HTTPS público con `assetlinks.json`: no funciona sin
    conexión y publicaría el proyecto.
  - Se eligió un APK con un servicio en primer plano que sirve el juego en `127.0.0.1:18730`. localhost cuenta como
    origen seguro para WebXR, y el origen fijo conserva los ajustes en localStorage.
  - El APK abre Quest Browser con el intent `com.oculus.vrshell/.MainActivity`, `-d systemux://browser -e uri <URL>`.
- **Detección del visor:** Quest Browser indica en el agente de usuario «Quest 2», «Quest Pro» o «Quest 3» (el 3S
  también dice «Quest 3»). Si no lo indica, se deduce de la GPU: Adreno 740 es Quest 3 o 3S; Adreno 650, Quest 2 o Pro.

## Lecciones aprendidas y errores a evitar
- **javac contra `android.jar`:** las lambdas fallan con «Unable to find method metafactory». Usa clases anónimas.
- **Emulador de WebXR:** el `makeXRCompatible` nativo lanzaba InvalidStateError; el emulador lo reemplaza siempre.
- **Punto de partida de la prueba VR:** las pruebas de caminar y de la habitación fallaban porque la caseta del PE-3
  bloqueaba el paso. Ahora la prueba empieza junto al muro abierto, en (47, 19,5, −120) con yaw 0.
- **Copia de partida de la 1.8:** la carpeta `MIRAFLORES_LOCKS_V1_6_FASES` y el zip V1.7 eran idénticos. Los cambios
  del túnel PE-3 del 30/11 estaban sin commit, y `package.json` aún decía 1.6.0. Antes de modificar, compara las
  copias y respalda.
- **Instrucciones del usuario para este proyecto:**
  - no reducir la calidad gráfica ni la resolución;
  - no declarar pruebas superadas sin ejecutarlas;
  - lo inspirado en instalaciones reales restringidas debe quedar ficticio y no operativo;
  - cada versión conserva la anterior intacta.
- **ADB:** el visor solo queda autorizado si se marcó «Permitir siempre». Si `adb devices` dice «unauthorized», hay que
  ponerse el visor y aceptar. En PowerShell 5.1, adb escribe en stderr; `instalar_quest.ps1` ya lo maneja.
- **Pendiente de validar en el visor:** rendimiento (sin multiview, unas 500 llamadas de dibujo por ojo), tiempo de
  carga y memoria.

## Cómo verificar que quedó bien
1. **Compilación:** `node herramientas/construir.mjs` termina sin errores y genera un HTML de unos 40 MB.
2. **Pruebas:** las cinco del paso 3 terminan sin fallas (PC 99/99 y VR emulada 46/46). Revisa las capturas de
   `pruebas\capturas_vr\`: imagen estéreo, menú en la mano, rayos, modelos de los controles, HUD, túnel y recorrido.
3. **Instalación:** `INSTALAR_EN_QUEST.bat` muestra «Success». `adb logcat -d -s MirafloresVR` muestra que el
   servidor arrancó, y en el visor aparece el menú del juego con la opción «Realidad virtual».
4. **Juego en la PC:** abrir `JUEGO\MIRAFLORES_LOCKS.html` con doble clic sigue funcionando igual que la 1.7.
