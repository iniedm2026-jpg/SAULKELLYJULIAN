# Referencias usadas en la V3, con fechas y licencias

Distinción de fechas: la **fecha de captura** (cuándo se tomó la imagen o el dato) es distinta del año de copyright del pie de una página web. Aquí siempre se indica la de captura o publicación del dato cuando se conoce.

## 1. Fuentes de medición del sitio (las que cambian geometría)

| Fuente | Qué aporta | Fecha | Licencia / uso | Dónde se usa |
|---|---|---|---|---|
| Imagen satelital **Esri World Imagery**: Vantor/Maxar WorldView-2, release "Raster Basemaps 2025.R11". Exactitud absoluta 8,47 m y resolución 0,5 m según los metadatos del servicio. | Posición de compuertas, muros, aletas, caseta, Centro de Visitantes, IMAX, escalinata, carpas, río; colores de techos; cobertura del suelo. | **Captura 2025-06-30** | Solo como referencia de medición; la imagen **no** se incluye en el juego. La lámina `Capturas_V3/planta/PLANTA_V2_satelite_V3.jpg` la muestra con atribución, para uso interno. | `herramientas/datos_sitio.py`, `src/core/config.js` [SAT] |
| **OpenStreetMap** (API 0.6) | Contornos de agua (lago, canal de acceso de Cocolí, costa del cauce al Pacífico, lagunas), represa del vertedero, 337 edificios, 443 calles y caminos (incluida la vía férrea) y 42 estacionamientos. | Extracto del **2026-11-20**; incluye ediciones de varias fechas, no verificadas una a una. | © OpenStreetMap contributors, **ODbL 1.0**. Atribución obligatoria; los datos derivados (`src/world/data/sitio.js`) quedan bajo ODbL. | `herramientas/fuentes/osm_miraflores_2026-11-20.osm` → `src/world/data/sitio.js` |
| **AWS Terrain Tiles** (formato terrarium, z14) | Relieve de las colinas. | Mosaico de fuentes. En Panamá es principalmente **SRTM (febrero de 2000)**: **no** refleja el canal de acceso de Cocolí (2016) ni obras recientes, y mide la copa de los árboles. | Datos abiertos (AWS Open Data; atribución a SRTM/NASA y demás fuentes del conjunto). | `herramientas/fuentes/dem_terrarium_z14/` → `sitio.js` (con corrección de dosel y aplanado del sitio) |
| Fotos del usuario | Fachadas de la caseta y del CVM, pavimentos, vías, tapas y compuertas. | **2026-10-06** (V2) | Del usuario | V2, conservado en V3 |

## 2. Fuentes oficiales y documentales (datos y alzados)

El detalle de cada dato está en `INFORME_INVESTIGACION_V3.md`, con URL, fecha y confianza (OFICIAL / DOCUMENTAL / SECUNDARIA). Los principales:

- **ACP, "Design of the locks"** (pancanal.com; página publicada en 2021): cámaras de 110 × 1000 pies, hojas de 64 × 7 pies, compuertas inferiores de Miraflores de 82 pies, terminación en mayo de 1913.
- **Official Handbook of the Panama Canal (1915)**: desnivel de 54⅔ pies, represa de tierra al oeste y vertedero de concreto de 500 pies al **este** con 8 compuertas. Esto confirma que el vertedero de V1/V2 estaba del lado equivocado.
- **Galería oficial visitcanaldepanama.com** (fotos subidas en julio de 2023): vista aérea del 2023-05-30 del CVM, el IMAX y la caseta, y la terraza del 2023-07-25.
- **Fotos de la ACP**: 2024-02-25, mirador de anillos inaugurado ese día (según TVN); 2025-04-24, IMAX.
- **Prensa**: IMAX abierto el 27-feb-2019 (La Estrella / La Prensa) y modernización del CVM hasta finales de 2026 (ACP, 31-dic-2025).
- **HAER CZ-1** (Library of Congress, fotos de 2001): no tiene planos medidos de Miraflores. **No hay planos acotados públicos**, así que todas las medidas de detalle siguen siendo estimadas.

Las fotos oficiales se consultaron como referencia visual y **no** se incluyen en la entrega.

## 3. Recursos incluidos en el juego

| Recurso | Procedencia | Condiciones |
|---|---|---|
| Logotipo del Canal de Panamá (`src/assets/logo_canal_de_panama.png`, 600×600 con transparencia) | Archivo del usuario: `Downloads/Autoridad del Canal de Panama Logo Download png.png` | Marca de la ACP, usada sin modificar en la pantalla de carga, el menú, la caseta y la entrada del IMAX. **Pendiente de que el usuario confirme que es el original que quería entregar.** |
| three.js 0.170, esbuild 0.24 | npm | MIT |
| Texturas | Generadas por código (`src/world/textures.js`) | Propias, sin recursos externos |
| Datos del sitio (`sitio.js`) | OSM + Terrain Tiles + clasificación propia | ODbL para la parte de OSM (ver §1) |

No se extrajo ningún recurso de juegos comerciales.

## 4. Orientación y sol

- Rumbo del eje de las esclusas hacia el lago: **315,9° (−44,1°)**, medido en los ejes OSM de ambas vías y comprobado en la reproyección satelital (V1/V2 usaban −28°).
- Posición del sol calculada con el algoritmo solar de NOAA (simplificado) para 8,997° N, 79,592° O, UTC−5, el 6 de octubre (fecha de las fotos):

| Momento | Hora | Elevación | Rumbo |
|---|---|---|---|
| Amanecer | 06:35 | 6° | 96° |
| Mañana | 08:50 | 39° | 104° |
| Mediodía | 12:00 | 75,6° | 174° |
| Tarde | 15:45 | 34° | 257° |
| Atardecer | 17:40 | 5,6° | 264° |
