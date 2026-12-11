// V4.2 · Vistas de revisión de detalle (misma cámara antes/después). Se usan con pruebas/capturar_vistas.mjs.
// Zonas: Miraflores (compuertas, locomotoras, caseta, Centro de Visitantes, edificios de techo rojo), Cocolí y Corozal Oeste.
const locoPose = `const a = window.__mira, l = a.parked.children[2], p = l.getWorldPosition(l.position.clone());`;
export const VISTAS_V42 = {
  // compuertas centrales de la vía Este desde el muro lateral (hojas cerradas, pasarela y maquinaria)
  compuerta_cerca: `(() => { __limpio(); __pose([49, 24.5, 34], [25, 14, 12]); })()`,
  // compuertas inferiores (las más altas) desde el muro central, mirando al sur
  compuerta_inferior: `(() => { __limpio(); __pose([6, 26, 300], [24, 6, 340]); })()`,
  // locomotora estacionada de cerca (vía de retorno)
  locomotora_cerca: `(() => { __limpio(); ${locoPose} __pose([p.x + 10, p.y + 5.5, p.z - 13], [p.x, p.y + 2, p.z]); })()`,
  // caseta de control (1913) desde el noreste, a la altura de los muros
  caseta_cerca: `(() => { __limpio(); __pose([30, 25, -22], [0, 24, 14]); })()`,
  // Centro de Visitantes e IMAX desde el muro este (fachada hacia las esclusas)
  cvm_cerca: `(() => { __limpio(); __pose([46, 24, -40], [80, 30, 10]); })()`,
  // edificios de techo rojo al sur del Centro de Visitantes
  edificios_sur: `(() => { __limpio(); __pose([120, 45, 170], [205, 14, 260]); })()`,
  // esclusas de Cocolí desde el aire (lado este, hacia el suroeste)
  cocoli_aerea: `(() => { __limpio(); __pose([-430, 420, 760], [-930, 10, 1350]); })()`,
  // Cocolí más cerca: cámara superior y tinas
  cocoli_cerca: `(() => { __limpio(); __pose([-700, 160, 820], [-930, 15, 1050]); })()`,
  // como la foto de dominio público de la caseta (Flickr mustadmarine, 16-01-2026): desde la cubierta de un buque en la
  // vía Oeste, mirando al este la fachada larga, con la escalera exterior azul en el extremo derecho
  caseta_foto2026: `(() => { __limpio(); window.__mira.camera.fov = 38; window.__mira.camera.updateProjectionMatrix(); __pose([46, 30.5, 11], [0, 25.5, 18]); })()`,   // V4.2: la escalera azul a la derecha implica que la toma es desde la vía Este, mirando al oeste
  // mula 119 como la foto de dominio público (Flickr secdef, 08-04-2025): de frente y a poca altura
  locomotora_foto2025: `(() => { __limpio(); ${locoPose} window.__mira.camera.fov = 45; window.__mira.camera.updateProjectionMatrix(); __pose([p.x + 3, p.y + 1.7, p.z + 11], [p.x, p.y + 2, p.z]); })()`,
  // Corozal Oeste: Edificio 721 (ACP) desde el sureste, a media altura, y vista aérea de su entorno
  corozal_721: `(() => { __limpio(); __pose([132, 38, 2313], [90, 10, 2388]); })()`,
  corozal_aerea: `(() => { __limpio(); __pose([322, 240, 2108], [82, 8, 2398]); })()`,
};
