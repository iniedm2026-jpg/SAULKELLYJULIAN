# MIRAFLORES LOCKS V4 · Corrección geográfica (2026-11-23)

La V4 parte de una copia de la V3, que sigue intacta en `..\MIRAFLORES_JUEGO_V3`. Se conservaron sin cambios el renderizador, la resolución de las texturas, las sombras, la distancia de visión, los niveles de calidad, las compuertas, los enclavamientos, las locomotoras y los tránsitos. Se cambiaron la geometría y la posición de lo que no coincidía con la realidad.

Fecha objetivo: 23-nov-2026. Fuentes y fechas en `Documentacion/REFERENCIAS_V4.md`.

## 0. Método

1. **Marco geográfico.** Es el mismo de la V3:
   - origen en el punto medio de las compuertas centrales;
   - eje −Z con rumbo 315,9°;
   - transformación desde latitud y longitud documentada en `herramientas/datos_sitio.py`.

   OpenStreetMap, el relieve y la imagen satelital se convierten a ese marco con la misma transformación.
2. **Referencia de imagen más reciente disponible.** Es la WorldView-2 del 2025-06-30, 0,5 m/px, la misma de `PLANTA_V2_satelite_V3`.
   - Se revisó Esri Wayback hasta su versión del 2026-11-18: para esta zona no hay imágenes posteriores.
   - En esa versión, las esclusas inferiores y el viaducto usan una toma del 2025-05-09.
   - Google Earth, Google Maps, Bing, Maxar, Airbus y Copernicus no se consultaron para extraer imágenes. Ver REFERENCIAS §4.
3. **Comparación automática por sectores** (nuevo):
   - Qué compara: la vista cenital ortográfica del juego (`pruebas/cenital_sectores.mjs`) frente al satélite reproyectado al mismo marco y escala (`herramientas/comparar_planta.py`).
   - Sectores (`pruebas/sectores.json`): planta completa, rejilla de 12 sectores de 500 × 450 m y 4 detalles (vertedero, viaducto, Centro de Visitantes y talleres del sur).
   - Láminas `CMP_*`: satélite, juego, mezcla al 50 % y bordes del juego sobre el satélite.
   - Láminas `AD_*`: V3, V4 y satélite con la misma cámara.
   - Las correcciones se marcan con círculos rojos (`herramientas/marcas_v4.json`).
   - Ciclo: comparar, corregir y volver a generar. Las láminas finales están en `Capturas_V4/comparacion/`.
4. **Validación oblicua.** Se capturaron vistas en perspectiva con la misma cámara en la V3 y la V4: vertedero, poza, puentes, viaducto, vista general, norte, sur y Centro de Visitantes. Están en `Capturas_V4/antes_despues/LAMINA_*.jpg`.

## 1. Diferencias encontradas y corregidas (de mayor a menor importancia)

| # | Elemento | V3 | Realidad (fuente) | V4 |
|---|---|---|---|---|
| 1 | **Orientación del vertedero** | Extremos intercambiados en z: la represa quedaba espejada, unos 42° girada respecto al eje real, con los extremos desplazados 50 m y metida en el lago y la orilla. | Eje OSM "Miraflores Dam" (way 69545432) de (104,5; −468,6) a (234,9; −519,0). El extremo este está 50 m más al norte. Confirmado en la imagen del 2025-06-30. | Eje OSM exacto. Prueba automática de posición y dirección. |
| 2 | **Estructura del vertedero** | 8 compuertas de segmento, cresta a 10,6 m, paramento escalonado y losa que sobresalía en tierra. | USACE TR 2-667 (1965): "gravity ogee section with crest at elevation 38.67 [ft]", "eight 45-ft-wide bays with vertical-lift gates", paramento con radio de 38 pies tangente a −15 pies, sin cuenco amortiguador en 1962. Imagen 2025: 7 pilas intermedias a unos 17,5 m con una caseta oscura de izado del lado del lago y puente de servicio de unos 6 m. | Cimacio WES de 11,79 m hasta −4,57 m. 8 vanos de 13,7 m. Compuertas de izaje vertical con vigas. 7 pilas de 3,8 m con tajamar. 7 casetas de izado. Puente de servicio con barandas. Estribo este con caseta. |
| 3 | **Poza de disipación** | Canal angosto (~50 m). Donde hay agua se dibujaba tierra. | Imagen 2025: poza de unos 130 × 150 m entre la presa, una orilla oeste recta de concreto y otra orilla este recta, con salida al sur bajo los puentes de servicio. | Contorno digitalizado (±3 m) al nivel del agua de cola. |
| 4 | **Lago al pie de las compuertas** | La malla de agua (celdas de 10 m) podía cubrir el cimacio aguas abajo. | El lago termina en las compuertas. | Recorte exacto en el sombreado del agua del lago, sobre la línea de compuertas. |
| 5 | **Viaducto del antiguo puente giratorio** (el "cruce inferior" de la planta) | No existía. | OSM way 839514981 ("Puente Giratorio de Miraflores", abandoned:highway, access=no; nota: "Solamente queda este viaducto") y contorno 1571475991. ACP 26-nov-2018: se inicia el desmantelamiento del puente giratorio de 1942 en la entrada sur. Imagen 2025: viaducto curvo de unos 520 m. | Viaducto de 520 m sobre el eje OSM: tablero de 9,6 m, vigas, pretiles, pilas de dos columnas con viga cabezal y estribos. Clausurado en ambos extremos. Se puede caminar sobre él. **No** se dibuja el tramo giratorio sobre las esclusas, porque ya no existe. |
| 6 | **Puentes de calle** | Una cinta genérica bajo la calzada. | OSM bridge=yes: dos puentes de servicio paralelos sobre la salida de la poza (85686958 y 1280703669) y otros más pequeños. | Tablero, vigas, pretiles, pilas y estribos con la misma rasante que la calzada. Se puede caminar sobre ellos. |
| 7 | **Calle del dique de Cocolí** | No aparecía. | OSM 1113747655 (calle de servicio de unos 5 km sobre el dique entre el canal de acceso de Cocolí y el lago), visible en la imagen. | El generador recorta las vías largas a la región en lugar de descartarlas por su centroide. Aparecen 4 vías más. |
| 8 | **Lagunas del humedal al oeste de las esclusas superiores** | No aparecían. | Agua oscura en la imagen 2025 dentro del humedal OSM 837207295, que OSM no marca como agua. | 2 lagunas digitalizadas (±3 m) con nivel del relieve. |
| 9 | **Cobertura del suelo** | Los patios industriales de grava gris (planta eléctrica, talleres) se pintaban como tierra laterítica marrón. | Imagen 2025: grava y patios grises. Laterita roja intensa en el talud del dique. | Nueva clase "grava/patio gris" (5) y "laterita intensa" (7). Lo observado como laterita o pavimento prevalece sobre los polígonos OSM de césped. |
| 10 | **Techos de las viviendas del sureste** | Grises: quedaban fuera del mosaico z18 usado para el color. | Teja roja (imagen 2025). | Se usa el mosaico z16 como respaldo para el color de cubierta. |
| 11 | **Fachadas de edificios auxiliares** | La textura se repetía cada metro: una ventana por metro, con aspecto de bloque de apartamentos. | Edificios de 1 a 3 plantas de la antigua Zona del Canal, y galpones. | Una ventana por crujía de unos 3,2 × 3,4 m en los edificios con teja y ventanas espaciadas en los galpones de cubierta metálica. |
| 12 | **Terreno en los extremos del vertedero** | Asomaba entre las pilas. | Concreto continuo entre estribos. | Terreno rebajado bajo la huella de la represa. |
| 13 | **Nombre del cauce bajo el vertedero** | Se presentaba como "río Cárdenas". | OSM ubica el "Río Cárdenas" más al sur y al este (alcantarilla bajo la Av. Omar Torrijos). No se verificó que sea el mismo cauce. | En el juego se llama "cauce de salida del vertedero". |

**Revisado y sin cambios, porque coincide con el satélite dentro de unos ±3 m:**
- esclusas, cámaras, muros y compuertas;
- muro guía norte y sur;
- Centro de Visitantes e IMAX;
- edificios de techo rojo del sur;
- tanques esféricos y de la planta eléctrica;
- vías de retorno de las locomotoras (OSM x ±80 m, visibles en la imagen);
- canal de acceso de Cocolí;
- laguna grande del oeste;
- red vial principal.

## 2. Calidad visual

No se redujo ninguna configuración gráfica. Se agregó detalle real:
- vertedero con su sección;
- puentes y viaducto con estructura;
- fachadas a escala;
- cobertura de suelo más fiel.

**Rendimiento** medido en la misma sesión y el mismo equipo, sin límite de cuadros, en las mismas 6 vistas:

| Calidad | V3 | V4 |
|---|---|---|
| Bajo | 246–516 FPS | 258–457 FPS |
| Medio | 180–278 FPS | 186–281 FPS |
| Alto | 172–239 FPS | 172–255 FPS |
| Ultra | 144–207 FPS | 144–207 FPS |

Con sincronización vertical, 60 FPS estables en los 4 niveles. La carga del mundo es 0,23 s más lenta (6,0 s frente a 5,8 s). Detalle en `Documentacion/RENDIMIENTO_V4.md`.

## 3. Juego

- **Vistas de referencia:** 2 nuevas, "Vertedero desde la poza de disipación" y "Viaducto del antiguo puente giratorio". Ahora son 11.
- **Recorrido guiado:** un tramo nuevo sobre el viaducto. El pie de foto del vertedero se corrigió a compuertas de izaje vertical.
- **Colisiones:** el viaducto y los puentes se pueden caminar, con pretiles y pilas.
- **Pruebas:** 4 comprobaciones automáticas nuevas: orientación del vertedero, niveles a cada lado de la presa con el recorte del lago, caminar sobre el viaducto y construcción de puentes y viaducto. Total: 45 superadas.

## 4. Archivos modificados o nuevos

**Código:**
- `src/world/bridges.js` (nuevo)
- `src/world/data/puentes.js` (nuevo)
- `src/world/buildings.js` (vertedero, fachadas)
- `src/world/terrain.js` (eje del vertedero, excavación, clases de color 5 y 7)
- `src/world/water.js` (recorte del lago)
- `src/world/roads.js` (la estructura de los puentes pasa a `bridges.js`)
- `src/world/vegetation.js` (exclusión en puentes, clases nuevas)
- `src/player/refviews.js`, `src/player/cameras.js`
- `src/main.js`, `src/ui/ui.js` (Versión 4.0)

**Datos:**
- `herramientas/datos_sitio.py` (poza, lagunas, recorte de vías, respaldo de techos, clases de cobertura)
- `src/world/data/sitio.js` (regenerado; calles, edificios, estacionamientos y relieve sin otros cambios)

**Validación:**
- `pruebas/cenital_sectores.mjs`, `pruebas/sectores.json`
- `herramientas/comparar_planta.py`, `herramientas/marcas_v4.json`
- `pruebas/vistas_v3.mjs` (vistas V4), `pruebas/prueba_e2e.mjs`, `pruebas/rendimiento.mjs`
- `herramientas/lamina_antes_despues.py`, `pruebas/grabar_recorrido.mjs`

## 5. Aproximaciones e incertidumbres (V4)

**Viaducto**
- La planta es OSM y satélite.
- Son [EST], porque no hay planos públicos: la rasante (18 m, unos 5–6 m sobre la explanada inferior), las luces (22 m), la sección y el tipo de pilas.
- La rasante se eligió para dejar paso a las tres calles de servicio que, según OSM, cruzan por debajo cerca de ambos extremos.
- No se modeló una franja con patrón de escalera de unos 4 m en el lado sur del tablero (x 163–250), visible en la imagen, porque no se pudo identificar qué es.

**Vertedero**
- La corona de las compuertas (18,8 m) se tomó del texto "EL 61.67" de la lámina 1 del USACE, legible sin contexto.
- Son [EST] las casetas, la cota del puente de servicio y la caseta del estribo este.
- No se sabe si se construyó el cuenco amortiguador recomendado en 1962. Solo se dibuja el plano horizontal a −15 pies.
- La barrera flotante frente al vertedero, visible en 2025, no se modeló porque es un elemento móvil.

**Poza y cauce de salida**
- El agua de cola se fija en 0 m: se ignora la marea del Pacífico.
- No se modeló la vegetación acuática de la poza, la zona rojiza de la imagen.
- El cauce aguas abajo mantiene la forma digitalizada de la V3, con anchos aproximados (±10 m). En la imagen es más ancho y tiene brazos entre z −150 y +500.

**Lagunas y cobertura**
- Lagunas digitalizadas con ±3 m.
- La cobertura usa celdas de 10 m desde una imagen de 2,4 m/px: las mezclas de pasto seco y tierra se resuelven a favor de OSM.

**Centro de Visitantes**
- La ACP anunció obras de modernización hasta finales de 2026 (31-dic-2025).
- No hay imágenes posteriores a junio de 2025, así que el estado de noviembre de 2026 puede diferir y no se inventaron cambios.

**Siguen vigentes** las aproximaciones de `CAMBIOS_V3.md` §3.

## 6. Pendientes

- Cauce de salida con su forma y brazos reales, y vegetación acuática de la poza.
- Oclusión ambiental y sombras en cascada, igual que en la V3: chocan con el búfer de profundidad logarítmico.
- Verificación manual:
  - doble clic en el `.bat`;
  - bloqueo del ratón y Esc;
  - audio;
  - otros equipos y GPU.
