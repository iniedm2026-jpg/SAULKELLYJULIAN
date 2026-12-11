// =====================================================================================
// MIRAFLORES LOCKS · Configuración geométrica central
// -------------------------------------------------------------------------------------
// Sistema de coordenadas del mundo (metros):
//   Y hacia arriba; Y = 0 es el nivel medio del mar (Pacífico).
//   -Z = norte aproximado (Lago Miraflores, nivel superior); +Z = sur (Pacífico / Balboa).
//   +X = este aproximado (lado del Centro de Visitantes); -X = oeste.
//
// Fuente de cada dato (ver Documentacion/DIMENSIONES.md):
//   [ACP]  pancanal.com/diseno-de-las-esclusas (dato oficial)
//   [MOD]  imágenes del modelo entregado (carpeta MIRAFLORES LOCKS): disposición relativa
//   [EST]  estimado / derivado: no había plano acotado; documentado como tal
//   [FOTO] V2: observado en las fotos/videos reales del 2026-10-06 (disposición, no medida exacta)
//   [SAT]  V3: medido sobre imagen satelital WorldView-2 del 2025-06-30 (Esri World Imagery, exactitud absoluta
//          8,5 m; las distancias relativas se leen con ±1,5 m) reproyectada a este marco; ver Documentacion/REFERENCIAS_V3.md
//   V3: origen (0,0) = punto medio entre los dos pares de compuertas centrales, sobre el eje del muro central.
// =====================================================================================

export const FT = 0.3048;

export const DIM = {
  chamberWidth: 110 * FT,          // 33.53 m [ACP] 110 pies
  chamberUsable: 1000 * FT,        // 304.8 m [ACP] 1000 pies
  chamberPivotSpan: 320,           // distancia entre ejes de compuertas que limitan una cámara [EST]
  centerWall: 18.3,                // ancho del muro central (~60 pies) [EST]
  sideWallTop: 16.0,               // ancho de la corona de los muros laterales (con relleno) [EST]
  leafLength: 64 * FT,             // 19.51 m [ACP] 64 pies de ancho de hoja
  leafThickness: 7 * FT,           // 2.13 m [ACP] 7 pies de grosor
  miterAngle: Math.atan(1 / 3),    // 18.43° inclinación de cierre a inglete (pendiente 1:3) [EST, práctica usual]
  recessDepth: 3.0,                // profundidad del nicho donde se aloja la hoja abierta [EST]
  lidThickness: 0.9,               // (V1) tapa de hormigón del nicho; en V2 el nicho se cubre con chapa de acero [EST]
  recessPlate: 0.3,                // V2: chapa de acero que cubre el nicho de la hoja, a ras del coronamiento [FOTO 113243, EST]
  pitDepth: 3.2,                   // foso de maquinaria (rueda maestra), cerrado por losa con tapas de registro [EST]
  pitLid: 0.6,                     // V2: losa de hormigón sobre el foso (las tapas grises con borde amarillo van encima) [FOTO 115231]
  rackEdge: 1.65,                  // V2: eje de la vía de remolque (cremallera) desde el borde de la cámara [FOTO 113243, 115231, EST]
  leafDrop: 1.75,                  // V2: bandeja superior de la hoja bajo el coronamiento (la pasarela va 0.35 m más arriba) [EST]
  bullWheelDiameter: 20 * FT,      // 6.1 m [ACP] engranaje maestro de 20 pies
  culvertDiameter: 18 * FT,        // 5.5 m [ACP] alcantarillas principales
};
DIM.halfChamber = DIM.chamberWidth / 2;                                     // 16.76
DIM.pivotInset = DIM.leafLength * Math.cos(DIM.miterAngle) - DIM.halfChamber; // eje del quicio dentro del muro (~1.75)
DIM.apex = DIM.leafLength * Math.sin(DIM.miterAngle);                        // avance del vértice aguas arriba (~6.17)
DIM.laneOffset = DIM.centerWall / 2 + DIM.halfChamber;                       // eje de cada vía (~25.9)
DIM.sideFace = DIM.centerWall / 2 + DIM.chamberWidth;                        // paramento interior muro lateral (~42.7)
DIM.sideOuter = DIM.sideFace + DIM.sideWallTop;                              // borde exterior muro lateral (~58.7)

// Niveles de agua (m sobre el nivel medio del mar)
export const LEVEL = {
  pac: 26.0,      // V3: canal de acceso del Pacífico de las esclusas de Cocolí (nivel del Lago Gatún, ~85 pies) [EST]
  lake: 16.5,     // Lago Miraflores ~54 pies [ACP/Wikipedia: elevación total 54 pies en dos etapas]
  sea: 0.0,       // Pacífico, nivel medio. Marea extrema ±3 m aprox. [EST, "variación extrema" según ACP]
  mid: 8.25,      // nivel resultante al igualar cámaras superior e inferior (mitad) [EST]
  tide: 3.0,
};

// Coronamientos (parte superior de los muros) y pisos
export const TOP = { upper: 19.5, lower: 12.0 };       // [EST] el tramo superior es más alto [MOD]
export const GROUND = { upper: 19.4, lower: 11.9 };    // terreno de las explanadas junto a los muros [MOD]
export const FLOOR = {
  approachNorth: 3.2,   // fondo de la aproximación norte (lago) [EST: calado 12.8 m bajo 16.5]
  upperSill: 3.7,       // umbral de las compuertas superiores
  upper: -5.5,          // piso de la cámara superior
  midSill: -5.0,        // umbral de las compuertas intermedias y centrales
  lower: -14.5,         // piso de la cámara inferior
  lowerSill: -14.0,     // umbral de las compuertas inferiores (hojas de 25 m, las más altas) [ACP: 82 pies]
  sea: -14.5,
};

// Posiciones longitudinales (Z) de los ejes de giro de cada par de hojas
export const Z = {
  U1: -350.5, U2: -321.5,  // compuertas superiores dobles [SAT: pares cerrados visibles; V2 -363/-337]
  I: -197,                 // compuertas intermedias (600 pies aguas arriba de M1 / 400 pies de U2) [ACP + SAT, no visibles: abiertas]
  M1: -12.5, M2: 12.5,     // compuertas centrales dobles [SAT; V2 ±17]
  L1: 335.5, L2: 361,      // compuertas inferiores: L1 [SAT]; L2 [EST] a 25,5 m como el par central (no se distingue en la imagen)
  rampStart: 38, rampEnd: 98,       // rampa de las locomotoras entre niveles, al sur de la caseta [EST: posición deducida, longitud V2]
  sideNorth: -505, sideSouth: 420,  // fin del tramo recto de los muros laterales [SAT; V2 -405 / 385]
  wingNorthEnd: -560,               // aletas norte: se abren ~17 m en 55 m [SAT]
  centerNorth: -880, centerSouth: 830, // puntas de los muros guía centrales [SAT; V2 ±720]
  basinEnd: 485,                    // aletas sur: se abren ~33 m en 65 m [SAT]
};
// Apertura de las aletas (m hacia fuera por cada lado al final de la aleta)
export const WINGS = { northSpread: 17, southSpread: 33 };

// Altura del coronamiento en función de Z (incluye la rampa entre niveles)
export function wallTop(z) {
  if (z <= Z.rampStart) return TOP.upper;
  if (z >= Z.rampEnd) return TOP.lower;
  const t = (z - Z.rampStart) / (Z.rampEnd - Z.rampStart);
  const s = t * t * (3 - 2 * t);
  return TOP.upper + (TOP.lower - TOP.upper) * s;
}
export function groundTop(z) { return wallTop(z) - 0.1; }

// Vías (carriles) de las esclusas
export const LANES = [
  { id: 'O', name: 'Vía Oeste', x: -DIM.laneOffset },
  { id: 'E', name: 'Vía Este', x: DIM.laneOffset },
];

// Conjuntos de compuertas (iguales en ambas vías). "between": zonas de agua a cada lado.
// Cada par tiene dos hojas a inglete con el vértice aguas arriba (norte).
export const GATE_SETS = [
  { id: 'U', name: 'Compuertas superiores', pairs: [Z.U1, Z.U2], sill: FLOOR.upperSill, leafTop: TOP.upper - DIM.leafDrop, up: 'lake', down: 'U',
    note: 'Dobles (guardia y operación) en el extremo norte de la cámara superior, frente al Lago Miraflores.' },
  { id: 'I', name: 'Compuertas intermedias', pairs: [Z.I], sill: FLOOR.midSill, leafTop: TOP.upper - DIM.leafDrop, up: 'U', down: 'U',
    note: 'Dividen la cámara superior en tramos de 400 y 600 pies para ahorrar agua con buques cortos.' },
  { id: 'M', name: 'Compuertas centrales', pairs: [Z.M1, Z.M2], sill: FLOOR.midSill, leafTop: TOP.upper - DIM.leafDrop, up: 'U', down: 'L',
    note: 'Dobles, separan la cámara superior de la inferior. Junto a la caseta de control.' },
  { id: 'L', name: 'Compuertas inferiores', pairs: [Z.L1, Z.L2], sill: FLOOR.lowerSill, leafTop: TOP.lower - DIM.leafDrop, up: 'L', down: 'sea',
    note: 'Las más altas del Canal (~25 m, 82 pies) por la gran variación de marea del Pacífico.' },
];

// Bandas de humedad en los paramentos (manchas entre nivel mínimo y máximo del agua) según Z
export const WET_BANDS = {
  zLakeEnd: Z.U2, zUpperEnd: Z.M2, zLowerEnd: Z.L2,
  lake: [16.0, 16.9], upper: [8.0, 16.9], lower: [-0.3, 8.6], sea: [-3.0, 3.3],
};

// Puntos de interés (para menús, recorridos y fichas)
export const POI = {
  visitorCenter: { x: 84, z: 6 },     // V3 [SAT + OSM]: edificio principal x 64-104, z -24..+24 (V2 lo ubicaba 85 m más al norte)
  imax: { x: 128, z: 40 },
  controlHouse: { x: 0, z: 7 },   // v1.5: caseta 10 m más al norte
};

// V2 · Caseta de control sobre el muro central (proporciones medidas en las fotos 110421, 110422, 110502, 110503
// y el pasaje interior 121844; no hay planos acotados, todas las medidas son [EST] a partir de las fotos).
// Planta rectangular con los lados largos hacia las cámaras; la vía central de retorno la atraviesa por un pasaje
// con arcos en ambos extremos y las vías de remolque pasan por fuera, junto a los bordes del muro.
export const CONTROL_HOUSE = {
  halfW: 5.5,          // ancho total 11 m (entre las dos vías de remolque) [EST; SAT techo 14,5 m con aleros]
  z0: -10, z1: 24,     // v1.5 [SAT Google 2026, paquete v1.5]: el alero norte del techo queda junto a las bisagras de las compuertas
                       // M1 (y las de M2 a ~27,6 m); en la V3-V5.0 la caseta estaba 10 m más al sur (z 0..34). Cuerpo de 34 m
  gf: 8.5,             // planta baja alta, maciza, con zócalo azul [FOTO, EST]
  passageHalfW: 2.4,   // pasaje interior de la vía central [FOTO 121844, EST]
};

export const WORLD = {
  terrainSize: 9000,       // lado del terreno (m)
  lakeLevel: LEVEL.lake,
  seaLevel: LEVEL.sea,
  bound: 3200,             // límite de exploración a pie
};

// Orientación geográfica aproximada: el eje de las esclusas corre de NNO (lago) a SSE (Pacífico).
// [EST] Se usa solo para la brújula y la posición del sol; no altera la geometría.
// V3 [SAT/OSM]: rumbo del eje hacia el lago = 315,9° (-44,1°); V1/V2 usaban -28°.
export const GEO = { axisBearingDeg: -44.1 };
