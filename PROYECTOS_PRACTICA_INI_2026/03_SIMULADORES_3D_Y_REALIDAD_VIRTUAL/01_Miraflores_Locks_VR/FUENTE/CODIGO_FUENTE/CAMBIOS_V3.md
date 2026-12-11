# MIRAFLORES LOCKS · V3: qué cambió, por qué y con qué evidencia

La V3 parte de una copia de la V2 (`MIRAFLORES_JUEGO_V2`, que no se modificó). Mantiene el motor (three.js 0.170, HTML autocontenido sin servidor), las compuertas, sus enclavamientos, las locomotoras con registro de vías y los tránsitos de ejemplo.

El cambio principal es de **fidelidad espacial**. La V1 y la V2 se construyeron con imágenes del modelo anterior y fotos a ras de suelo, sin planta de referencia. En la V3 el sitio se midió sobre una imagen satelital del **2025-06-30** y sobre OpenStreetMap, ambos reproyectados al marco del juego. Esa comparación reveló errores de ubicación y de escala que se corrigieron primero.

Fuentes, fechas y licencias: `Documentacion/REFERENCIAS_V3.md`. Datos oficiales con su nivel de confianza: `Documentacion/INFORME_INVESTIGACION_V3.md`.

## 1. Diferencias encontradas entre la V2 y el lugar real, y cómo se resolvieron

| # | Elemento | V2 | Realidad (evidencia) | V3 |
|---|---|---|---|---|
| 1 | Orientación del eje | −28° | 315,9° / −44,1° (OSM y satélite) | Corregida: sol y brújula coherentes con la orientación real |
| 2 | Compuertas superiores (pivotes) | z −363 / −337 | −350,5 / −321,5 (pares cerrados visibles en el satélite) | Corregidas |
| 3 | Compuertas centrales | ±17 (34 m entre pares) | ±12,5 (25 m) | Corregidas |
| 4 | Compuertas inferiores | 337 / 363 | 335,5 (visible); el segundo par no se distingue | 335,5 / 361 [EST] |
| 5 | Muros laterales | de −405 a 385, aletas cortas a 45° | de −505 a 420, aletas que se abren 17 m (norte) y 33 m (sur) | Corregidos |
| 6 | Muros guía centrales | ±720 | punta norte −880, punta sur +830 | Corregidos |
| 7 | Caseta de control | centrada entre los pares centrales, 29 m | techo de 37,5 m (con aleros) al sur del punto medio: cuerpo z 0..34 | Reubicada y alargada; pasaje de la vía central de 34 m |
| 8 | Rampa de las locomotoras | z 21..81 | debe empezar después de la caseta | z 38..98 [posición deducida, EST] |
| 9 | Centro de Visitantes | 68 m más al norte y 26 m más lejos del muro | x 62–106, z −60..24 (huellas OSM, satélite, foto 110435) | Trasladado completo (geometría y colisiones); se conserva el diseño de la V2 basado en las fotos |
| 10 | Teatro IMAX (2019) | no existía | volumen curvo con vestíbulo de vidrio al sur-este del CVM | Nuevo |
| 11 | Escalinata con paneles, carpas, explanadas pavimentadas | no existían | retícula oscura y carpas blancas en el satélite y la foto ACP 2025 | Nuevas |
| 12 | Mirador de anillos (2024) | lejos, al norte | al norte del ala gris del CVM | Reubicado: anillos en z −100 / −80 |
| 13 | Vertedero | al **oeste** (error) | al **este** de la entrada norte; represa de 140 m con 8 compuertas (OSM; Handbook 1915) | Nuevo vertedero en su lugar, con pilas, compuertas de segmento y puente |
| 14 | Río | un cauce estrecho inventado al oeste | río Cárdenas al **este**, entre manglares; al oeste está el canal de acceso de Cocolí (~500 m de ancho, nivel ~26 m) con su dique | Agua real: lago, canal de acceso, río, lagunas, tinas de Cocolí |
| 15 | Relieve | ruido procedural | colinas reales | Relieve del modelo de elevación (SRTM vía Terrain Tiles), con corrección del dosel |
| 16 | Explanadas | grandes losas rectangulares de césped con taludes verticales | terreno, calles, estacionamientos y edificios | Se eliminan las losas: el terreno forma plataformas junto a los muros |
| 17 | Calles y estacionamientos | 4 trazados aproximados y 1 estacionamiento | red real | 443 vías (incluida la férrea) y 42 estacionamientos desde OSM, con autos en filas |
| 18 | Edificios del entorno | taller inventado, silueta de Pedro Miguel sin verificar | 337 edificios con huella real | Edificios OSM con altura estimada y color de techo del satélite; se retiran el taller y la silueta de Pedro Miguel |
| 19 | Vegetación | densidad por ruido | bosque, césped, suelo desnudo y construido reales | Distribución según la cobertura clasificada; manglar más bajo junto al río |

## 2. Cambios por archivo

- **`src/core/config.js`**
  - Nuevas posiciones `Z`, aletas (`WINGS`), caseta (`CONTROL_HOUSE`), `POI` y `GEO.axisBearingDeg = −44.1`.
  - Nivel del canal de acceso de Cocolí (`LEVEL.pac`).
  - Cada valor lleva su etiqueta [SAT], [ACP] o [EST].
- **`src/world/site.js`** (nuevo): decodifica `data/sitio.js` y ofrece consultas sobre:
  - relieve;
  - cuerpos de agua, con un campo de distancias a la orilla;
  - cobertura del suelo;
  - calles, estacionamientos y edificios;
  - zona de las esclusas.
- **`src/world/data/sitio.js`** (generado, 271 kB): lo produce `herramientas/datos_sitio.py` a partir de las fuentes de `herramientas/fuentes/`.
- **`src/world/terrain.js`**: altura =
  1. relieve real, menos 7 m de dosel donde hay bosque [EST];
  2. plataforma a la cota del coronamiento junto a los muros;
  3. explanadas planas del CVM e IMAX (19,4 m) y de los estacionamientos;
  4. lecho y riberas según la distancia a cada cuerpo de agua, con pendiente limitada.

  El color del terreno sale de la cobertura real. Se eliminan las losas de explanada.
- **`src/world/water.js`**: superficies del lago (16,5 m), del canal de acceso (26 m), del cauce al Pacífico y río (0 m) y de las lagunas (nivel estimado por el relieve), generadas desde la máscara. Cada una tiene su color: el lago es pardo-oliva turbio, como en el satélite.
- **`src/world/roads.js`**: calles, vía férrea, puentes y estacionamientos desde OSM, explanadas pavimentadas del CVM e IMAX y autos en filas.
- **`src/world/buildings.js`**:
  - CVM trasladado con todos sus colisionadores (`offsetCol`).
  - Mirador de anillos reubicado.
  - Nuevos: IMAX, escalinata, carpas, vertedero y edificios auxiliares de OSM (rectángulo mínimo, techo a cuatro aguas en los de teja, tanques).
  - Logotipo original en la caseta y en la entrada del IMAX.
- **`src/world/vegetation.js`**:
  - Reparto por cobertura real.
  - Árboles cercanos con núcleo macizo más una envoltura de tarjetas de follaje con transparencia, para siluetas irregulares.
  - Manglar más bajo junto al río.
- **`src/world/textures.js`**: textura de racimo de hojas generada por código (`leafCluster`).
- **`src/world/materials.js`**: materiales del entorno (arena del CVM e IMAX, muro cortina, montantes, carpas, paneles, techos, tanques, tierra) y follaje de tarjetas iluminado igual por ambas caras.
- **`src/world/locks.js`**: aletas norte y sur con la abertura medida; colisionador de la aleta según su ángulo real.
- **`src/world/sky.js`**: sol calculado para el 6 de octubre (§4 de `REFERENCIAS_V3.md`).
- **`src/render/renderer.js`**: mapeo tonal **Khronos PBR Neutral** en lugar de ACES, con +15 % de exposición.
  - Se compararon ACES, AgX y Neutral en las mismas vistas.
  - Neutral conserva los colores de los materiales y da un cielo tropical más natural.
  - AgX quedaba lavado y ACES desplaza los tonos hacia lo cálido.
- **`src/main.js`**:
  - **Simulación a paso fijo de 1/60 s**: compuertas, agua, tránsito y locomotoras van a la misma velocidad a cualquier FPS.
  - Tiempos de carga por etapa registrados en consola.
  - Acción "Vistas de referencia".
  - Brújula con la orientación real.
- **`src/player/player.js`**: física al caminar con subpasos de ≤ 1/30 s, para que caminar, saltar y colisionar sea igual con pocos FPS.
- **`src/player/refviews.js`** (nuevo) y **`src/ui/ui.js`**:
  - Menú **Vistas de referencia** con 9 cámaras en los mismos ángulos que las fotos (usuario 2026, galería oficial 2023, ACP 2024 y 2025) y una planta cenital para comparar con el satélite.
  - Logotipo en la carga y el menú.
  - "Versión 3.0".
- **`src/player/cameras.js`**: recorrido guiado actualizado; incluye el CVM con el IMAX, el vertedero y el lago con el canal de Cocolí.
- **`herramientas/construir.mjs`**: incrusta PNG como data URL (logotipo).
- **`pruebas/`**: nuevos `vistas_v3.mjs`, `capturar_vistas.mjs`, `cenital.mjs`, `rendimiento.mjs` y `grabar_recorrido.mjs`. Se adaptaron `prueba_e2e.mjs` (caseta, rampa, compuertas) y `cdp.mjs` (`ML_UNCAP=1` para medir sin el límite de 60 Hz).

## 3. Qué sigue siendo aproximado (sin planos acotados públicos)

- **Medidas de detalle:** alturas de los muros, cotas de los pisos, perfil de la rampa, alturas de los edificios del CVM e IMAX y de los edificios auxiliares, sección del vertedero y ancho de las pilas son [EST]. Las posiciones en planta se leyeron con unos ±1,5 m relativos, con exactitud absoluta de la imagen de 8,5 m.
- **Segundo par de compuertas inferiores:** no se distingue en la imagen; se puso a 25,5 m del primero, como el par central.
- **Rampa de las locomotoras:** su posición es deducida (debe empezar al sur de la caseta); su pendiente real no se pudo verificar. La ACP habla de "45 grados" y otra fuente de 1:2, ninguna confirmada.
- **Caseta de control:** se midió en planta con paralaje (techo desplazado ~5 m en la imagen). La fachada oeste y el extremo sur siguen supuestos (como en la V2).
- **CVM:** se trasladó el diseño de la V2 (proporciones según las fotos de 2026). Su ancho real (~42 m) es algo mayor que el modelado (~36 m) y el edificio está en obras hasta finales de 2026.
- **IMAX:** la altura del tambor (22 m) y del vestíbulo (15,5 m) es estimada; la pantalla y el interior no se modelan.
- **Edificios auxiliares:** altura y tipo de techo estimados; ventanas genéricas (textura), sin fachadas verificadas.
- **Relieve:** SRTM es del año 2000 y mide la copa de los árboles; se aplicó una corrección media de 7 m. Las obras posteriores (canal de Cocolí y su dique) se derivan del agua de OSM y de una ribera mínima a nivel +0,45 m, no de un relieve medido.
- **Niveles de agua:**
  - Lagunas: estimados por el relieve circundante.
  - Tinas y cámaras de Cocolí: 12 m genéricos.
  - Canal de acceso: 26 m.
- **Cobertura del suelo:** clasificación automática por color (bosque, césped, tierra, construido); hay errores en nubes, sombras y suelos anaranjados.
- **Río Cárdenas:** su cauce se digitalizó a mano (±10 m), porque OSM no cierra su orilla oeste.
- **Fuera de ±1,6 × ±2,4 km** no hay datos de agua ni de cobertura (se usan bandas analíticas). La ciudad del horizonte sigue siendo una silueta aproximada.

## 4. Pendiente o no realizado (con motivo)

- **Oclusión ambiental (GTAO/SAO):** incompatible con el búfer de profundidad logarítmico que evita el parpadeo a varios kilómetros; requeriría cambiar la arquitectura de profundidad.
- **Sombras en cascada (CSM):** entran en conflicto con los materiales modificados por shader. La sombra sigue siendo un mapa único que acompaña a la cámara.
- **Texturas fotográficas PBR (CC0) y Puente de las Américas en el horizonte:** sin tiempo para hacerlas bien; las texturas siguen generadas por código.
- **Cambio de motor (Unreal 5 o Unity 6 están instalados en este PC):** no se hizo. Perdería el HTML autocontenido que funciona sin instalación y obligaría a rehacer todo el sistema de compuertas, tránsito y pruebas. La mejora visual posible no justificaba ese riesgo en esta entrega.
