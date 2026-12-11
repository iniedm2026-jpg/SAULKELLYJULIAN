# MIRAFLORES LOCKS SIMULATOR 4.3 · Geometría fiel, operación viva y física real (24-11-2026)

La 4.3 está en `MIRAFLORES_JUEGO_V4.3`. Es una copia de la 4.2 con control de versiones: la etiqueta `base-v4.2` marca el punto de partida y hay un commit por etapa. La 4.2 sigue intacta en `MIRAFLORES_JUEGO_V4.2` y en `MIRAFLORES_LOCKS_SIMULATOR_V4.2.zip`.

**Lo que no se tocó:** el renderizador, la resolución interna, las sombras, el antialiasing, el posproceso, la distancia de visión y la resolución de las texturas. Los ajustes de calidad son los mismos (ver la tabla de GFX-01 en `Documentacion/PRUEBAS_V4_3.md`).

## 1. Menú

- Se retiró del menú del jugador la tarjeta «Vistas de referencia», con su icono y su espacio. El pie del menú sube un renglón.
- Las vistas de referencia quedan solo como herramienta interna: con `MIRAFLORES_LOCKS.html?dev=1` se abren con F9.
- El menú de pausa nunca las incluyó.

## 2. Calles (captura 02)

**Causa.** Las calles se dibujaban como cintas muestreadas cada 4 m, y solo en los bordes. Con triángulos de terreno de 8 a 20 m, el relieve asomaba por el asfalto y la calle se veía cortada a trozos.

**Solución:**
- Cinta densa: cada 2 m en el núcleo, en 2 o 4 franjas a lo ancho.
- La altura de cada vértice es el máximo del relieve a su alrededor, así que el terreno ya no asoma.
- Bordillo o faldón de concreto que baja 0,35 m bajo el suelo: la calle queda integrada al terreno.
- **Continuidad:** los extremos sueltos de OpenStreetMap que quedan a menos de 25 m de otra calle, una explanada o un estacionamiento se prolongan hasta ese elemento, sin cruzar agua, edificios ni muros. Los demás extremos se dejan: son finales reales.
- **Cocolí:** la calle de servicio ya no flota sobre la cabeza cuando la compuerta rodante está abierta. El paso es la cubierta de la compuerta.

**Evidencia:**
- `Capturas_V4_3/calles/CENITAL_*`: 7 sectores, 4 de Miraflores y 3 de Cocolí, antes y después.
- `Capturas_V4_3/antes_despues/LAMINA_c02_calles_suelo.jpg`: vista al nivel del suelo.

## 3. Caseta de control (capturas 03 y 04)

**Puertas.** Las dos puertas en arco de cada fachada larga son ahora vanos abiertos: túneles en arco de 2,1 m que atraviesan el bloque hasta el pasaje central, como en las fotos. Cada vano tiene colisiones propias (jambas y dintel), no hay paredes invisibles y el zócalo azul se interrumpe en cada vano. El arco ciego sigue siendo ciego.

**Escaleras.** El «cuerpo azul con escalerilla amarilla» de la V2 era una interpretación errónea. Se sustituyó por escaleras metálicas azules abiertas en ambos extremos, en el lado oeste:
- Tramo perpendicular hasta un descanso en la esquina, tramo junto a la fachada hasta un descanso volado sobre el arco (sin pilares, porque por debajo pasa la vía central) y tramo exterior hasta el balcón.
- Peldaños, zancas, balaustres verticales, pasamanos, postes y ménsulas.
- Rampas de colisión continuas y barandas que bloquean.
- **Pendiente de la 4.2 resuelto:** las escaleras están al oeste en ambos extremos, según tres fotos del paquete y la 110318.

**Balcón.** Ahora es caminable: el antepecho se abre donde desembarcan las escaleras. La albardilla ya no es una tapa sobre todo el balcón.

**Sin interior inventado.** El espacio jugable es el pasaje real que se ve en las fotos; no se reprodujo ninguna sala de control.

## 4. Compuertas de Miraflores (capturas 05 a 08)

**Rueda retirada.** Se eliminaron la rueda maestra, la biela, el pedestal y el motor que se veían bajo el coronamiento.

**Actuador hidráulico** (Bosch Rexroth 2005, ver `Documentacion/REFERENCIAS_V4_3.md`):
- Barril y muñón (con anillo cardánico) dentro del foso del muro, aguas arriba del quicio.
- Vástago oscuro de 0,24 m que sale bajo la chapa del nicho hasta una cabeza gris y una horquilla, sobre un soporte en «A» con cartelas y pernos atornillado a la cubierta de la hoja.
- Se extiende para cerrar y se retrae para abrir; carrera simulada de 5,66 m (la real es de ~5,5 m).
- Se recalcula en cada cuadro: el eje une el muñón y la horquilla, el barril es fijo y el vástago varía. Comprobado cerrada y al 25, 50, 75 y 100 %.

**Hoja.**
- Pasarela de rejilla desplazada hacia aguas abajo, con barandas amarillas.
- Cubierta descubierta del lado de aguas arriba, con boca de hombre, escotillas, rejilla, bita y escalerilla en el poste de inglete.
- La hoja del paramento este se refleja (antes se giraba 180°), para que en ambas hojas el soporte quede aguas arriba.

**Rampita amarilla** (sustituye a los tres escalones):
- Superficie inclinada de rejilla con listones antideslizantes, labio de apoyo y barandas amarillas.
- Se apoya sobre placas amarillas y roja pintadas en el coronamiento, como en la foto 07.
- Se pliega sobre la cubierta en el primer 6 % de la apertura y se levanta al terminar de cerrarse. Así nunca atraviesa la chapa del nicho; la prueba e2e mide 7 cm de holgura.
- Tiene colisión inclinada, y las barandas solo cuentan con la hoja cerrada.

**Pendiente:** no se pudo verificar si la configuración exacta de las fotos 06 y 08 corresponde a cada compuerta (ver la sección 12).

## 5. Centro de Visitantes: mirador de anillos (captura 09)

**Reconstruido según las fotos 110318 y 110438 del 06-10-2026:**
- 4 anillos de celosía: dos cordones, montantes radiales y diagonales.
- Vigas longitudinales.
- Plataforma sobre vigas y columnas redondas, con barandas de vidrio y pasamanos.
- Escalera de acero con barandas de vidrio.
- Cubierta curva de chapa con vuelo.
- Zapatas en el arranque de los anillos.

**Ya no hay losas flotantes.** El edificio principal no se cambió: las obras de 2026 no tienen imágenes públicas de estructuras terminadas.

## 6. Vegetación, rocas y objetos (captura 10)

**Causa de la «roca sobre el árbol».** No había rocas en el juego. Eran árboles del anillo lejano (un bloque facetado sin sombra) vistos de cerca: el detalle iba por anillos fijos alrededor del centro de las esclusas. Además, el tono de floración violeta grisáceo, sobre el núcleo oscuro, parecía piedra.

**Correcciones:**
- **Detalle según la cámara:** un solo conjunto de ~59 000 árboles se reparte entre la malla detallada y la ligera según la distancia a la cámara. El reparto es incremental: 2-4 ms y unos cientos de árboles por reparto, sin tirones.
- **Floración:** paleta tropical (guayacán, flamboyán y rosado intenso); el núcleo de la copa siempre es verde.
- **Troncos:** apoyados en el punto más bajo del suelo bajo ellos. Todos los árboles del área caminable tienen colisión.
- **Rocas nuevas con reglas:** 280 rocas, sin solaparse con troncos ni copas ni con otras rocas. Nunca sobre calles, edificios, estacionamientos, esclusas ni agua; pendiente máxima de unos 24°; semienterradas. Las grandes tienen colisión.
- **Barrido programático (NATURE-01):** 0 errores en 280 rocas y 59 071 árboles.

## 7. Física del personaje

**El relieve ya es un obstáculo:**
- No se puede subir un escalón de terreno mayor de 0,45 m ni una pendiente de más de 42°; el personaje se desliza a lo largo del talud.
- En taludes más empinados resbala.

**Rescates:**
- Rescate automático si queda bajo el suelo, dentro de un sólido o por debajo del mundo.
- La tecla R devuelve al último punto seguro.
- El personaje choca con los NPC.

**Modos separados:**
- **A pie:** nunca vuela ni atraviesa nada.
- **Cámara libre (F):** cámara de inspección independiente; el personaje se queda donde estaba.
- **Cinemática:** el recorrido guiado.

**Sin efecto túnel:** los subpasos son de 1/30 s como máximo. Las pruebas a 20, 60 y 144 FPS dan el mismo resultado.

## 8. Simulación autónoma de Miraflores (`src/sim/director.js`)

**Máquina de esclusaje por vía.** Las nivelaciones se deciden según el nivel real del agua, sin saltos. Un buque solo avanza después de que se abre la compuerta correspondiente.

**Buques:**
- 8 buques Panamax: portacontenedores, granelero con grúas, petrolero y portavehículos, todos con nombres ficticios y medidas dentro de los límites.
- Rutas por agua con fondeaderos a un costado y alternancia de sentido.
- Aparecen y desaparecen con un fundido a unos 2 km.

**Locomotoras:** 4 permanentes por vía. Esperan, remolcan con cables y quedan en el otro extremo. Sus papeles de proa y popa dependen del orden en el riel y el registro de ocupación impide que se superpongan.

**Interacción del jugador:**
- El «Tránsito de ejemplo» pide el siguiente tránsito de una vía y sigue a su buque, sin crear duplicados.
- Desde el panel de compuertas se puede tomar el control manual de una vía. Solo se concede con la vía libre y pausa solo esa vía; al devolverla, primero se prepara.
- Si hay una persona sobre una compuerta, esa maniobra espera y reintenta.

**Al iniciar el juego** ya hay dos buques en esclusaje y dos en espera.

## 9. Cocolí (`src/sim/cocoli_sim.js`, `src/world/tug.js`)

**Tránsito autónomo de neopanamax:** un portacontenedores de 330 m y un granelero, con dos remolcadores (proa y popa) dentro de las cámaras.

**Compuertas y agua:**
- Las 8 compuertas rodantes son objetos móviles: las dos de cada cabeza se deslizan 59 m hacia su nicho del este, con colisión dinámica.
- Las cámaras bajan y suben por escalones de 26, 17,3, 8,7 y 0 m.
- Las tinas suben cuando la cámara baja y bajan cuando sube.

**Sin locomotoras.** La prueba COC-01 cuenta 0 locomotoras en Cocolí.

**Añadidos:**
- Canal de acceso sur prolongado (antes terminaba en tierra), estimado.
- Torre de control de Cocolí en el lado oeste, junto a la cabeza inferior; posición y alturas estimadas.
- Dos camionetas de servicio.

## 10. NPC (`src/sim/npcs.js`)

**59 personas en mallas instanciadas:** 46 visitantes y 13 del personal.

**Visitantes:** en la explanada, las tres terrazas del Centro de Visitantes, el mirador de anillos y el balcón de la caseta.
- Pasean, se detienen a mirar el buque más cercano, toman fotos, señalan, conversan y caminan en grupo.
- Cada uno tiene su ritmo y su desfase.

**Personal:** con casco azul, camisa celeste y chaleco naranja. Camina por pasillos de los muros alejados de las vías de las locomotoras y de los bordes, y por la plataforma de Cocolí.

**Comportamiento:**
- Esperan si el jugador u otro NPC les bloquea el paso.
- Los lejanos se actualizan con menos frecuencia.
- Con menos de 32 FPS sostenidos se ocultan primero los más lejanos.

## 11. Audio (`src/render/audio.js`)

**Se eliminó el pájaro repetitivo:** método `bird()` y su temporizador. No queda ningún otro emisor de aves.

**Mezclador 3D por eventos** (paneo HRTF y atenuación con la distancia):
- Locomotoras en movimiento.
- Bomba hidráulica de las compuertas mientras se mueven, y golpe al cerrar.
- Agua durante las nivelaciones.
- Motores de buques y remolcadores.
- Bocinas al empezar la aproximación o la salida.
- Murmullo de visitantes.
- Viento según la altura y chapoteo cerca del agua.

**Control y mezcla:**
- Volumen por categoría en Configuración gráfica: ambiente, maquinaria, agua, buques y visitantes.
- Limitador final, sin saturación.

**Síntesis procedimental original:** no se usan grabaciones de terceros. Son recreaciones sonoras, no grabaciones auténticas del Canal (ver `Documentacion/audio_licenses.csv`).

## 12. Pendiente o no verificable

- Disposición exacta del actuador en cada hoja (muñón, soporte y longitudes). Bosch confirma el principio y las medidas del cilindro, pero no la geometría por compuerta. Tampoco se pudo leer la página archivada de la ACP sobre los 80 brazos.
- Altura y escalones exactos de la escalera azul de la caseta; el primer tramo no se ve completo en ninguna foto.
- Estado de las obras de 2026 del Centro de Visitantes: no se añadió nada nuevo.
- Cocolí: posición exacta de la torre de control, recorrido del canal de acceso sur fuera de la región de datos, cotas y número de compuertas que se operan por cabeza.
- Audio: no se incorporó ninguna grabación con licencia porque Freesound exige inicio de sesión y Pixabay estaba bloqueado en esta red.
- Comparaciones foto contra juego: las cámaras son estimadas y los indicadores son solo de diagnóstico.

## 13. Archivos

**Nuevos:**
- `src/sim/director.js`, `src/sim/cocoli_sim.js`, `src/sim/npcs.js`, `src/world/tug.js`.
- Pruebas: `pruebas/prueba_fisica.mjs`, `prueba_vida.mjs`, `prueba_audio.mjs`, `prueba_naturaleza.mjs`, `explorar.mjs`.
- `herramientas/lamina_v43.py`.

**Reescritos:** `src/world/gates.js`, `src/world/ship.js`, `src/render/audio.js`, `src/player/player.js`.

**Modificados:**
- `src/main.js`, `src/world/buildings.js` (caseta y mirador), `src/world/roads.js`, `src/world/geom.js`, `src/world/site.js`, `src/world/vegetation.js`.
- `src/world/cocoli.js`, `src/world/cocoli_build.js`.
- `src/sim/collision.js`, `src/player/cameras.js`, `src/core/settings.js`.
- `src/ui/ui.js`, `src/ui/inicio.js`, `src/ui/inicio.css`.
- `pruebas/prueba_e2e.mjs`, `pruebas/prueba_inicio.mjs`, `pruebas/sectores.json`, `herramientas/comparar_foto.py`, `package.json`.

**Eliminado:** `src/sim/transit.js` (lo sustituye el director).
