// V3 · Vistas de comparación con las referencias (fotos del usuario 2026-10-06, fotos oficiales ACP y galería oficial).
// pose(pos, look) en el marco del juego; se usan en pruebas/comparar.mjs (mismas vistas en V2 y V3 = antes/después).
export const VISTAS_V3 = {
  // vista aérea general desde el sureste (similar a la aérea oficial de 2023-05-30, más alta)
  general: `(() => { __limpio(); __pose([380, 230, 380], [0, 10, -40]); })()`,
  // Centro de Visitantes desde el muro lateral este, como la foto 110435 del usuario
  cvm_110435: `(() => { __limpio(); __pose([47, 21.4, -78], [74, 30, -20]); })()`,
  // aérea oficial 2023-05-30 (desde el este, sobre el estacionamiento, hacia el CVM, el IMAX y la caseta)
  aerea_2023: `(() => { __limpio(); __pose([215, 68, -60], [70, 22, 20]); })()`,
  // IMAX como la foto ACP 2025-04-24 (desde el este-noreste, a baja altura)
  imax_2025: `(() => { __limpio(); __pose([178, 30, -6], [125, 28, 30]); })()`,
  // mirador de anillos y caseta, como la foto ACP 2024-02-25 (desde la calle junto al muro este, hacia el sur)
  mirador_2024: `(() => { __limpio(); __pose([66, 21.2, -122], [40, 25, 0]); })()`,
  // vertedero de Miraflores desde el muro este norte
  vertedero: `(() => { __limpio(); __pose([105, 42, -385], [168, 12, -492]); })()`,
  // cámaras inferiores y cauce al Pacífico desde el muro central
  sur: `(() => { __limpio(); __pose([0, 32, 300], [0, 5, 900]); })()`,
  // Lago Miraflores y canal de acceso de Cocolí desde el muro guía norte
  norte: `(() => { __limpio(); __pose([0, 30, -700], [-150, 15, -1600]); })()`,
  // V4 · vertedero desde la poza de disipación (aguas abajo, hacia el noroeste)
  vertedero_poza: `(() => { __limpio(); __pose([215, 26, -405], [150, 14, -500]); })()`,
  // V4 · puentes de servicio sobre la salida de la poza del vertedero (OSM 85686958 y 1280703669), desde el sur
  puentes_poza: `(() => { __limpio(); __pose([250, 28, -230], [225, 10, -330]); })()`,
  // V4 · viaducto del antiguo puente giratorio desde el sureste, sobre el cauce de salida
  viaducto: `(() => { __limpio(); __pose([400, 45, 520], [200, 12, 360]); })()`,
  // V4 · viaducto visto desde el muro este de las esclusas inferiores
  viaducto_oeste: `(() => { __limpio(); __pose([62, 24, 330], [200, 14, 372]); })()`,
};
