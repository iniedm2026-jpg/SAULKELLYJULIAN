// Vistas de cámara comunes para comparar V1 (antes) y V2 (después) desde los mismos ángulos que las cinco capturas
// de errores del propietario y para documentar las compuertas abiertas/cerradas. Cada vista es código que se evalúa
// dentro de la página con window.__mira (la app). pose(pos, look) coloca la cámara aérea exactamente en pos mirando a look.
export const PRELUDE = `
window.__pose = (p, l) => {
  const a = window.__mira, T = a.orbit.target.constructor;
  a.cine.stop(); a.state = 'play'; a.paused = false; a.ui.showMenu(false); a.ui.showPause(false); a.ui.showHud(false); a.ui.caption(null);
  if (a.camMode !== 'aerial') a.setCam('aerial');
  a.player.character.group.visible = false;
  const dx = p[0] - l[0], dy = p[1] - l[1], dz = p[2] - l[2], d = Math.hypot(dx, dy, dz);
  a.orbit.follow = null; a.orbit.auto = 0;
  a.orbit.set(new T(l[0], l[1], l[2]), d, Math.atan2(dx, dz), Math.asin(dy / d), true);
};
window.__locoEn = (zProa) => {   // tránsito E-norte con la locomotora de proa del muro central en z = zProa
  const a = window.__mira, t = a.transit;
  if (!t.active) t.start('E', 'norte');
  t.setPaused(true);
  t.shipZ = zProa + 125 + 38; t.attached = true;
  for (const L of t.locos) { L.z = L.role === 'proa' ? zProa : Math.min(L.track.z1 - 8, zProa + 340); if (L.unit) L.unit.z = L.z; }
  t.updatePose(0, 1);
  document.getElementById('transito')?.classList.add('oculto');
};
window.__limpio = () => { const a = window.__mira; if (a.transit.active) a.transit.stop(true); document.getElementById('transito')?.classList.add('oculto'); };
`;

export const VISTAS = {
  // ERROR 01: rejilla sobre el foso de maquinaria y los rieles del muro central, junto a la caseta (compuertas M1)
  e01_rejilla: `(() => { __limpio(); __pose([-7.5, 28.5, -44], [1.5, 19.5, -19]); })()`,
  // ERROR 02: fachada larga (este) de la caseta de control y su rótulo
  e02_caseta: `(() => { __limpio(); __pose([31, 25.5, -3], [0, 24.5, -1]); })()`,
  // ERROR 03: locomotoras del tránsito (vía Este) a la altura de una estacionada en V1 (C-remE, z = -110)
  e03_locomotoras: `(() => { __locoEn(-103); __pose([30, 25.5, -93], [4, 20.5, -107]); })()`,
  // ERROR 04: borde del muro lateral este junto a las compuertas centrales y el inicio de la rampa
  e04_rampa: `(() => { __limpio(); __pose([47.5, 21.6, -3], [41, 18.6, 16]); })()`,
  // ERROR 05: Centro de Visitantes visto desde el muro lateral este, al noroeste del edificio
  e05_visitantes: `(() => { __limpio(); __pose([68, 23, -112], [100, 33, -82]); })()`,
  // Vista aérea de conjunto de las compuertas centrales y la caseta
  aerea_caseta: `(() => { __limpio(); __pose([62, 70, -60], [0, 18, 0]); })()`,
  // Compuertas centrales (vía Oeste) cerradas y abiertas, desde el muro lateral oeste
  compuertas_cerradas: `(() => { const a = window.__mira; a.ops.reset(); a.ops.setState('O', { sets: { M: 0 } }); __pose([-66, 34, -50], [-26, 12, 0]); })()`,
  compuertas_abiertas: `(() => { const a = window.__mira; a.ops.setState('O', { U: 8.25, L: 8.25, sets: { M: 1 } }); __pose([-66, 34, -50], [-26, 12, 0]); })()`,
  compuertas_inf_cerradas: `(() => { const a = window.__mira; a.ops.reset(); a.ops.setState('E', { sets: { L: 0 } }); __pose([70, 30, 300], [26, 4, 350]); })()`,
  compuertas_inf_abiertas: `(() => { const a = window.__mira; a.ops.setState('E', { L: 0, sets: { L: 1 } }); __pose([70, 30, 300], [26, 4, 350]); })()`,
  maquinaria_pie: `(() => { const a = window.__mira; a.ops.reset(); __pose([-30, 21.4, -36], [-34, 18.5, -14]); })()`,
  // Vistas de control comparables con las fotos reales
  caseta_noreste: `(() => { __limpio(); __pose([40, 23.5, -52], [0, 27, -6]); })()`,           // como 110422 (desde el muro este, al norte)
  caseta_norte: `(() => { __limpio(); __pose([-3, 23, -48], [0, 24, -14]); })()`,              // extremo norte: arco del pasaje y cuerpo azul
  caseta_pasaje: `(() => { __limpio(); __pose([0.4, 21.3, 26], [0, 21.5, -20]); })()`,          // pasaje de la vía central (como 121844)
  muro_central_sur: `(() => { __limpio(); __pose([0, 40, 210], [0, 12, 420]); })()`,            // como 115231: muro central, tapas y vías
  vc_desde_compuertas: `(() => { __limpio(); __pose([40, 23, -70], [110, 34, -78]); })()`,       // como fotograma 121856_30
  vc_desde_muro_este: `(() => { __limpio(); __pose([62, 21.3, -138], [100, 30, -70]); })()`,     // como 110435
  anillos: `(() => { __limpio(); __pose([66, 22, -120], [78, 26, -166]); })()`,                 // como 110318 (estructura de anillos)
};
