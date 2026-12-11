// V4.2 · Corozal Oeste: Edificio 721 de la Autoridad del Canal de Panamá (División de Ingeniería).
// Identificación: dirección pública "ACP | Edificio 721, 721 Calle Veranera, Corozal Oeste, Ancón" (Waze, consulta
// 2026-11-23; coordenadas 8.981600, −79.575997), que cae dentro del edificio OSM way 450670209 (sin etiquetas), junto a
// la calle de servicio "Veranera". Huella: OSM (© OpenStreetMap contributors, ODbL), extracto del 2026-11-23,
// convertida al marco del juego. Cubiertas: imagen Esri World Imagery z18 (consulta 2026-11-23): bloque principal con
// techo a cuatro aguas de teja terracota, conector con azotea plana clara y bloque trasero con teja rojo oscuro (el
// anexo "721-X" de la foto pública). Muros crema, dos plantas, ventanas corridas y entrada techada: descripción de una
// foto pública de usuario en Waze (no incorporada al proyecto); esa foto describe el techo como oscuro, pero la imagen
// satelital muestra teja terracota, que es lo que se modela.
// La sigla "INI" como código de la División de Ingeniería es una deducción (~85 %), no está publicada.
// Alturas, pendiente del techo y separación de ventanas: [EST]. No se modelan interiores ni elementos de seguridad.
export const EDIFICIO_721 = {
  origen: [62.0, 2367.9],              // esquina oeste del bloque principal (OSM)
  yaw: -0.4325,                        // giro del eje largo (u = 0,908 x + 0,419 z)
  // huella OSM completa en el marco del juego (17 nodos)
  huella: [[115.0, 2392.3], [103.4, 2417.5], [100.6, 2416.2], [90.4, 2438.5], [56.0, 2422.6], [59.9, 2414.1], [64.3, 2416.2],
    [66.5, 2411.3], [84.3, 2419.5], [88.6, 2410.1], [50.8, 2392.6], [62.0, 2367.9], [85.2, 2378.6], [88.3, 2371.8],
    [94.0, 2374.5], [90.9, 2381.2], [115.0, 2392.3]],
  // descomposición en rectángulos (u0, u1, v0, v1) en el marco local del edificio (m)
  bloques: [
    { u: [0, 58.3], v: [0, 27.5], nombre: 'bloque principal', techo: 'teja' },
    { u: [41.8, 55.4], v: [27.5, 37.5], nombre: 'conector', techo: 'plano' },
    { u: [17.5, 55.4], v: [37.5, 52.2], nombre: 'bloque trasero (anexo 721-X)', techo: 'teja oscura' },
  ],
  porche: { u: [25.5, 31.8], v: [-7.5, 0] },   // entrada techada (saliente de la huella OSM)
  alturaMuros: 7.4,                    // dos plantas [EST]
  techo: { alzado: 2.3, alero: 1.2 },  // [EST]
};
