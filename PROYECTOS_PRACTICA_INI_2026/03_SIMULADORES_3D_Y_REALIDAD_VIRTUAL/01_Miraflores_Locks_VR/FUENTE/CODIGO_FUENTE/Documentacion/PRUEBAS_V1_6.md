# v1.6 · Pruebas

- **Criterio:** PASS solo si la prueba se ejecutó y midió algo. Una revisión solo visual se marca como tal. Lo que no se pudo ejecutar se indica de forma expresa.
- **Equipo:** Intel Core i7-9700, 64 GB de RAM, NVIDIA Quadro RTX 4000 (8 GB). Microsoft Edge sin ventana (CDP) y Blender 5.0.1 (Cycles con OptiX).
- **Compilación probada:** `CODIGO_FUENTE/MIRAFLORES_LOCKS.html`, la misma que se copió a `JUEGO/`.
- **Evidencia:** `DOCUMENTACION/pruebas_v1_6/` (registros `.log` y resultados `.json` de cada prueba; `_resumen.txt` con códigos de salida y duraciones) y `DOCUMENTACION/verificacion_blend.json`.

## Batería ejecutada (corrida final, en serie)

La corrida final fue el 26-11-2026 de 14:07 a 14:28, una prueba a la vez, sobre la compilación final (commit `1186178`). Resultado: **todas las pruebas superadas y 0 errores de consola en todas**.

| Prueba | Comprobaciones | Resultado | Evidencia |
|---|---|---|---|
| `prueba_v16.mjs` (**nueva**): puertas, entrada y salida del entorno, escaleras a 20/60/144 FPS, colisiones, cámaras, exposición, pasos, nicho PC-4 y GPU bajo demanda | 42 | **42 PASS**, 0 rescates | `prueba_v16.json`, `v16.log` |
| `prueba_galerias.mjs` (adaptada a la 1.6): PE-3 y PC-4 a 20/60/144 FPS, puerta interactiva, paso y peldaño al nicho, cámaras en el nicho | 48 | **48 PASS**, 0 rescates | `galerias.json`, `galerias.log` |
| `prueba_fisica.mjs` (20, 60 y 144 FPS) | 15 | **15 PASS** | `fisica.json`, `fisica.log` |
| `prueba_e2e.mjs` (funcional completa: enclavamientos, nivelación, compuertas, locomotoras, caseta, pasaje, calidades) | 36 | **36 OK** | `e2e.log`, `e2e_RESULTADOS_PRUEBAS.txt` |
| `prueba_inicio.mjs` 1920 × 1080 (carga, menú «Versión 1.6», transiciones, recorrido, salir) | 24 | **24 OK**. Pantalla de carga visible a los 0,9 s; menú interactivo a los 20,4 s (v1.5: 17,3 s) | `inicio.log`, `capturas_inicio/` |
| `prueba_vida.mjs`, 45 min simulados | 8 | **8 OK**: 2 tránsitos completos por vía y 2 en Cocolí, sin violaciones | `vida45.json`, `vida45.log` |
| `prueba_audio.mjs` | 4 | **4 OK**, incluida «AUD-01 sin pájaro en el código» | `audio.json` |
| `prueba_naturaleza.mjs` | 4 | **4 OK** | `naturaleza.json` |
| `prueba_resoluciones.mjs` (1280×720, 1366×768, 1920×1080, 2560×1440) | 4 | **4 OK**: minimapa, botones, brújula y mapa completo dentro de la ventana y sin solapes | `resoluciones.json`, `capturas_resoluciones/` |
| `diagnostico.mjs` (todo el mapa) | 4 indicadores | **Idéntico a la v1.5**: 2 celdas de tierra en agua, 23 de 3935 edificios enterrados, 0 puntos obstruidos en las 6 rutas, 5 tramos de calle | `diagnostico.json` |
| `BLENDER/scripts/verificar_blends.py` (los 5 `.blend`, también copiados a otra carpeta) | 5 archivos | **5 OK**: 0 imágenes faltantes, 0 rutas absolutas, unidades métricas, sin mallas sin material ni sin UV (salvo las cajas de colisión `COL_*`) | `../verificacion_blend.json` |
| Validación de los GLB exportados (estructura y límites reales en el juego) | 3 archivos | **OK**: 0 cámaras, 0 luces y Y arriba. El nicho ocupa exactamente x −6,15…−0,14, y 15,6…18,9, z −21,5…−12; el entorno queda dentro de sus recintos (solo los postes del pasamanos se anclan 0,16 m en la losa). El vástago, que salía vertical, se corrigió (ver errores) | este documento |

Las corridas anteriores (de desarrollo y diagnóstico) están en `pruebas_v1_6/iteraciones_desarrollo/` o se sobrescribieron. Las fallas que mostraron se explican en la última sección.

## Pruebas de aceptación del pedido v1.6

| # | Prueba pedida | Resultado | Cómo se verificó |
|---|---|---|---|
| 1 | El juego inicia | PASS | `prueba_inicio` 24/24: carga, menú «Versión 1.6» (en la captura `capturas_inicio/1920x1080_menu.jpg`), transiciones, recorrido y salir. `e2e` 36/36 |
| 2 | Se conserva la v1.5 | PASS | Batería completa de la 1.5 sin fallas. Diagnóstico del mapa idéntico. La carpeta `MIRAFLORES_JUEGO_v1.5` y su ZIP no se tocaron (0 archivos modificados después del ZIP). Cocolí, el Puente de las Américas, Corozal Oeste, Ciudad del Saber y las demás zonas no cambiaron (`git diff base-v1.5`: solo galerías, esclusas en el piso del foso del nicho y compuertas en el actuador) |
| 3 | PC-4 con mejores acabados | PASS (revisión visual) | `CAPTURAS/LAMINA_nicho_PC4_blender_vs_juego.jpg` y `CAPTURAS/juego/juego_3x_*`. Concreto, acero pintado, inoxidable, galvanizado, caucho y rejilla PBR de 2K/4K; juntas, pernos, bridas, cordones y desgaste; mapa de luz horneado y reflejos con corrección de paralaje |
| 4 | Nada flotante | PASS (medición + revisión visual) | Límites reales de cada objeto en el juego dentro de su recinto. Equipos apoyados en el piso; collar sobre la zapata; colgador hasta la losa. Renders de Blender desde 6 cámaras del nicho y 12 del entorno |
| 5 | Sin intersecciones | PASS (medición + revisión visual) | El barril recorre la ranura del mamparo sin tocarla con la hoja cerrada y abierta (con la hoja abierta, la brida de la cabeza queda a ras del borde de la ranura). Revestimiento a 1,2 cm de los sólidos para evitar parpadeo. Se corrigió el vástago, que salía vertical (ver errores) |
| 6 | Entorno 3D real | PASS | Geometría 3D modelada en Blender (escena aparte, 136 colisionadores), no una esfera panorámica. ENT-01/02 entran y salen caminando |
| 7 | Los `.blend` abren | PASS | `verificar_blends.py` abrió los 5 archivos en Blender 5.0.1, en su lugar y copiados a otra carpeta |
| 8 | Las texturas cargan | PASS | 0 imágenes faltantes en los `.blend`. En el juego, NIC-01: 40 texturas compartidas enlazadas y 0 faltantes; GPU-01: se suben completas cerca |
| 9 | Las escaleras funcionan | PASS | STAIR-01/02 (escalera en U con descanso) y STAIR-03 (escalera metálica) a 20, 60 y 144 FPS sin hundirse ni quedar bajo la huella. NIC-02: paso y peldaño del nicho a 3 frecuencias. ACC-02/09 en PE-3 y PC-4 |
| 10 | La puerta empieza cerrada | PASS | DOOR-01 (PE-3, PC-4 y sala) |
| 11 | La interacción de la puerta funciona | PASS | DOOR-02: el aviso «E — Abrir puerta» aparece solo cerca y mirando; no a 2,9 m ni de espaldas. DOOR-04: E abre con animación suave. DOOR-06: mantener E no la mueve. DOOR-07: no se mueve con el jugador en el barrido. DOOR-09 y DOOR-10: abrir y cerrar la puerta de la sala |
| 12 | Las colisiones funcionan | PASS | DOOR-03, DOOR-08 y DOOR-11 (cerrada bloquea, abierta deja pasar). COL-01..05 (barandas, paredes, depósitos, recorrido completo sin paredes invisibles). NIC-03/04 (mamparo, zapata, gabinete y grupo bloquean; bajo el barril se pasa y al saltar la cabeza no lo atraviesa). ACC-05/06/10. 0 rescates |
| 13 | Sonidos sincronizados | PASS | DOOR-05 (sonido metálico al abrir). DOOR-10 (el golpe suena al llegar al marco, no antes). SND-01 (pasos en concreto y en metal). NIC-06 (rejilla con pasos metálicos). `prueba_audio` 4/4, sin el canto del pájaro |
| 14 | Minimapa, cámaras y resolución intactos | PASS | MAP-01, CAM-01 y ACC-11 (1.ª y 3.ª persona dentro de los recintos, también en el nicho). `prueba_resoluciones` 4/4. `settings.js` sin cambios y `renderer.js` solo con `setScene` |
| 15 | Buques y NPC funcionan | PASS | `prueba_vida` 45 min 8/8 (2 tránsitos por vía y 2 en Cocolí, sin violaciones). `e2e` 36/36 |
| 16 | Rendimiento estable | PASS | Mismas 28 vistas, misma sesión, sin límite de cuadros: FPS medio 149,6 → 150,9 (+0,8 %); p95 en el mismo rango; llamadas −7,3 %. Nicho: 110–115 FPS en «alto»; entorno: 490–530 FPS. Ver la sección siguiente |
| 17 | Sin errores críticos nuevos | PASS | 0 errores de consola en todas las pruebas de la corrida final. Sin pérdida del contexto WebGL con una instancia |

## Rendimiento y memoria de video

**Mundo, v1.5 frente a v1.6** (misma sesión, sin límite de cuadros, las mismas 28 medidas: 4 calidades × 7 vistas, 300 cuadros cada una; `pruebas_v1_6/RENDIMIENTO_v1_5_misma_sesion.md` y `RENDIMIENTO_v1_6.md`):

| Calidad | FPS medio v1.5 | FPS medio v1.6 | Diferencia |
|---|---:|---:|---:|
| Bajo | 185,6 | 188,8 | +1,7 % |
| Medio | 147,5 | 143,3 | −2,8 % |
| Alto | 137,0 | 141,6 | +3,4 % |
| Ultra | 128,4 | 129,6 | +0,9 % |
| **Todas** | **149,6** | **150,9** | **+0,8 %** |

- Llamadas de dibujo: −7,3 % de media. Los 140 cilindros simples de los actuadores de la 1.5 se reemplazaron por 10 dibujos instanciados. Triángulos: +5,5 % (las piezas detalladas, 0,37 M).
- Las diferencias por vista (±10 %) son ruido de medición; ocurren en ambos sentidos con las mismas vistas.
- Carga del mundo: 14,2 s (v1.5) → 16,1 s (v1.6). Menú interactivo a los 17,3 s → 20,4 s de abrir la página, por los 34 MB adicionales del HTML (entorno, nicho, texturas y sonidos).

**Zonas nuevas** (`pruebas_v1_6/RENDIMIENTO_zonas_nuevas_v1_6.md`, sin límite de cuadros, 1600×900):

| Vista | Alto: FPS (p95 ms) | Ultra: FPS (p95 ms) |
|---|---:|---:|
| PE-3: vestíbulo y puerta | 148 (11,6) | 98 (17,1) |
| Galería PC-4 hacia el nicho | 107 (15,0) | 81 (15,8) |
| Nicho PC-4: actuador y mamparo | 115 (11,2) | 91 (14,4) |
| Nicho PC-4: grupo y gabinete | 110 (11,5) | 85 (15,5) |
| Entorno: sala de acceso A-01 | 491 (2,5) | 475 (2,1) |
| Entorno: corredor A | 525 (2,3) | 542 (2,2) |
| Entorno: sala de máquinas | 534 (2,3) | 465 (2,0) |

El entorno es una escena aparte: dentro solo se dibujan sus 70–97 objetos. En el nicho y la galería se dibuja además el resto del mundo, porque no hay oclusión por recintos; es el mismo costo que la galería de la 1.5.

**Memoria de video** (`nvidia-smi`, una sola instancia, descontado lo que ya usaba el equipo; `pruebas_v1_6/vram_v15.log` y `vram_v16.log`):

| Momento | v1.5 | v1.6 |
|---|---:|---:|
| Tras la carga (menú) | 1,08 GB | 1,32 GB |
| En el mundo (lejos de PE-3 y del nicho) | 1,03 GB | 1,28 GB |
| Dentro del nicho PC-4 | — | 2,20 GB |
| Dentro del entorno de exploración | — | 2,37 GB |
| De nuevo lejos (texturas liberadas) | — | 1,47 GB |

La diferencia en el mundo (+0,25 GB) corresponde sobre todo a las texturas PBR de los actuadores, que se ven sobre las hojas cerradas. Las del nicho y del entorno solo ocupan la GPU cerca de ellos. Sin la carga bajo demanda, la v1.6 usaba 2,5 GB desde el inicio.

## Errores encontrados y corregidos durante las pruebas

| Hallazgo | Causa | Corrección |
|---|---|---|
| Hasta +550 llamadas de dibujo en la vista general | Las piezas detalladas del actuador eran unas 10 mallas por hoja, × 28 hojas, más el pase de sombras | Instanciado (`InstancedMesh`) en las 27 hojas comunes: +10 a +20 llamadas. Sin proyección de sombra del sol bajo la chapa y la losa, donde no se ve |
| VRAM de 1,05 GB (v1.5) a 2,5 GB desde el inicio | Todas las texturas de 2K y 4K del entorno y del nicho se subían a la GPU al cargar | Residencia bajo demanda (`render/residencia.js`): mundo 1,28 GB; se suben cerca y se liberan lejos, sin bajar resolución |
| Pérdida del contexto WebGL en corridas con 3 navegadores a la vez | 3 instancias × ~2,5 GB + 2,1 GB de otros programas superaban los 8 GB de la GPU (artefacto del banco de pruebas) | Batería final en serie. Además, la residencia bajó el consumo por instancia |
| El vástago del actuador salía vertical (placa ancha) | El cilindro guardaba su orientación en la rotación del objeto y se perdía al exportar la pieza en su origen | `actuador.py`: se aplica la transformación a la malla (eje +x), como en las piezas unidas; se regeneró el GLB |
| Gabinete inoxidable, grupo motor y mamparo más oscuros que en Blender | En Blender las luminarias son además lámparas de área. En el juego la tira emisiva se limita para el resplandor, así que las sondas no veían la luz real y los objetos que dependen de la sonda quedaban oscuros | Mientras se captura la sonda, la tira emite con su radiancia real (`EMISION_SONDA`). Calibrado con cámaras idénticas a las de Blender |
| Vestíbulos de la 1.5 más lavados | La exposición bajo techo de la 1.6 (1,12) superaba la de la 1.5 (1,0) | Mundo bajo techo de nuevo a 1,0. El nicho y el entorno adaptan hacia 1,3, el valor de calibración de sus mapas de luz |
| Piso del paso al nicho oscuro y peldaño poco legible | El horneado no incluía la luz de la galería; la banda antideslizante estaba al fondo de la huella | Luz de horneado que representa la galería, costados del corte y bandas en ambos bordes |
| `prueba_inicio`: 0 muestras de la pantalla de carga | Con el HTML de 37,5 MB, la primera lectura ocurría antes de que existiera la pantalla de carga y se tomaba como «fin de carga» | La prueba espera a ver la pantalla antes de muestrear |
| DOOR-02 falló una vez con la máquina cargada | La prueba esperaba 800 ms fijos para que se refrescara el aviso (cada 0,12 s de juego) | La prueba espera hasta 3 s a que el aviso cambie |
| Cámara en 3.ª persona de la sonda «desde el fondo» a 3 mm del muro | El punto de la sonda estaba a 0,6 m del muro, igual a la distancia mínima de cámara que ya tenía la 1.5 en todo el juego | Punto de la sonda a una distancia normal; la cámara de la 1.5 no se modificó |

## Lo que no se ejecutó (y por qué)

- **App «Tour 360» del paquete (`03_APP_TOUR_360/Tour_360_PC_mouse_teclado_ORIGINAL.zip`):** no se extrajo ni se ejecutó. Bastaron las capturas de pasos (`01_CAPTURAS_PASOS_TOUR_360`) y las hojas de referencia (`02_REFERENCIAS_MIRAFLORES_PC4`) como referencia visual. Además, el pedido pide no convertir el juego en otra aplicación 360 ni reproducir recorridos reales.
- **Prueba en GPU con menos memoria (2–4 GB):** no se pudo hacer en otro equipo. Se midió la VRAM real de una instancia con `nvidia-smi` (ver la sección de rendimiento) y se documentó el requisito recomendado.
- **Prueba con jugadores reales:** no corresponde a este entorno. Todas las pruebas usan el controlador real del jugador con entrada simulada.
