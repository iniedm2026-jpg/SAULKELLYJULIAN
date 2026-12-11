# PUZZLEVERSE 3D AR · versión web

Juego de ensamblaje 3D de la **Maqueta 1930** (30 piezas) generado a partir de `MAQUETA_1930_ENSAMBLADA_FINAL.3mf`. Funciona en el navegador (Safari en iPad, Chrome o Edge en computadora) sin instalación.

## 1. Manual de usuario

### Versión sin conexión (un solo archivo)
`D:\1930\PUZZLEVERSE_1930_OFFLINE.html` (15 MB) contiene el juego, el motor 3D y las 30 piezas. No necesita internet ni servidor. En computadora se abre con doble clic en Chrome, Edge o Safari. En iPad, la vista previa de la app Archivos muestra el HTML pero no ejecuta el juego; hay que abrirlo con una app que permita JavaScript en archivos locales. Se regenera con `node tools/build_offline.mjs . "D:/1930/PUZZLEVERSE_1930_OFFLINE.html"`.

### Abrir el juego en línea
Abre el enlace del juego en Safari del iPad con tu cuenta de claude.ai. La primera carga descarga unos 14,5 MB. Para acceso rápido usa **Compartir → Añadir a pantalla de inicio**.

### Pantalla de inicio
- **Continuar partida**: retoma la última partida sin terminar.
- **Nuevo rompecabezas**: elige entre los cuatro modos de juego.
- **Galería 3D y exploración**: la maqueta armada, con vista de explosión, rayos X y animación de construcción.
- **Realidad aumentada**: indica cómo ver la maqueta a escala real con el archivo `MAQUETA_1930_UNIFICADA.usdz`.
- **Estadísticas**: récords por modo y logros.
- **Configuración**: sonido, sombras, resolución y borrado del progreso.

### Modos de juego
| Modo | Descripción | Tolerancia de encaje |
|---|---|---|
| Construcción libre | Todas las piezas, cualquier orden, sin límite de tiempo. | 5 cm y 20° |
| Construcción guiada | El asistente indica la pieza siguiente, cuánto girarla y su silueta en el tablero. | 5 cm y 20° |
| Contrarreloj | Registra tiempo, movimientos, errores y récord. | 5 cm y 20° |
| Desafío experto | Sin pistas, siluetas ni contornos en el tablero. | 3 cm y 12° |

### Controles en iPad
| Acción | Gesto |
|---|---|
| Mover una pieza | Tócala y arrástrala con un dedo. |
| Girar una pieza libremente | Mientras la sostienes con un dedo, gira con un segundo dedo. |
| Girar 90° | Botones **Girar** de la barra inferior. |
| Orbitar la cámara | Arrastra con un dedo sobre la mesa vacía. |
| Zoom y desplazamiento | Pellizca o arrastra con dos dedos sobre la mesa. |
| Ver la pieza por todos sus lados | Selecciónala y toca **Inspeccionar**. |

### Controles en computadora
Arrastrar con el mouse mueve piezas o la cámara; la rueda hace zoom. **Q / E** giran 15° (con Mayús, 90°); **R** gira 90°; **Ctrl+Z / Ctrl+Y** deshacen y rehacen; **H** pide una pista; **F** centra la pieza seleccionada; **1–4** cambian la vista; **Esc** pausa.

### Encaje
Al acercar una pieza a su lugar con la orientación correcta, la pieza y su silueta se iluminan en verde. Al soltarla se ajusta a la posición exacta con un sonido de conexión. Si se suelta dentro del tablero en un lugar que no le corresponde, regresa a su posición anterior y cuenta un error. Si se suelta sobre otra pieza de la mesa, se desplaza al espacio libre más cercano.

### Pistas (botón **Pista**)
1. Resalta la pieza que corresponde colocar.
2. Muestra su silueta en el tablero.
3. Indica cuánto girarla.
4. Anima el recorrido hasta su lugar.
5. La coloca automáticamente.

### Guardado
Cada movimiento se guarda automáticamente en el navegador del dispositivo. Al volver a abrir el juego aparece **Continuar partida**. El progreso se conserva por dispositivo y navegador; no se sincroniza entre equipos.

## 2. Manual técnico

### Estructura
```
PUZZLEVERSE_WEB/
├─ tools/            procesamiento del 3MF
│  ├─ load3mf.py     lectura de mallas y transformaciones
│  ├─ paint.py       decodificación de la pintura por triángulo de Bambu Studio
│  └─ build_puzzle.py  genera el paquete jugable
├─ web/              juego publicado
│  ├─ index.html     juego completo (three.js r147)
│  ├─ pv-1..3.txt    paquete de piezas (binario en base64)
│  ├─ inventario.json
│  └─ solucion_ensamblaje.json
├─ tests/            pruebas automatizadas y resultados
└─ docs/LEEME.md
```

### Procesamiento del 3MF (`tools/build_puzzle.py`)
1. Lee los 30 objetos del 3MF de Bambu Studio y aplica las transformaciones de la placa.
2. Decodifica la pintura multicolor de cada triángulo (terreno, curvas de nivel, agua).
3. Verifica las 47 uniones entre piezas vecinas: en una unión correcta, los vértices de las paredes de encaje coinciden a menos de 0,05 mm.
4. Corrige las piezas desplazadas registrándolas contra sus vecinas. En este archivo se corrigieron `piece_c2_r4` (−0,179; −0,064; 0 mm) y `piece_c3_r4` (−0,477; 0,521; 0 mm). Después de corregirlas, las 47 uniones coinciden.
5. Convierte a metros con el eje Y hacia arriba, cuantiza cada pieza a 16 bits (error máximo 0,0027 mm) y extrae el contorno exacto de la base de cada pieza para dibujar el tablero.

Requisitos: Python 3.12 con NumPy. Comando:
```
py -I tools/build_puzzle.py "D:/1930/MAQUETA_1930_ENSAMBLADA_FINAL.3mf" web
```

### Incorporar otro 3MF
El procesador acepta archivos de Bambu Studio cuyas piezas sean objetos separados, ya colocados en su posición de montaje sin rotaciones, y nombrados `piece_c<columna>_r<fila>`. Si una unión no se puede verificar, el proceso se detiene en lugar de suponer una solución. Para archivos con otra estructura falta un editor de ensamblaje que permita fijar las posiciones a mano.

### Arquitectura del juego (`web/index.html`)
Módulos separados dentro del script: núcleo (almacenamiento y sonido), escena, lectura del paquete, gestor de piezas, animación y cámara, estado y guardado, modos de juego, interacción con piezas, sistema de encaje, deshacer y rehacer, asistente de pistas, logros, interfaz, exploración y arranque. La geometría se dibuja con la malla original de cada pieza (1 200 224 triángulos en total). La colisión entre piezas en la mesa se calcula con cajas envolventes.

### Pruebas
```
node tests/serve.mjs web 8765
node tests/e2e.mjs "C:/Program Files/Google/Chrome/Application/chrome.exe" http://127.0.0.1:8765/ tests/resultados
```
El servidor de pruebas solo escucha en 127.0.0.1.

## 3. Registro de pruebas (8 de octubre de 2026)

Prueba automatizada de extremo a extremo en Chrome de escritorio sin interfaz, con eventos reales de mouse y táctiles (incluido el gesto de dos dedos). **34 de 34 superadas.** Capturas en `tests/resultados/`.

| Resultado | Prueba | Detalle |
|---|---|---|
| Superada | Carga del paquete y construcción de las 30 piezas | 1,1 s en Chrome de escritorio |
| Superada | WebGL activo | |
| Superada | 30 piezas en el paquete | |
| Superada | Posiciones finales en metros | rango de centros 2,475 m |
| Superada | Pantalla de inicio visible | |
| Superada | Inicia partida en construcción libre | |
| Superada | Ninguna pieza colocada al empezar | |
| Superada | Selección de pieza (mouse) | |
| Superada | Ficha de la pieza seleccionada | |
| Superada | Giro con teclado hasta orientación correcta | |
| Superada | Encaje al soltar cerca de su lugar | posición final exacta |
| Superada | Deshacer devuelve la pieza | |
| Superada | Rehacer la vuelve a colocar | |
| Superada | Pieza en lugar equivocado no queda ensamblada | cuenta un error y regresa |
| Superada | Soltar encima de otra pieza la desplaza a un espacio libre | |
| Superada | Tras recargar aparece «Continuar partida» | |
| Superada | La partida recupera piezas, movimientos y errores | |
| Superada | Giro con botón de la barra (táctil) | |
| Superada | Encaje con arrastre de un dedo | |
| Superada | Giro libre con dos dedos | 90,0° |
| Superada | Pista 1 selecciona la pieza siguiente | |
| Superada | Completar las 30 piezas muestra el resumen final | |
| Superada | Animación de construcción | |
| Superada | Vista de explosión separa las piezas | |
| Superada | Récords y logros registrados | |
| Superada | Sin desbordamiento horizontal en 820×1180 (iPad vertical) | |
| Superada | Sin desbordamiento horizontal en 390×844 (teléfono) | |
| Superada | Modo guiado indica paso y pieza | |
| Superada | Guiado selecciona la pieza indicada | |
| Superada | El asistente avanza al colocar | |
| Superada | Experto sin pistas ni vista fantasma | |
| Superada | Experto rechaza 4 cm de desvío | |
| Superada | Experto acepta 1,4 cm de desvío | |
| Superada | Sin errores de JavaScript | |

### Pendiente de comprobar
- Rendimiento y gestos en un iPad físico; las pruebas táctiles se hicieron con emulación en Chrome.
- Guardar la foto en Fotos desde Safari de iPad.
- Tema oscuro, revisado solo en el código.

### Fuera del alcance de esta versión
- Armado dentro de la realidad aumentada: necesita la app nativa (Unity + ARKit) compilada en una Mac con Xcode. La visualización a escala real está disponible con el archivo USDZ.
- Multijugador y sincronización en la nube.
- Editor de ensamblaje para archivos 3MF sin posiciones de montaje, y exportación a PDF del manual de ensamblaje.
