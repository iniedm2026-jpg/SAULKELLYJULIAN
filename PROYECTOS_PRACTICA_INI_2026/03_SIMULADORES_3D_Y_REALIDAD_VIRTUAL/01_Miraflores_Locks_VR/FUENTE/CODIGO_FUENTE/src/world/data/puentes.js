// V4 · Estructuras de cruce que no son calles en uso (marco del juego, m). Fuente: OpenStreetMap (© OpenStreetMap
// contributors, ODbL), extracto del 2026-11-20, convertido con el mismo marco que herramientas/datos_sitio.py, y
// verificado sobre la imagen satelital WorldView-2 del 2025-06-30.
//
// Viaducto de acceso del antiguo Puente Giratorio de Miraflores (OSM way 839514981: bridge=yes,
// abandoned:highway=service, access=no; contorno man_made=bridge, bridge=viaduct, way 1571475991). Nota OSM: "Esto es
// una vía obsoleta, en la cual antes tenía un puente que cruzaba encima de la esclusa [...] el puente fue desmantelado.
// Solamente queda este viaducto." El tramo giratorio sobre las esclusas NO se reconstruye (ya no existe).
// Eje ordenado de oeste (junto al muro este de las esclusas inferiores) a este.
export const VIADUCTO = {
  eje: [[89.0, 365.1], [115.8, 364.2], [167.7, 358.3], [227.2, 360.2], [271.5, 364.2], [316.3, 374.4], [354.3, 386.8],
        [389.7, 403.8], [425.7, 425.6], [459.4, 452.1], [494.5, 487.5], [521.1, 522.3], [538.5, 550.9]],
  ancho: 9.6,          // contorno OSM en el extremo oeste (9,6 m); el satélite muestra ~9-10 m de calzada con pretiles
  // Cruces bajo el viaducto según OSM (calles de servicio 854941242, 263956805 y 85687452): obligan a que el tablero
  // esté elevado en ambos extremos. La cota exacta no está publicada: rasante [EST] ~5 m sobre la explanada inferior.
  cruces: [[100, 365], [143, 361], [527, 532]],
};
