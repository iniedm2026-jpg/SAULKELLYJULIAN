# MIRAFLORES LOCKS SIMULATOR v1.5 (25-11-2026)

La v1.5 está en `MIRAFLORES_JUEGO_v1.5`. Es una copia de la 5.0 con historial git: la etiqueta `base-v5.0` marca el punto de partida y hay un commit por bloque de trabajo (`git log`). La 5.0 sigue intacta en `MIRAFLORES_JUEGO_V5.0` y en `MIRAFLORES_LOCKS_SIMULATOR_V5_0.zip`.

Fuente de todo el trabajo: `PAQUETE_CLAUDE_MIRAFLORES_V1_5.zip`, revisado completo antes de modificar (puente, centro de la esclusa, túneles y accesos, 360, video). Las imágenes del paquete se usaron solo como guía y no se incluyen en el juego.

**Calidad gráfica: no se tocó.** Siguen igual:
- el renderizador, la escala de render de cada nivel (Bajo 0,75 · Medio 1,0 · Alto 1,0 · Ultra 1,25);
- las sombras de 4096 px, el MSAA ×4, la anisotropía 8 y el bloom;
- la distancia de visión y las texturas existentes.

Lo nuevo usa texturas propias de 128 px/m (paredes) y 256 px/m (piso de las galerías). Medición en `Documentacion/PRUEBAS_v1_5.md` (prueba 10).

---

## Fase 2 · Puente de las Américas (única excepción fuera de Miraflores)

**Causa del error de la 5.0:** el filtro de OSM que arma el eje del puente aceptaba también las rampas del «Bulevar de las Américas». Por eso el tablero corría 4,9 km en diagonal sobre tierra y el arco no cruzaba el canal donde debía.

**Corrección del eje:**
- `herramientas/datos_pacifico.py` toma solo las vías y estructuras cuyo nombre empieza por «Puente de las Am».
- Se regeneró `src/world/data/pacifico.js`.
- Eje resultante de 1676 m, con el vano principal (344 m) centrado en el cruce del canal.

**Estructura rehecha** según `02_REFERENCIA_REAL_PUENTE_DE_LAS_AMERICAS`, con el vano de 344 m como escala:
- **Arco:** de celosía profunda en voladizo, **sobre** el tablero en el vano central.
  - Cordón superior a ~52 m sobre el tablero en la clave.
  - Canto de ~15 m en la clave y de ~42 m en las pilas.
  - Péndolas que cuelgan del arco.
- **Rodillas:** bajan ~30 m bajo el tablero y apoyan en pilas de concreto de dos fustes con viga cabezal.
- **Tramos laterales:** brazos de anclaje de ~70 m y accesos en celosía de tablero sobre pilas cada ~62 m.
- **Color:** acero gris oscuro.
- **Antes:** la 5.0 tenía dos costillas delgadas que arrancaban del agua.

Paneles y secciones: [EST]. Lámina: `Capturas_v1.5/puente/LAMINA_puente_antes_referencia_despues.jpg`.

---

## Fase 3 · Centro de Miraflores: `03_JUEGO_VISTA_AEREA_CENTRO_ESCLUSA` ↔ `04_SATELITAL_GOOGLE_CENTRO_ESCLUSA`

### Método de medición
- **Escala a lo largo:** recorte satelital del muro central calibrado con el par de tapas grandes de M1 (7,0 m → 27,9 px/m).
- **Escala a lo ancho:** los dos paramentos del muro (18,3 m → 27,0 px/m).
- **Comprobación:** un perfil de intensidad transversal ubica los rieles de la vía central de retorno en x ≈ 0 ± 0,3 m, igual que en el juego.
- **Caseta:** escala tomada del ancho de la cámara (33,53 m = 254 px → 0,132 m/px). Una primera estimación con el largo del techo daba un 10 % de más y se descartó.

### Caseta de control 10 m al norte
- En el satélite, el alero norte del techo queda junto a las bisagras de las compuertas M1, y las de M2 están a ~27,6 m.
- En la 3.0–5.0 la caseta estaba 10 m más al sur: z 0…34.
- Ahora está en z −10…24 (`config.js`, `CONTROL_HOUSE`); el alero norte queda en z = −11,8.
- Se ajustaron con ella:
  - las pruebas físicas;
  - la zona de NPC del balcón;
  - el destino «Caseta de control» del minimapa.

### Inventario del muro central al norte de la caseta (d = metros al norte del alero; z = −11,8 − d)

| Objeto en el satélite | d (m) | x (m) | En el juego |
|---|---|---|---|
| Par de tapas grandes | 1,1–8,1 | −4,4…−1,0 / 1,9…5,8 | Ya existían (tapas sobre los fosos de M1) |
| Tapas pequeñas | 8,7–10,8 | −4,0…−2,3 / 2,1…4,9 | **Movidas** a z −20,8…−22,7 (antes en −22,0…−24,6, bajo la nueva caseta PC-4) |
| Caseta de escalera **PC-4** | 11,8–18,5 | −3,4…−1,2 | **Nueva**: losa z −30,3…−23,75, x −4,35…−1,25 |
| Tapas redondas oscuras (este) | 12,2–14,7 y 18,1–20,1 | ~2,5 | Nuevas, a ras |
| Gabinetes blancos pequeños (este) | 15,8–17,6 | 2,5…4,2 | Nuevos (altura [EST]) |
| Tapas alargadas | 20,6–22,6 | −5,3…−1,1 / 1,6…5,8 | Nuevas |
| Registro elevado gris | 24,0–25,4 | −3,8…−1,65 | Nuevo (0,35 m, se puede pisar) |
| Caja de equipo oscura | 25,4–27,6 | −5,45…−3,05 | Nueva (0,9 m [EST]) |
| Gabinete blanco | 27,6–30,8 | −5,45…−3,05 | Nuevo (1,35 m [EST]) |
| Tapa grande (este) | 25,8–31,0 | 3,25…5,8 | Nueva |
| Tapa redonda oscura (oeste) | 34,1–35,8 | −3,15 | Nueva |
| Objeto azul | 36,2–38,0 | −4,15…−2,5 | Gabinete azul (la foto 15 muestra una caja azul en el muro central) |

**Cómo se integraron (`src/world/detalles_centro.js`):**
- Todo queda fuera del gálibo de las locomotoras (vías en x −7,5 / 0 / 7,5, cajas a ±1,6 m).
- Cada equipo tiene colisionador.
- Las tapas usan el mismo material que las existentes y suman juntas entre segmentos (foto 15).
- Gabinetes con base de concreto, tapa con vuelo, juntas de puertas y rejillas.
- La foto 15 muestra solo objetos bajos sobre el muro central. Por eso no se agregaron volúmenes altos.

**Concreto:**
- Capa de manchas de borde difuso, desgaste, goteo de aceite en el eje de las vías, óxido junto a los bordes, puntos y fisuras finas.
- Cubre el muro central al norte de la caseta (z −110…−12,4) y entre la caseta y la rampa (z 26,4…37,6).
- Está recortada sobre el hueco de PC-4.

**NPC:** la franja del personal sobre el muro central norte termina en z −51, antes de los gabinetes.

**Lámina:** `Capturas_v1.5/centro/LAMINA_muro_central_satelite_antes_despues.jpg` (misma escala, 48,4 px/m, y marcas de d cada 5 m).

**No se modelaron** los objetos blancos de d 40–47. Coinciden con la línea de bolardos del juego y pueden ser bolardos claros o equipo móvil; la referencia no basta.

---

## Fase 4 · PE-3 (muro lateral este)

### Ubicación (satélite 13 y foto anotada 14)
- Escalera en x 48,6…50,4, de z −44,8 (arriba) a −39,6 (abajo).
- Desciende hacia el sur, entre la vía de remolque (44,33) y la de retorno (53,18).

### Exterior (foto 08)
- Caseta blanca con remate y zócalo azules y molduras en relieve.
- Testero sur con rótulo «PE-3» en su cara interior.
- Extremo norte abierto.
- Losa gris pintada con borde amarillo. La losa es un anillo alrededor del hueco, con colisionador propio.

### Bajada (fotos 07 y 08)
- 21 peldaños de 0,186 m en 5,2 m, de 1,8 m de ancho.
- Banda antideslizante oscura en cada nariz.
- Faldón azul que sigue los peldaños en ambas paredes.
- Franja amarilla al pie.
- Pasamanos amarillo a la derecha de quien baja, con ménsulas. Arriba sigue horizontal sobre la losa y baja en un poste junto al extremo del antepecho (foto 08); abajo remata contra la pared.

### Vestíbulo (360 GS__0011)
- Piso de concreto, techo a 2,6 m.
- Puerta de malla con franjas de peligro y rótulo «PE-3».
- Letreros genéricos: «CUIDADO», espacio confinado, casco, índice de protección personal.
- **La puerta está en la pared ESTE:** en la 360 queda ~114° a la derecha de quien mira escalera arriba.
- **Coherencia con el video:** el mapa del pasillo (2,3 s) muestra el SUR a la derecha, así que cuelga en la pared este de la galería. El del juego también.

### Galería (video 10_VIDEO_RECORRIDO_TUNEL_PE3 y 360 GS__0010…0031)
- Pasillo recto norte-sur de 2,0 × 2,6 m.
- Paredes blancas con zócalo azul.
- Piso de concreto gris pintado con líneas amarillas. Chapa estriada solo en los nichos de máquinas.
- Bajo el techo: tuberías amarilla y roja con soportes, bandeja de cables galvanizada y fluorescentes cada 4,2 m.
- Equipamiento: letreros EXIT, extintores, cajas eléctricas y teléfono.
- Mapa de evacuación ilustrativo, sin numeración de equipos.
- Nichos cada 7 m con maquetas genéricas: motor y reductor, gabinete de acero inoxidable, unidad hidráulica y tableros.

### Por qué la galería está en x 50,9–52,9
- Al este, bajo la vía de retorno, el relieve del terreno sube dentro del muro: de −30 a 19,6 m entre x 50,3 y 53,3.
- Si la galería se hubiera puesto más al este, ese talud habría aparecido dentro de ella. En la primera prueba (x 52–54) cruzaba el pasillo y bloqueaba el paso y la cámara.
- Con el pasillo en 50,9–52,9, el relieve queda al menos 2,8 m bajo el piso.
- Los nichos van solo del lado oeste (x 48,5–50,9), lejos del agua de la cámara (física hasta x 45,68 y malla hasta 46,18).

### Tramo modelado
- Z −100…−24.
- Termina en puertas de malla cerradas con el letrero «CUIDADO · continúa la galería».

## Fase 5 · PC-4 (muro central)

- **Mismo sistema de PE-3** (`src/world/galerias.js`, tabla `TUNNELS`).
- **Escalera:**
  - z −29,7…−24,5, x −3,6…−2,0;
  - desciende hacia la caseta de control, como en la foto 07;
  - testero de 2,3 m (foto 07).
- **Ubicación frente al satélite:**
  - losa z −30,3…−23,75 frente a −30,3…−23,6 medidos;
  - en x, la losa llega a −1,25 frente a −1,2 medido;
  - los antepechos quedan fuera del gálibo de las locomotoras de la vía central.
- **Galería:**
  - x −1,4…0,6, z −100…−21,5;
  - termina 0,5 m antes de los fosos de maquinaria de M1;
  - nichos a ambos lados.
- **Antes:** la 5.0 no tenía PC-4. En el primer borrador de la v1.5 estaba 1,3 m más al norte y con la escalera dentro del gálibo de la locomotora central.

## Fase 6 · Integración

**Muros:** `locks.js` recorta los sólidos de los muros con los huecos de escalera, vestíbulo, vano, galería y nichos (resta de cajas). Los colisionadores de los muros siguen a la geometría real.

**Revestimiento:**
- Caras interiores pintadas, con vanos automáticos donde un recinto toca a otro.
- Separación de 1,2 cm del concreto, sin parpadeo.

**Iluminación interior:**
- Materiales con emisión suave y fluorescentes emisivos.
- No se agregaron luces dinámicas, por rendimiento.

**Física del jugador:**
- **Tope de techo:** al saltar en la galería (techo 18,2 m) la cabeza ya no atraviesa el techo; sin el tope habría llegado a 18,3 m (salto de 0,9 m). Solo frena el salto; nunca empuja hacia abajo.
- **`spawn()` (rescate y tecla R):** primero busca el suelo cerca de la cota pedida. Antes, un punto seguro dentro de la galería devolvía al jugador al coronamiento, 3,9 m arriba.

**Sin cambios:** cámara, minimapa, menús e interfaz. En el recorrido cinematográfico solo la toma «Caseta de control de 1913» se movió 10 m al norte, con la caseta. El nombre de versión del menú pasa a «1.5».

## Fase 7 · Pruebas

Detalle en `Documentacion/PRUEBAS_v1_5.md`.

**Prueba nueva:** `pruebas/prueba_galerias.mjs`, con la física real a 20, 60 y 144 FPS. Recorre:
- acercarse a la caseta y bajar la escalera;
- cruzar la puerta y recorrer la galería hasta las dos puertas cerradas;
- chocar con las paredes y con la maqueta de un nicho;
- saltar bajo el techo;
- comprobar las cámaras en 1.ª y 3.ª persona;
- volver a subir.

**Herramienta de desarrollo:** `pruebas/sonda.mjs` evalúa expresiones dentro del juego cargado.

**Rendimiento** (misma sesión, sin límite de cuadros, 28 vistas): FPS medio 150,8 en la 5.0 y 150,5 en la v1.5; llamadas de dibujo +3,1 %; triángulos ±1 %. Optimización posible, no aplicada: ocultar el interior de las galerías cuando la cámara está lejos.

## Limitaciones y pendientes

- **Caseta:** su cuerpo (34 × 11 m) sigue siendo ~10 % mayor que el techo medido (33,9 × 13,1 m con aleros). Solo se corrigió la posición.
- **Galerías:**
  - son tramos de ~76–78 m de galerías que en la realidad siguen; terminan en puertas cerradas;
  - no se modelaron las otras salidas (PE-2, PE-4, PC-3, PC-5), que solo aparecen en el mapa ilustrativo;
  - las alturas de techo, el ancho de los nichos y las maquetas son [EST];
  - letreros genéricos y sin teléfonos, numeración ni procedimientos reales.
- **Lado de la galería de PE-3:** se dedujo de la 360 y del mapa del video. Su posición exacta en planta es [EST].
- **Equipos del muro central:** el uso y la altura son estimados. Lo medido es la planta.
- **Bolardos:** en la foto 15 parecen claros y en el juego son negros. No se cambiaron porque la referencia no alcanza para todo el complejo.
- **Minimapa:** sin destinos para PE-3 y PC-4. Sus rótulos se encimarían con «Caseta de control» en el zoom local.
