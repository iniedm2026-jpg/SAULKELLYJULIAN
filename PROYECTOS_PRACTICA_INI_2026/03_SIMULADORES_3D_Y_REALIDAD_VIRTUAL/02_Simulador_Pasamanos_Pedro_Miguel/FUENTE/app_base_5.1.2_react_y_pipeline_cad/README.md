# Simulador 3D del pasamanos — PasamanoMoves Assem BP V5

Pipeline automático **Autodesk Inventor (archivos originales) → Blender → GLB → simulador web interactivo**
del mecanismo de pasamanos retráctil de la pasarela sobre compuerta Miter.

> **Estado: PROPUESTA.** Los resultados cinemáticos se derivaron automáticamente de la geometría y los datos del
> proyecto. Deben ser revisados y validados por el rol competente antes de cualquier uso oficial. Este material es
> de uso interno de la ACP.

---

## 1. Cómo volver a ejecutar todo

Requisitos (ya presentes en esta estación): Windows 10, Python 3.12 (`py`), Blender 5.0, Node.js 26 / npm 11,
Google Chrome (solo para las pruebas automáticas). **No se requiere Autodesk Inventor ni privilegios de administrador.**

```powershell
cd C:\Users\FABLAB\Downloads\PASAMANOS\project_pasamanos     # (junction a D:\project_pasamanos)
powershell -ExecutionPolicy Bypass -File .\run_pipeline.ps1               # pipeline completo + servidor
powershell -ExecutionPolicy Bypass -File .\run_pipeline.ps1 -NoServer     # sin servidor
powershell -ExecutionPolicy Bypass -File .\run_pipeline.ps1 -SkipCad -SkipBlender   # solo recompilar la web
powershell -ExecutionPolicy Bypass -File .\run_pipeline.ps1 -SkipTests    # sin pruebas E2E
```

Etapas (cada una con *checkpoint* y log en `08_logs/`):

| # | Etapa | Script | Salida principal |
|---|-------|--------|------------------|
| 1 | Entorno | `tools/env_report.py` | `08_logs/environment_report.json` |
| 2 | Inventario y raíz | `tools/inspect_inventor.py` | `03_metadata/files_inventory.json`, `reference_graph.json` |
| 3 | Geometría original + árbol | `tools/export_inventor.py` | `02_cad_export/meshes/*.bin`, `03_metadata/assembly_tree.json`, `component_map.json` |
| 4 | Cinemática | `tools/analyze_kinematics.py` | `03_metadata/kinematics.json` |
| 5 | Blender | `04_blender/build_mechanism.py` | `PASAMANOS_MASTER.blend`, `PASAMANOS_SIMULATOR.blend`, `05_glb/pasamanos_simulator.glb`, `07_tests/*.json` |
| 5a | Restricciones | `tools/write_constraints.py` | `03_metadata/constraints.json` |
| 5b | Optimización GLB | `gltf-transform meshopt` | `05_glb/pasamanos_simulator.meshopt.glb` (19 MB) |
| 6–8 | Web | `06_web` (`npm run build`) | `06_web/dist/` |
| 8b | Pruebas E2E | `07_tests/web_e2e.mjs` | `07_tests/web_e2e_report.json`, `07_tests/screens/` |
| 9 | Servidor | `npm run dev -- --host 0.0.0.0` | URL en `08_logs/web_server.log` |

Ejecutar solo Blender: `blender --background --factory-startup --python 04_blender\build_mechanism.py`

Servidor web manual:
```powershell
cd 06_web
$env:NODE_OPTIONS='--use-system-ca'
npm run dev -- --host 0.0.0.0        # http://localhost:5173/
```

## 2. Estrategia de conversión CAD (por qué así)

Autodesk Inventor **no está instalado** (sin COM `Inventor.Application`, sin traductores STEP/OBJ). En lugar de
recrear piezas, el pipeline lee directamente los contenedores OLE2 de Inventor:

- **Geometría:** cada `.iam` guarda la teselación que Inventor muestra en pantalla (caché gráfica OGS,
  `CacheGraphics/OGSCache/OGS/DefaultScene`, bzip2). Se decodificó su formato y se extraen **las mallas y normales
  originales de Inventor**, con la transformación mundial de cada ocurrencia. No se modificó ninguna dimensión.
- **Jerarquía y nombres:** tabla de ocurrencias del flujo `UFRxDoc` (ID interno, archivo con verificación por GUID,
  número de pieza, descripción del proyectista) y del navegador (`AmBrowserSegment`).
- **Restricciones:** inventario (nombre y tipo) por ensamblaje. Los participantes y offsets de cada restricción están
  en nodos binarios no documentados (`AmDcSegment`) y no se pudieron decodificar sin la API de Inventor.
- Se probó también InventorLoader + FreeCAD (portable en `tools/`): su lector falla con un error nativo en este
  ensamblaje y no interpreta ensamblajes; por eso no forma parte del pipeline final.

Sistema de coordenadas: Inventor (cm, eje Y vertical) → Blender (m, Z vertical) mediante un giro de +90° en X y
escala 0,01. El exportador glTF devuelve Y arriba, así que en la web las coordenadas coinciden con Inventor en metros.

## 3. Resultados principales

- **Ensamblaje raíz:** `PasamanoMoves Assem BP V5.iam` (ningún otro `.iam` lo referencia; 53 referencias directas,
  120 ocurrencias de primer nivel). Usa `17750 BIELA BP Mod 2` y `17750 BIELA V2` (no `BIELA BP Mod1.2`) y
  `17750 BASE DE PASAMANOS CENTRAL BP`.
- **Piezas:** 1289 ocurrencias en el árbol (84 subensamblajes); 1030 piezas con geometría; 1900 mallas únicas;
  1,55 M triángulos únicos (2,46 M instanciados); 1103 objetos en Blender/GLB (tornillería incluida).
- **Restricciones del raíz:** 214 (147 Mate, 26 Flush, 13 Angle, 28 Insert). El vástago tiene una junta Cylindrical.
- **Cinemática (1 grado de libertad, plana, todos los ejes paralelos a X):**
  1. El cilindro (Parker Serie 2HD, Ø 2,50 in, **carrera 7,000 in** según su número de catálogo) gira sobre su
     pasador de apoyo; su vástago empuja la manivela de la biela principal (r = 15,17 cm) del eje cuadrado 1.
  2. El eslabón central (321,50 cm, con tensor) une las manivelas de ambos ejes (r = 16,10 y 19,14 cm). Va cruzado,
     por lo que el eje 2 gira en sentido contrario.
  3. Brazos principales y auxiliares (con contrapesos) forman paralelogramos que trasladan los tramos de barandal.
  4. El telescopio UHMW-PE va fijo al tramo B (2 agujeros) y el tramo A desliza por su ranura de 7/8 in.
  - Solución analítica por intersección de circunferencias (Python y JavaScript idénticos, `04_blender/kinematics.py`
    y `06_web/src/sim/kinematics.js`).
- **Rango útil:** limitado por contactos detectados con BVH (penetración > 1 cm):
  - Retraído: los pines de cabeza del brazo apoyan sobre el tubo conector del marco central.
  - Extendido: la palanca/horquilla de contrapeso llega a la cubierta de la compuerta.
  - Cilindro de 49,70 a 60,91 cm pasador a pasador (11,2 cm de los 17,78 cm de carrera).
  - Barandal a 0,18 m (retraído) y 1,07 m (extendido) sobre la rejilla. El modelo original está al 63 % (0,86 m).

## 4. Supuestos y hallazgos que requieren validación

1. **Posición del pistón** (para ubicar la carrera): deducida de las caras internas de la camisa y del extremo del
   vástago. Da un pistón de 1,50 in, coherente pero no confirmado. `{{dato · responsable del diseño confirma}}`
2. **Radios de manivela distintos** (16,10 cm frente a 19,14 cm; las placas se llaman `…BP Test 4` y `…BP Test1`).
   Con ellos, los tramos A y B suben alturas distintas y la unión telescópica debería absorber hasta **10,3 cm**.
   El simulador lo representa como flexión de la barra UHMW-PE (solo esa pieza plástica). Conviene revisar si es la
   configuración definitiva.
3. **Paralelogramos no exactos** en el modelo: residuo de hasta 0,8 cm en los pines de los brazos auxiliares.
4. **Contrapesos modulares:** cuelgan de un pasador y se modelaron como péndulo (orientación vertical constante).
5. `Rod Eye.iam` (herraje de la compuerta Miter) usa un formato UFRx antiguo: sus 51 piezas tienen la geometría
   original correcta, pero con nombre genérico (`Ocurrencia 25:223:n`).
6. Las piezas suprimidas u ocultas en la vista de diseño activa no están en la caché gráfica y no se muestran.

## 5. Simulador web (06_web)

React 18 + Vite 5 + React Three Fiber + drei + Three.js. Carga el GLB comprimido con meshopt, cuyo decodificador
va incluido en el bundle (sin CDN).

- **Operación:** INICIAR (ciclo) · PAUSAR · EXTENDER · RETRAER · PARAR (en cualquier posición) · RESET;
  deslizador 0–100 %; velocidades 0,25x a 2x; DEMOSTRACIÓN COMPLETA; consola física en la plataforma (tecla E).
- **Cámaras:** 1ª persona (PointerLock, WASD, Shift, salto, gravedad, colisión básica), 2ª persona (cámaras del
  mecanismo, panel, pasamanos y cilindro), 3ª persona (avatar, seguimiento suavizado, zoom, anticolisión),
  inspección (OrbitControls) y 11 vistas predefinidas con transición suave. La tecla V alterna los modos.
- **Inspección:** clic en cualquier pieza, incluso una tuerca. Muestra nombre original, ID interno, archivo Inventor,
  tipo, subensamblaje, padre, estado, movimiento y articulación (ángulo actual, mínimo y máximo; en el cilindro,
  carrera y porcentaje). Incluye aislar pieza o subensamblaje, rayos X, corte con plano, visibilidad por grupo y
  modo aprendizaje en 6 pasos.
- **Desarmado:** nivel 1 (subensamblajes), 2 (piezas principales) y 3 (todas las piezas, con la tornillería girando y
  saliendo por su eje). ARMAR restaura exactamente las transformaciones originales (verificado: desviación 0).
- **Calidad:** BAJA, MEDIA y ALTA ocultan por distancia las piezas muy pequeñas; ULTRA muestra siempre toda la
  geometría. La carga es progresiva por prioridad y todas las piezas quedan disponibles.

Controles: `WASD` mover · `Shift` correr · `Space` salto · ratón mirar · clic seleccionar · `E` interactuar ·
`V` cambiar cámara · `F` centrar objeto · `R` reset · `H` ayuda · `Esc` liberar el ratón.

### 5.1 Realidad virtual (Meta Quest / Oculus)

`src/xr/` usa WebXR estándar de three.js, sin dependencias nuevas. Se entra con el botón **🥽 VR**.

- **Modos:**
  - 1ª persona: el visor es el personaje. Colisión con cada pieza tanto con el stick como caminando físicamente;
    vidas por caída de más de 1,6 m.
  - 3ª persona: avatar guiado desde atrás.
  - Vuelo libre: inspección sin colisión.
- **Mandos:** rayo con gatillo (piezas, consola física, menú) · stick izquierdo caminar · stick derecho giro por pasos
  · A salto · B agacharse · X menú · Y modo.
- **Menú flotante:** operación completa, desarmado, rayos X, modos, altura, giro, viñeta, y ficha de la pieza con su
  función.
- **Conexión:**
  - (A) **Quest Link / Air Link** con el `.exe` (127.0.0.1, contexto seguro). Recomendada.
  - (B) **navegador del Quest** mediante el modo opcional *Visor Quest por Wi‑Fi* del lanzador: HTTPS en la LAN con
    certificado local y PIN, apagado por defecto y activado tras un aviso.
- **(C) App instalada en el visor** (`09_delivery/Quest/`):
  - `SimuladorPasamanos_Quest.apk` (18,7 MB) lleva dentro el simulador y un servidor local (solo 127.0.0.1:8765).
  - Abre el Navegador del Quest y funciona sin PC ni Internet.
  - Se instala con `INSTALAR_EN_QUEST.bat` (adb por USB). Requiere modo desarrollador, que autoriza TI.
  - Se genera con `tools/android/build_apk.ps1`, sin Android Studio.
- **Validación:** `07_tests/web_xr_e2e.mjs` con Quest 3 emulado (IWER, de Meta), 26/26 también a través del `.exe` en
  HTTPS. **Pendiente:** prueba con visor físico (comodidad, fps en el visor autónomo, legibilidad del menú)
  {{prueba en visor real · usuario / responsable del simulador}}.

## 5.2 Versión 2 (NuevoPrompt): gemelo digital PC + Meta Quest 3

- **Telescopio corregido por cinemática.** La guía pasador-ranura gobierna el eje 2 y el telescopio es rígido:
  desfase 10,33 → 0,135 cm. La holgura va al tensor del eslabón (≤ 1,28 cm). Ver `09_delivery/INFORME_TELESCOPIO.md`.
- **Topes mecánicos reales**: primer contacto rígido ≥ 3 mm en ambos sentidos, pasadores incluidos. Cilindro
  0,100–0,688.
- **Prueba del mecanismo**: 0→100→0 % cada 5 % y cada 1 %; 0 colisiones incorrectas.
- **Materiales PBR industriales** sin UV y **entorno de esclusa** genérico: cielo, sol, PMREM, agua y concreto
  procedurales.
- **Interacción**:
  - modos OPERACIÓN / INSPECCIÓN / DESARME;
  - inspección con devolución exacta;
  - desarme en orden de montaje (contactos BVH), desenroscado y ARMAR exacto.
- **Operación**: CONTINUAR, AUTO/MANUAL, aceleración y deceleración, posición 0.000.
- **PC**: menú principal, ajustes guardados, créditos, diagnóstico F3, cámara libre, doble clic para centrar.
- **Audio espacial** sintetizado (HRTF).
- **VR/MR (Quest 3)**:
  - pantalla de inicio (escaneo / ajustes), room-scale con colisión;
  - stick, teletransporte y giro por pasos o continuo; viñeta;
  - manos; agarre directo y por rayo; desenroscado por giro de muñeca; consola pulsada físicamente;
  - menú body-locked con zona muerta;
  - passthrough con colocación, rotación, maqueta 1:10 y ancla persistente.
- **Rendimiento**: static batching (1574 → 739 draw calls, sin eliminar piezas) y LOD por tamaño en pantalla.
- **Arquitectura por sistemas**:

  | Sistema | Archivo |
  |---|---|
  | MechanismController | `sim/motion.js` |
  | KinematicsController | `sim/kinematics.js` |
  | XRController | `xr/XRSystem.jsx` |
  | Interaction / Grab / Disassembly / Inspection | `systems/Interaction.js` |
  | MaterialManager | `render/MaterialManager.js` |
  | AudioManager | `systems/AudioManager.js` |
  | UIManager | `ui/HUD.jsx`, `ui/Menus.jsx`, `xr/xrUI.js` |
  | EnvironmentManager | `components/LockEnvironment.jsx` |
  | SaveManager | `systems/SaveManager.js` |
  | PerformanceManager | `render/QualityManager.jsx`, `render/Batching.js` |
  | DiagnosticsManager | `systems/Diagnostics.jsx`, panel F3 |

- **Pruebas** (`07_tests/`): `mechanism_e2e.mjs`, `pc_v2_e2e.mjs`, `web_xr_e2e.mjs` (Quest 3 emulado con IWER),
  `web_e2e.mjs`.
- **Entrega**: `09_delivery/ENTREGA_FINAL_v2/` con `PC_BUILD`, `QUEST_BUILD`, `PROJECT_SOURCE`, `DOCUMENTATION` y
  `TEST_REPORTS`.
- **Control de versiones**: Git con la rama `upgrade/simulator-v2`, un commit por fase y respaldo en
  `D:/project_pasamanos_backups/v1_2026-09-29`.

## 6. Estructura

```
project_pasamanos/            (junction -> D:\project_pasamanos; C: tiene ~3 GB libres)
  00_original/   copia extraída del ZIP (los originales no se modifican)
  01_inventor/   volcados binarios de análisis
  02_cad_export/ mallas originales (pos/normal/índices) + materiales
  03_metadata/   files_inventory, reference_graph, assembly_tree, component_map, components, constraints, kinematics
  04_blender/    scripts (build_mechanism, import_cad, rig, kinematics, materials, validation, scene_setup) + .blend
  05_glb/        pasamanos_simulator.glb (99 MB) y .meshopt.glb (19 MB)
  06_web/        aplicación
  07_tests/      kinematics_report.json, collisions.json, web_e2e_report.json, capturas
  08_logs/       logs de cada etapa
  09_delivery/   entregables
  tools/         inspect_inventor, export_inventor, inv_ole, ogs_extract, analyze_kinematics, write_constraints, ...
```

## 7. Notas de operación

- La red usa un proxy con inspección TLS. Git va con `-c http.sslBackend=schannel`, Node/npm con
  `NODE_OPTIONS=--use-system-ca` y las descargas con `curl.exe` de Windows.
- `UFRxDoc` contiene rutas locales con nombre de usuario. No se copian a ninguna salida (solo nombres de archivo
  relativos).

