# Referencias V4 (consultadas el 2026-11-23, salvo que se indique otra fecha)

Siguen vigentes las referencias de `REFERENCIAS_V3.md`. Aquí se listan las fuentes nuevas o actualizadas para la V4.

Los tipos de fecha se distinguen así:
- **captura**: cuándo se tomó la imagen;
- **publicación**: cuándo apareció la página o el documento;
- **consulta**: cuándo se leyó.

## 1. Imágenes satelitales

**Esri World Imagery**
- Imagen: Vantor/Maxar WorldView-2 "Vivid Advanced", 0,5 m/px.
- **Captura: 2025-06-30** (SRC_DATE 20250630). Release "Raster Basemaps 2025.R11".
- Es la misma imagen de `PLANTA_V2_satelite_V3`.
- Uso: solo como referencia de medición. Las láminas que la incluyen llevan atribución y no deben redistribuirse.

**Esri Wayback**
- Configuración: https://s3-us-west-2.amazonaws.com/config.maptiles.arcgis.com/waybackconfig.json (199 versiones), consulta 2026-11-23.
- Las 11 versiones del 2025-11-20 al **2026-11-18** (WB_2026_R11) dan la misma captura del 2025-06-30 para las esclusas superiores y el vertedero.
- En la versión del 2026-11-18, las esclusas inferiores, el viaducto y el cauce usan una captura del **2025-05-09**.
- Conclusión: **no hay imagen de la zona posterior al 2025-06-30.**
- Servicio de metadatos: https://metadata.maptiles.arcgis.com/arcgis/rest/services/World_Imagery_Metadata_2026_r11/MapServer

## 2. Cartografía

**OpenStreetMap** (© OpenStreetMap contributors, ODbL 1.0)
- Extracto de la API 0.6 del 2026-11-20: `herramientas/fuentes/osm_miraflores_2026-11-20.osm`.
- Elementos usados en la V4:

| Elemento | OSM |
|---|---|
| Vertedero ("Miraflores Dam", waterway=dam) | way 69545432 |
| Viaducto del antiguo puente giratorio (bridge=yes, abandoned:highway=service, access=no) | way 839514981 |
| Contorno del viaducto (man_made=bridge, bridge=viaduct, añadido el 2026-10-24) | way 1571475991 |
| Calles de servicio que cruzan bajo el viaducto | 854941242, 263956805 y 85687452 |
| Puentes de servicio sobre la salida de la poza | 85686958 y 1280703669 |
| Calle del dique de Cocolí | 1113747655 |
| Humedal con las lagunas digitalizadas | 837207295 |
| Piletas de la potabilizadora | 1280737172 y 1280737173 |
| Vías de retorno de las locomotoras | 1201833025 y 1201833026 |

- El "Río Cárdenas" de OSM aparece al sur y al este (alcantarilla 854932615 bajo la Av. Omar Torrijos), no bajo el vertedero.

**Relieve:** AWS Terrain Tiles (SRTM y otras fuentes abiertas), igual que en la V3.

## 3. Documentos técnicos y oficiales

**USACE/WES Technical Report 2-667, *Spillway Modifications, Miraflores Dam, Panama Canal Zone*** (enero de 1965; ensayos de 1962). Capa de texto del PDF en Wikimedia Commons: https://upload.wikimedia.org/wikipedia/commons/3/3d/Spillway_modifications,_Miraflores_Dam,_Panama_Canal_Zone-_Hydraulic_model_investigation_-_USACE-p266001coll1-1846.pdf
- Citas:
  - "gravity ogee section with crest at elevation 38.67, and is composed of eight 45-ft-wide bays with vertical-lift gates"
  - "terminated by a 38-ft radius which brings the toe tangent to a horizontal plane at elevation -15. No stilling basin is provided."
  - "When the spillway was constructed (in 1917)"
  - Lago "between elevations 53.67 and 56.67".
- Uso en el juego: sección, compuertas, cresta y pie del vertedero.

**Official Handbook of the Panama Canal** (1915), reproducido en https://www.czbrats.com/Builders/consfeat.htm
- Cita: "a concrete spillway dam to the east of the locks, 500 feet long, on which are mounted eight regulating gates similar to those on the Gatun Spillway".

**El Faro del Canal (ACP)**, https://elfarodelcanal.com/?p=7197 (publicación hacia enero de 2022, fecha ambigua)
- Trabajos en "two of the eight gates" del vertedero; compuertas M1 y M2.

**ACP**, "Desmantelan antiguo puente giratorio de Miraflores", https://pancanal.com/desmantelan-antiguo-puente-giratorio-de-miraflores/ (publicación 26-nov-2018)
- Citas:
  - "el Canal de Panamá inició el desmantelamiento del viejo puente giratorio ubicado en la entrada sur de las Esclusas de Miraflores"
  - "fue construido en 1942"

**Panamá América** (marzo de 2018), https://panamaamerica.com.pa/economia/acp-vendera-piezas-del-puente-1100269
- La ACP venderá las piezas del puente como material ferroso.

**ACP** (publicación 31-dic-2025), https://pancanal.com/canal-de-panama-avanza-con-modernizacion-del-centro-de-visitantes-de-miraflores-para-mejorar-experiencia-turistica/
- Modernización del Centro de Visitantes: "Las obras se extenderán hasta finales de 2026".
- No describe edificios concretos, así que no se modeló ningún cambio.

## 4. Fotografías listadas, no usadas para medir

Archivos de Wikimedia Commons:
- Vertedero, Library of Congress (1913): https://commons.wikimedia.org/wiki/File:Spillway_-_Miraflores_Locks_LCCN2007663269.tif
- Vista general del vertedero, NARA (1-jul-1924): https://commons.wikimedia.org/wiki/File:Miraflores_Locks-_Looking_Northwest_from_Eastside_of_Approach_Wall_General_view_of_lockside_and_spillway_-_Pedro_Miguel_Locks_in_the_distance_7-1-24_-_DPLA_-_1f1fa85e04a3c1dad72d052a637f2c20.JPG
- Foto del 6-mar-2012: https://commons.wikimedia.org/wiki/File:REPRESA_EN_EL_CANAL_MIRAFLORES.jpg
- Foto del 18-dic-2013: https://commons.wikimedia.org/wiki/File:Hydroelectric_Dam_outside_Miraflores_Locks_-_Panama_Canal.jpg

## 5. Fuentes no consultadas o no utilizables (declaración honesta)

- **Google Earth, Google Earth Pro, Google Maps y sus vistas 3D:** no se consultaron. Sus condiciones no permiten extraer imágenes para este uso.
- **Bing Maps:** no se consultó.
- **Maxar o Vantor y Airbus:** no se consultaron. Sus imágenes recientes no son de acceso libre; la de Esri ya es de Vantor/Maxar.
- **Copernicus, Sentinel Hub, NASA Earthdata y USGS EarthExplorer:** no se consultaron. Sentinel-2 (10 m) no resuelve compuertas, pilas ni puentes.
- **OpenAerialMap y Mapillary:** no se consultaron.
- **YouTube y videos con dron:** no se consultaron.
- **HAER (Library of Congress):** loc.gov respondió 403 y no se pudo leer.
- **Portales geográficos oficiales de Panamá:** no se consultaron en esta versión.
