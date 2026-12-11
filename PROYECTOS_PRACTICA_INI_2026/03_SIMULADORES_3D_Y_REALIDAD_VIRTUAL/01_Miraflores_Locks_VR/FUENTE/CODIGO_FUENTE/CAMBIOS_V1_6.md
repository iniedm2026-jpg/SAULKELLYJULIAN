# MIRAFLORES LOCKS SIMULATOR · Versión 1.6 — Blender y entorno inmersivo

Base: la versión 1.5 entregada (`MIRAFLORES_JUEGO_v1.5` y `MIRAFLORES_LOCKS_SIMULATOR_v1.5.zip`), que **no se modificó**.
La 1.6 se trabajó en una carpeta aparte (`MIRAFLORES_LOCKS_V1_6/`). El código parte de una copia de la 1.5 con su historial de git (etiqueta `base-v1.5`). El paquete `PAQUETE_CLAUDE_MIRAFLORES_V1_6_PC4.zip` se usó solo como referencia de lectura, desde una carpeta de trabajo aparte, y no se modificó.

## Resumen

| Área | Qué cambió |
|---|---|
| **PC-4 (prioridad 1)** | Se modeló en Blender un **nicho de maquinaria** (foso de la hoja M1 oeste del muro central) con acabados PBR, iluminación horneada y equipo ficticio. Se entra desde el extremo sur de la galería PC-4 por un paso con peldaño. En las 28 hojas, los cilindros simples del **actuador** se reemplazaron por piezas artísticas modeladas en Blender. |
| **Entorno ficticio inspirado en PE-3 (prioridad 2)** | Escena 3D real modelada en Blender (no es una esfera panorámica): sala de acceso, esclusa, corredores, escalera en U con descanso, sala de máquinas con entrepiso y escalera metálica, alcobas, pasamanos, letreros inventados, iluminación horneada y sondas de reflejo. Se entra por la puerta metálica del vestíbulo de PE-3. |
| **Puertas metálicas interactivas** | Marco, hoja con paneles de malla, bisagras, manija, pintura gris y letrero ficticio. Empiezan cerradas. El aviso «E — Abrir puerta» / «E — Cerrar puerta» aparece solo cerca (≤ 2 m) y mirando la puerta. La animación es suave (1,25 s). Cerrada bloquea; abierta deja pasar. No se mueve si el jugador está en el barrido. Mantener E no la hace oscilar. Tiene sonido metálico. Hay tres: PE-3 (mundo), PC-4 (mundo) y la sala de máquinas (entorno). |
| **Texturas** | 12 juegos PBR horneados en Blender a partir de ruido procedural continuo (sin reescalados falsos): 4K para muro y piso; 2K para zócalo, concreto, cinco aceros y dos rejillas; 1K para galvanizado y caucho. Cada juego trae color base, normal, ORM (AO, rugosidad y metálico) y altura. Además: un atlas de letreros ficticios y dos mapas de luz horneados (entorno 4000 px, nicho 2000 px). |
| **Iluminación** | Mapas de luz de Cycles (luz directa y rebotes) en la arquitectura, AO de detalle, luminarias emisivas con resplandor y sondas cúbicas (PMREM) por recinto para los reflejos. Al entrar al entorno o al nicho, la exposición se adapta de forma gradual hacia 1,3 (τ = 0,9 s), el valor con que se calibraron los mapas de luz. Las galerías y vestíbulos de la 1.5 conservan su exposición (1,0) para no alterar su aspecto. El nicho está cerrado (losa arriba y mamparo de acero), así que sus materiales no reciben el sol ni el cielo del mundo: solo su luz horneada y su sonda. Los reflejos de las sondas usan corrección de paralaje (proyección sobre la caja del recinto, `src/render/parche_sonda.js`), de modo que un gabinete de acero inoxidable junto a una pared refleja lo que tiene enfrente. Mientras se capturan las sondas, las tiras de las luminarias emiten con su radiancia real (en Blender cada luminaria es además una lámpara de área); así los objetos sin mapa de luz reciben su iluminación y sus brillos. El valor (60) se calibró comparando el juego con los renders de Blender desde cámaras idénticas. En la arquitectura del nicho la sonda aporta solo el reflejo especular, porque el difuso ya está horneado. |
| **Sonido** | 14 sonidos propios sintetizados (sin grabaciones de instalaciones reales): pasos en concreto y en metal, abrir y cerrar puerta, ventilación en bucle e industriales lejanos. La reverberación interior se hace con un convolver y los sonidos son espaciales con atenuación por distancia. **No** se reincorporó el canto repetitivo del pájaro. |
| **Física** | Colisionadores propios para el entorno (136 cajas en un mundo de colisiones aparte), el nicho y las puertas (OBB dinámico). En la hoja del nicho, el barril tiene un colisionador que gira con ella. Hay escalones a escala humana y el piso del foso se rebajó para el nicho. |
| **Calidad gráfica** | Sin cambios en `renderer.js` (salvo `setScene`) ni en `settings.js`. Se conservan la escala de render, las sombras, MSAA, la anisotropía, el posproceso y la distancia de visión. Las texturas compartidas entre los GLB se enlazan una sola vez para no duplicar memoria ni peso. |
| **Optimización (sin bajar calidad)** | Las piezas detalladas del actuador de las 27 hojas comunes se dibujan con instanciado (`InstancedMesh`): una llamada por pieza y material. Sin instanciar sumaban hasta +550 llamadas de dibujo en la vista general; instanciadas suman +10 a +20. No proyectan sombra del sol porque quedan bajo la chapa del nicho de la hoja y la losa del foso, donde esa sombra no se ve; sí la reciben. El entorno de exploración es una escena aparte: solo se dibuja mientras se está dentro. |
| **Memoria de video (carga bajo demanda)** | Subidas todas a la vez, las texturas de 2K y 4K del entorno y del nicho llevaban la VRAM de una partida de 1,05 GB (v1.5) a 2,5 GB desde el inicio. Ahora `src/render/residencia.js` las sube a la GPU solo cuando hacen falta: las del entorno, al bajar a la escalera o al vestíbulo de PE-3; las del nicho, con la cámara bajo el coronamiento cerca de él. Al alejarse se liberan. La imagen decodificada queda en la memoria del sistema y vuelve a subir completa, a la misma resolución. La subida es progresiva (una textura cada dos cuadros) y, al entrar al entorno, se completa durante el fundido a negro. Medido con `nvidia-smi` en una sola instancia (corrida final): mundo 1,28 GB frente a 1,03 GB de la v1.5 (+0,25 GB, sobre todo las texturas PBR de los actuadores, que se ven sobre las hojas cerradas), nicho 2,20 GB, dentro del entorno 2,37 GB y, al alejarse, de nuevo 1,47 GB. |
| **Rendimiento medido** | Mismas 28 vistas que la v1.5, en la misma sesión y sin límite de cuadros: FPS medio 149,6 → 150,9 (+0,8 %, ruido de medición), llamadas de dibujo −7,3 %, triángulos +5,5 %. Nicho PC-4: 110–115 FPS en «alto». Entorno: 490–530 FPS. Ver `DOCUMENTACION/PRUEBAS_V1_6.md`. |

## Nicho PC-4 y actuador (prioridad 1)

**Ubicación y acceso.** Es el foso de maquinaria de la hoja M1 oeste, dentro del muro central: x −6,15…−0,15 m, z −21…−12 m, piso a 16,0 m y losa a 18,9 m. Se llega por el vestíbulo de PC-4 (la puerta metálica empieza cerrada) y la galería hacia el sur. Al final de la galería hay un paso de 1,0 × 2,2 m y un peldaño de 0,20 m con bandas antideslizantes en ambos bordes. El piso del foso se rebajó de 16,3 a 16,0 m solo en ese foso.

**Contenido (todo ficticio y no operativo):**
- revestimiento de concreto pintado con zócalo azul;
- mamparo de acero rigidizado hacia el nicho de la hoja, con ranura sellada por donde pasa el vástago, franjas de peligro y pernos;
- zapata del muñón: placa de anclaje, columna amarilla con cartelas, cojinetes y colgador al techo;
- grupo motor-depósito genérico sobre bancada y gabinete de acero inoxidable cerrado;
- tuberías genéricas con bridas, bandeja de cables, cajas eléctricas, extintor y rejilla de piso bajo el barril;
- 3 luminarias fluorescentes y letreros genéricos («CUIDADO», «USE CASCO»).

**Actuador (28 hojas).** Antes eran cinco cilindros simples. Ahora son piezas modeladas en Blender (`BLENDER/scripts/actuador.py`):
- barril negro con cordones de soldadura, tapa trasera abombada, bridas atornilladas, orejetas de izaje y tomas genéricas;
- cabeza gris con prensaestopas;
- vástago de acero oscuro;
- fuelle de caucho corrugado de 16 pliegues;
- collar amarillo del muñón con pasadores;
- horquilla con pasador y tuercas.

Conservan exactamente la cinemática de la 1.5 (`gates.js`): muñón B, barril de 5,381 m, vástago y fuelle que se estiran y horquilla en A.

**Física.**
- El jugador camina por el paso y el peldaño sin hundirse; se probó a 20, 60 y 144 FPS.
- El mamparo, la zapata, el gabinete, el grupo y el extintor bloquean el paso.
- Se puede caminar bajo el barril (su cara inferior está a 17,93 m y la cabeza del jugador llega a 17,82 m), y al saltar la cabeza no lo atraviesa.
- El colisionador del barril gira con la hoja.
- La rejilla del piso produce pasos metálicos.

**Horneado.** Mapa de luz de 2048 px en Cycles (256 muestras), con luz directa y rebotes de los fluorescentes más una luz que representa la galería al otro lado del paso; se guarda a 2000 px. El actuador no participa en el horneado, porque se mueve y dejaría una sombra fija falsa.

**Archivos.** `MODELOS_EXPORTADOS/nicho_pc4.glb` (18,4 MB, independiente) y `actuador_compuerta.glb` (3,2 MB). En el juego pesan 1,2 y 1,1 MB porque comparten las imágenes del entorno.

## Entorno de exploración inspirado en PE-3 (prioridad 2)

**Acceso.** Es una escena 3D aparte, con distribución original y no un recorrido real. Se entra por la puerta metálica del vestíbulo de PE-3 y una esclusa corta. El minimapa sigue mostrando PE-3 mientras se está dentro. Se sale por la esclusa de la sala A-01.

**Recintos.**
- sala de acceso A-01 con esclusa y puerta, corredor A de 18 m, alcoba de gabinetes y alcoba de válvulas;
- escalera en U de 2 × 11 peldaños (contrahuella de 0,18 m, huella de 0,29 m) con descanso, pasamanos y baranda del vacío;
- corredor B y paso a la sala de máquinas B-02 por una segunda puerta interactiva (cerrada al inicio);
- en la sala de máquinas, depósitos horizontales sobre cunas, un pórtico con polipasto, gabinetes, un grupo hidráulico genérico y un entrepiso con escalera metálica de 14 peldaños y baranda.

**Materiales e iluminación.**
- Muros, pisos y techos de concreto con juegos PBR de 4K.
- Aceros pintados, inoxidable, galvanizado, rejillas y mallas en 2K.
- Letreros ficticios en un atlas.
- Mapa de luz horneado a 4096 px (256 muestras), guardado a 4000 px, y 5 sondas de reflejo por recinto.

**Colisiones y sonido.**
- 136 cajas de colisión en un mundo de colisiones propio, sin terreno; las puertas tienen colisionadores dinámicos.
- Sonidos propios: pasos en concreto y en metal según el piso, puertas, ventilación, sonidos industriales lejanos y reverberación interior.

## Archivos nuevos y modificados (código del juego)

- `src/world/exploracion.js` (nuevo): carga del entorno de exploración, materiales y mapa de luz, sondas por recinto, puertas del entorno y del mundo, entrar y salir con fundido, exposición del interior. Exporta `prepararMaterial()`, que también usa el nicho.
- `src/world/nicho_pc4.js` (nuevo): carga del nicho PC-4 y de las piezas del actuador. Reenlaza las texturas compartidas con el entorno. Los materiales del nicho usan solo luz propia (mapa de luz más sonda, sin sol ni cielo, porque el foso está cerrado). Agrega los colisionadores del nicho y la rejilla de piso con pasos metálicos.
- `src/render/parche_sonda.js` (nuevo): parche del sombreador estándar con tres opciones: luz propia (sin sol ni cielo), reflejos de la sonda con corrección de paralaje y «solo especular» para superficies con mapa de luz.
- `src/render/residencia.js` (nuevo): residencia de texturas en la GPU bajo demanda, por consumidor (entorno, nicho, puertas del mundo, actuadores), con fuentes compartidas y subida progresiva.
- `src/sim/puertas.js` (nuevo): `PuertaInteractiva` (giro, OBB dinámico, alcance y mirada, barrido, antirrebote, sonidos).
- `src/world/gates.js`: `usarActuadorDetallado()` coloca en cada hoja el barril, el vástago, el fuelle, el collar y la horquilla con la misma cinemática de la 1.5. Las hojas comunes usan instanciado; la hoja del nicho tiene mallas propias con la luz del recinto y el colisionador del barril. Los cilindros originales quedan ocultos.
- `src/world/galerias.js`: huecos del paso, del peldaño y del piso del nicho (sin revestimiento propio). El extremo sur de la galería PC-4 abre al paso. PE-3 queda como esclusa hacia el entorno, y el vano de las puertas mide 1,12 × 2,16 m.
- `src/world/locks.js`: el piso del foso de maquinaria resta los huecos de las galerías (piso del nicho a 16,0 m).
- `src/main.js`: carga del entorno, las puertas del mundo, el nicho y el actuador detallado; prioridad del aviso de puerta; exposición adaptativa (entorno y nicho); pasos interiores; portal de PE-3.
- `src/render/audio.js`: bus del mundo y bus interior con reverberación; `sfxAt`, `paso`, `setInterior`, `setCerrado`; ventilación e industriales lejanos.
- `src/sim/collision.js` y `src/player/player.js`: mundo de colisiones sin terreno para la escena interior (`terrain()`).
- `src/render/renderer.js`: `setScene()` (cambio de escena del compositor).
- `src/ui/minimapa.js`: posición mostrada mientras se está dentro del entorno.
- `src/ui/ui.js`, `package.json`, `INICIAR_MIRAFLORES_LOCKS.bat`: versión 1.6.
- `herramientas/sincronizar_v16.mjs` (nuevo) y `herramientas/construir.mjs`: copian los GLB y los WAV de la entrega a `recursos/v16`. Las imágenes idénticas a las del entorno se quitan de las copias de juego del nicho y del actuador (−19,3 MB) y se reenlazan al cargar.
- `pruebas/prueba_v16.mjs` (nueva), `pruebas/prueba_galerias.mjs` (adaptada a la 1.6), `pruebas/rendimiento_v16.mjs`, `pruebas/capturas_v16.mjs`, `pruebas/sonda_nicho.mjs` y `pruebas/sonda_actuadores.mjs` (nuevas).

## Blender

Las fuentes están en `BLENDER/` y los scripts en `BLENDER/scripts/`. Todo se genera con scripts reproducibles en Blender 5.0 (modo sin interfaz):

| Script | Produce |
|---|---|
| `tex_bake.py` | Los 12 juegos PBR de `TEXTURAS/` |
| `senales.py` | `TEXTURAS/senales_atlas.png` (letreros genéricos e inventados) |
| `entorno_exploracion.py` | `entorno_exploracion_editable.blend` + `MODELOS_EXPORTADOS/entorno_exploracion_datos.json` |
| `entorno_optimizar.py` | `entorno_exploracion_optimizado.blend`, mapa de luz y `MODELOS_EXPORTADOS/entorno_exploracion.glb` |
| `nicho_pc4.py` (+ `actuador.py`) | `nicho_pc4_editable.blend` + `MODELOS_EXPORTADOS/nicho_pc4_datos.json` |
| `nicho_optimizar.py` | `nicho_pc4_optimizado.blend`, mapa de luz, `nicho_pc4.glb` y `actuador_compuerta.glb` |
| `render_blend.py` | Renders de validación (`CAPTURAS/blender/`) |
| `verificar_blends.py` | `DOCUMENTACION/verificacion_blend.json` (texturas presentes y rutas relativas) |

Las colecciones son `01_Arquitectura`, `02_Escaleras`, `03_Puertas_Animadas`, `04_Pasamanos`, `05_Elementos_Industriales`, `06_Materiales`, `07_Iluminacion`, `08_Colliders` y `09_Camaras_Render`; el nicho agrega `ACTUADOR_COMPUERTA`. Se usan unidades métricas (1 unidad = 1 m) y nombres descriptivos. Las hojas de las puertas cuelgan de un pivote en el eje de las bisagras. Las texturas se enlazan con rutas relativas a `../TEXTURAS`.

## Contenido ficticio y material sensible

- La distribución, las dimensiones y las conexiones del entorno de exploración son **originales**. No reproducen recorridos internos reales, accesos restringidos, planos ni configuraciones de equipos.
- El nicho PC-4 y el actuador son **representaciones artísticas, no operativas**. Muestran el aspecto general de las fotos del paquete (barril negro, fuelle de caucho, collar amarillo y horquilla gris) sin medidas técnicas, circuitos hidráulicos, controles ni identificadores reales. El equipo del nicho es genérico e inventado.
- Los letreros son genéricos o inventados («Galería de exploración · entorno ficticio», «Sala A-01», etc.). El mapa de la galería dice «Esquema ilustrativo del juego · no es un plano real».
- La puerta interactiva es una mecánica del juego y no representa cerraduras ni procedimientos de acceso reales.
- Las capturas y fotos del paquete se usaron solo como referencia visual. **No** se incorporaron al juego ni a la entrega.
