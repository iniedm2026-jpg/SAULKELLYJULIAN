# Bitácora de trabajo V3 (notas de investigación y medición)

Base: copia de MIRAFLORES_JUEGO_V2 (V2 intacta). Logo: `C:\Users\FABLAB\Downloads\Autoridad del Canal de Panama Logo Download png.png` (600×600, estrella + "CANAL DE PANAMÁ"), pendiente de confirmar por el usuario.

## Fuentes de medición (scratchpad `sat/`)
- Imagen satelital Esri World Imagery, mosaicos z16/z18/z19. Metadatos del servicio en el punto de las esclusas: **WorldView-2 (Vantor/Maxar "Vivid Advanced"), fecha de captura 2025-06-30, resolución 0,5 m, exactitud absoluta 8,47 m**. Release "Raster Basemaps 2025.R11". Solo se usa como referencia de medición; no se redistribuye.
- OpenStreetMap (API 0.6, descargado el 2026-11-20, © OpenStreetMap contributors, ODbL): compuertas `waterway=lock_gate`, ejes `lock=yes`, edificios, caminos, estacionamientos.
- Reproyección al marco del juego (`sat_frame.py`): origen provisional en el marco local OSM (lat0 8.9966, lon0 −79.5915) en (−19.8 E, 6.85 N); rumbo del eje −Z = **−44,1°** (316°), medido en los ejes OSM de ambas vías (135,86° hacia el SE) y confirmado visualmente (muros verticales en la reproyección). V1/V2 usaban −28°.
- Paralaje: los edificios altos aparecen desplazados ~5–8 m hacia −x (vista oblicua del satélite). Las sombras caen hacia −x/−z (oeste-norte del marco). Para huellas de edificios altos usar la base o descontar el desplazamiento.

## Medidas de las esclusas (marco satelital; z relativo al punto medio de las compuertas centrales)
Origen de V3: punto medio de las compuertas centrales = sat (x −1, z +5.5). Lectura ±1,5 m.
- Muro central: x −10..+8 (≈18 m) ✔ coincide con el modelo (18,3).
- Cámaras: ancho ≈ 34 m ✔.
- Compuertas superiores (pivotes): z ≈ −350,5 y −321,5 (modelo: −363 / −337).
- Compuertas centrales: z ≈ −12,5 y +12,5 (modelo: ±17).
- Compuertas inferiores: primer par z ≈ +335,5 (modelo 337); estructura recta transversal en la vía este en z ≈ +351,5 (modelo L2 = 363), por verificar.
- Intermedias: no visibles (abiertas); se mantiene −200 [ACP 400/600 pies].
- Muros laterales: se prolongan al norte hasta z ≈ −560 con aletas abiertas (modelo −405/−455) y al sur hasta z ≈ +480 con aletas (modelo 385).
- Muro guía central: punta norte z ≈ −880, punta sur z ≈ +830 (modelo ±720).
- Caseta de control (techo rojo, con paralaje): x −15,5..−1,5, z sat +3..+41 → longitud ≈ 35–38 m incluidos aleros, centrada al sur del punto medio de las compuertas centrales (z rel ≈ +16). Pendiente de confirmar con HAER/fotos.

## Entorno (marco del juego, m)
- Lago Miraflores al norte; orilla oeste ≈ x −300 (dique de separación con el canal de acceso del Pacífico de Cocolí en x ≈ −480..−420).
- Canal de acceso del Pacífico (esclusas de Cocolí, 2016): x ≈ −1025..−525, de z −2000 a +600; esclusas de Cocolí al SO (x −1100..−750, z +600..+2000), con tinas de reutilización de agua.
- Vertedero de Miraflores: al ESTE de la entrada norte, x ≈ +100..+250, z ≈ −500..−400, con poza de disipación; descarga al **Río Cárdenas**, que serpentea al sur por el lado este (x +150..+300) entre manglares hasta z ≈ +1200.
- Cauce del Pacífico al sur: de z +480 a +2000, ancho que crece de ~300 m a ~400 m (x −200..+200).
- Al este: planta termoeléctrica (x +300..+500, z −300..−100), 3 tanques esféricos (x +480..+560, z +180..+300), Clayton/Ciudad del Saber (x +700..+1100), carretera principal N-S en x ≈ +500..+750.
- Centro de Visitantes (sat, sin descontar paralaje): edificio principal x 56–94, z −17..+42; ala norte x 58–91, z −55..−24; zona en obras x 54–92, z −94..−55; IMAX con extremo sur curvo x 107–142, z +18..+74; plaza con cubierta acristalada en retícula x 110–140, z −1..+13; marquesina blanca larga x 140–152, z −3..+39; estacionamiento norte x 70–119, z −150..−55; estacionamiento este x 165–210, z −45..+63; losa larga x 152–178, z −150..−52; vía de acceso N-S x ≈ 147–156.

## Estado final (2026-11-20)
- Implementado: datos del sitio (OSM + relieve + cobertura), terreno, agua, calles, edificios auxiliares, CVM trasladado,
  IMAX, escalinata, carpas, mirador de anillos, vertedero, compuertas, muros y caseta medidos, sol real, mapeo tonal
  neutro, árboles con tarjetas de follaje, simulación a paso fijo, vistas de referencia y logotipo.
- Verificado: prueba e2e completa, rendimiento (RENDIMIENTO_V3.md), capturas antes/después con la misma cámara,
  planta comparada con el satélite y recorrido grabado.
- Ver CAMBIOS_V3.md §3 y §4 (aproximaciones y pendientes).
