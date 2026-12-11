// V5.0 · Minimapa tipo GPS (abajo a la derecha) y mapa completo (tecla M).
// - Mapa base prerrenderizado una sola vez a partir de los mismos datos del mundo: relieve sombreado y cobertura,
//   agua (región detallada + sector Pacífico + esclusas), calles, vías férreas, edificios, estructuras de Cocolí y el
//   Puente de las Américas. Dos niveles de detalle: todo el mundo (5 m/px) y el núcleo Miraflores-Cocolí (1,6 m/px).
// - Muestra la posición y el rumbo del jugador, la zona actual, coordenadas del mundo virtual (x, z en metros), los
//   buques en movimiento, destinos públicos (sin rutas restringidas ni datos operativos) y la escala.
// - Norte arriba (norte geográfico) o rumbo arriba; zoom; tamaño; se oculta desde Configuración o con la interfaz (H).
// - Mapa completo: arrastrar para desplazarse, rueda para acercar, clic en un destino para marcarlo como objetivo.
import { settings, save } from '../core/settings.js';
import { GEO, LANES, Z, DIM } from '../core/config.js';
import { terrainAt } from '../world/terrain.js';
import { WATER_GRID, bodyCellsAt, PAC_WATER_GRID, pacCellsAt, BUILDINGS, coverAt, inLockZone } from '../world/site.js';
import { ROADS } from '../world/roads.js';
import { PAC_CALLES, PAC_LUGARES } from '../world/data/pacifico.js';
import { PLAN, fromTN, CO } from '../world/cocoli.js';

const BEAR = GEO.axisBearingDeg * Math.PI / 180;
const WORLD = { x0: -4600, z0: -2600, x1: 3600, z1: 9600, mpp: 5 }, CORE = { x0: -1700, z0: -2500, x1: 1700, z1: 2600, mpp: 1.6 };
export const DESTINOS = [
  { id: 'cv', name: 'Centro de Visitantes', x: 84, z: 6 },
  { id: 'caseta', name: 'Caseta de control', x: 0, z: 7 },
  { id: 'mirador', name: 'Mirador de anillos', x: 76, z: -91 },
  { id: 'imax', name: 'Teatro IMAX', x: 128, z: 40 },
  { id: 'cocoli', name: 'Esclusas de Cocolí', x: -950, z: 1455 },
  { id: 'corozal', name: 'Corozal Oeste', x: 182, z: 2489 },
  { id: 'puente', name: 'Puente de las Américas', x: -1900, z: 6420 },
  { id: 'balboa', name: 'Puerto de Balboa', x: -1300, z: 5300 },
  { id: 'ancon', name: 'Cerro Ancón', x: 629, z: 6248 },
];

function renderBase(R) {
  const W = Math.ceil((R.x1 - R.x0) / R.mpp), H = Math.ceil((R.z1 - R.z0) / R.mpp), cv = document.createElement('canvas'); cv.width = W; cv.height = H;
  const g = cv.getContext('2d'), X = x => (x - R.x0) / R.mpp, Y = z => (z - R.z0) / R.mpp;
  // relieve sombreado y cobertura (rejilla gruesa, ampliada con suavizado)
  const st = Math.max(8, R.mpp * 4), nx = Math.ceil((R.x1 - R.x0) / st), nz = Math.ceil((R.z1 - R.z0) / st);
  const sh = document.createElement('canvas'); sh.width = nx; sh.height = nz; const sg = sh.getContext('2d'), img = sg.createImageData(nx, nz);
  for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) {
    const x = R.x0 + (i + 0.5) * st, z = R.z0 + (j + 0.5) * st, h = terrainAt(x, z), hx = terrainAt(x + st, z) - h, hz = terrainAt(x, z + st) - h;
    const lum = Math.max(0.72, Math.min(1.1, 0.93 - (hx - hz) / st * 1.4));
    const cov = Math.abs(x) < 1600 && Math.abs(z) < 2400 ? coverAt(x, z) : 1;
    let c = cov === 1 ? [176, 200, 158] : cov === 3 ? [222, 208, 178] : cov >= 4 ? [214, 210, 202] : [205, 220, 182];
    const k = (j * nx + i) * 4; img.data[k] = c[0] * lum; img.data[k + 1] = c[1] * lum; img.data[k + 2] = c[2] * lum; img.data[k + 3] = 255;
  }
  sg.putImageData(img, 0, 0); g.imageSmoothingEnabled = true; g.drawImage(sh, 0, 0, W, H);
  // agua: región detallada, sector Pacífico, aproximaciones y cámaras
  g.fillStyle = '#8fbedd';
  const water = (G, at) => { const cs = G.step * 2; for (let j = 0; j < Math.floor(G.nz / 2); j++) { let run = -1; for (let i = 0; i <= Math.floor(G.nx / 2); i++) { let w = 0; if (i < Math.floor(G.nx / 2)) for (let a = 0; a < 2 && !w; a++) for (let b = 0; b < 2 && !w; b++) w = at(i * 2 + a, j * 2 + b); if (w && run < 0) run = i; if (!w && run >= 0) { const x0 = G.x0 + run * cs, x1 = G.x0 + i * cs, z0 = G.z0 + j * cs; g.fillRect(X(x0), Y(z0), (x1 - x0) / R.mpp + 0.6, cs / R.mpp + 0.6); run = -1; } } } };
  water(WATER_GRID, bodyCellsAt); water(PAC_WATER_GRID, pacCellsAt);
  // esclusas de Miraflores: muros (gris) y cámaras (agua)
  g.fillStyle = '#b4b2ad'; for (let z = -560; z < 485; z += 5) for (const s of [-1, 1]) { let x = 0; while (x < 120 && inLockZone(s * (x + 2), z)) x += 2; g.fillRect(X(s < 0 ? -x : 0), Y(z), x / R.mpp, 5 / R.mpp + 0.5); }
  g.fillStyle = '#8fbedd'; for (const ln of LANES) g.fillRect(X(ln.x - DIM.halfChamber), Y(Z.sideNorth), DIM.halfChamber * 2 / R.mpp, (Z.sideSouth - Z.sideNorth) / R.mpp);
  // Cocolí: sólidos y cavidades del plan
  const quad = (t0, t1, n0, n1) => { const P = [fromTN(t0, n0), fromTN(t1, n0), fromTN(t1, n1), fromTN(t0, n1)]; g.beginPath(); g.moveTo(X(P[0][0]), Y(P[0][1])); for (const p of P.slice(1)) g.lineTo(X(p[0]), Y(p[1])); g.closePath(); g.fill(); };
  g.fillStyle = '#b4b2ad'; for (const s of PLAN.solids) quad(s.t0, s.t1, s.n0, s.n1);
  g.fillStyle = '#8fbedd'; for (const c of PLAN.cavities) quad(c.t0, c.t1, c.n0, c.n1);
  // edificios
  g.fillStyle = '#c9c1b5'; g.strokeStyle = '#a69e92'; g.lineWidth = Math.max(0.5, 0.6 / R.mpp);
  for (const b of BUILDINGS) { const p = b.pts; if (p.length < 3) continue; g.beginPath(); g.moveTo(X(p[0][0]), Y(p[0][1])); for (let i = 1; i < p.length; i++) g.lineTo(X(p[i][0]), Y(p[i][1])); g.closePath(); g.fill(); if (R.mpp < 3) g.stroke(); }
  // calles (borde y relleno) y vías férreas
  const roadsAll = [...ROADS.map(r => ({ pts: r.pts, w: r.width, rail: r.cls === 4, walk: r.cls === 3 })), ...PAC_CALLES.map(r => { const pts = []; for (let i = 3; i < r.length; i += 2) pts.push([r[i], r[i + 1]]); return { pts, w: r[1], rail: false, walk: false }; })];
  const path = p => { g.beginPath(); g.moveTo(X(p[0][0]), Y(p[0][1])); for (let i = 1; i < p.length; i++) g.lineTo(X(p[i][0]), Y(p[i][1])); };
  g.lineCap = 'round'; g.lineJoin = 'round';
  for (const pass of [0, 1]) for (const r of roadsAll) {
    if (r.pts.length < 2 || r.rail) continue;
    const w = Math.max(r.walk ? 0.8 : 1.4, r.w / R.mpp);
    g.strokeStyle = pass ? (r.walk ? '#efe9dc' : '#ffffff') : '#9b958a'; g.lineWidth = pass ? w : w + 1.4; path(r.pts); g.stroke();
  }
  g.strokeStyle = '#7d6a58'; g.setLineDash([4, 3]); g.lineWidth = 1.2; for (const r of roadsAll) if (r.rail && r.pts.length > 1) { path(r.pts); g.stroke(); } g.setLineDash([]);
  return { cv, R };
}

export class Minimap {
  constructor(app, root) {
    this.app = app; this.zoom = settings.mapZoom || 1.2; this.target = null; this.big = false;
    const t0 = performance.now();
    this.world = renderBase(WORLD); this.core = renderBase(CORE);
    this.buildMs = Math.round(performance.now() - t0);
    this.el = document.createElement('div'); this.el.id = 'minimapa';
    this.el.innerHTML = `<canvas></canvas><div class="mm-info"><b class="mm-zona"></b><span class="mm-coord"></span></div>
      <div class="mm-bot"><button data-mm="in" title="Acercar (+)">+</button><button data-mm="out" title="Alejar (−)">−</button><button data-mm="north" title="Norte arriba / rumbo arriba (N)">N</button><button data-mm="big" title="Mapa completo (M)">⤢</button></div>`;
    root.appendChild(this.el);
    this.full = document.createElement('div'); this.full.id = 'mapa-completo'; this.full.className = 'oculto';
    this.full.innerHTML = `<canvas></canvas><div class="mc-barra"><b>Mapa</b><span>Arrastre para moverse · rueda para acercar · clic en un destino para marcarlo</span><button data-mm="close">Cerrar (M)</button></div><div class="mc-leyenda"></div>`;
    root.appendChild(this.full);
    this.cv = this.el.querySelector('canvas'); this.fc = this.full.querySelector('canvas');
    this.el.addEventListener('click', e => { const b = e.target.closest('[data-mm]'); if (b) { e.stopPropagation(); this.cmd(b.dataset.mm); } });
    this.full.addEventListener('click', e => { const b = e.target.closest('[data-mm]'); if (b) { e.stopPropagation(); this.cmd(b.dataset.mm); } });
    this.view = { x: 0, z: 1500, s: 0.18 };
    this.fc.addEventListener('mousedown', e => { this.drag = { x: e.clientX, y: e.clientY, vx: this.view.x, vz: this.view.z, moved: false }; });
    window.addEventListener('mousemove', e => { if (!this.drag) return; const dx = e.clientX - this.drag.x, dy = e.clientY - this.drag.y; if (Math.hypot(dx, dy) > 4) this.drag.moved = true; const c = Math.cos(BEAR), s = Math.sin(BEAR); this.view.x = this.drag.vx - (dx * c + dy * s) / this.view.s; this.view.z = this.drag.vz - (-dx * s + dy * c) / this.view.s; });
    window.addEventListener('mouseup', e => { if (this.drag && !this.drag.moved && this.big) this.pickDest(e); this.drag = null; });
    this.fc.addEventListener('wheel', e => { e.preventDefault(); this.view.s = Math.min(3, Math.max(0.05, this.view.s * (e.deltaY < 0 ? 1.15 : 1 / 1.15))); }, { passive: false });
    this.acc = 1; this.apply();
  }
  apply() {
    const sz = { pequeño: 170, mediano: 220, grande: 290 }[settings.mapSize || 'mediano'] || 220;
    this.el.style.setProperty('--mm', sz + 'px');
    this.el.classList.toggle('oculto', settings.minimap === false);
    const dpr = Math.min(2, window.devicePixelRatio || 1); this.cv.width = sz * dpr; this.cv.height = sz * dpr; this.dpr = dpr;
  }
  cmd(c) {
    if (c === 'in') this.zoom = Math.min(6, this.zoom * 1.4);
    else if (c === 'out') this.zoom = Math.max(0.25, this.zoom / 1.4);
    else if (c === 'north') { settings.mapHeadingUp = !settings.mapHeadingUp; this.app.ui?.toast(settings.mapHeadingUp ? 'Minimapa: rumbo arriba' : 'Minimapa: norte arriba', 'info', 1500); }
    else if (c === 'big' || c === 'close') this.toggleBig();
    settings.mapZoom = this.zoom; save();
  }
  toggleBig(v = !this.big) {
    this.big = v; this.full.classList.toggle('oculto', !v);
    if (v) { const p = this.playerPos(); this.view.x = p.x; this.view.z = p.z; this.view.s = 0.35; this.app.input?.unlock?.(); }
  }
  playerPos() { const a = this.app; if (a.exploracion?.inside) return a.exploracion.mapPos; return a.camMode === 'aerial' || a.camMode === 'free' || !a.player ? a.camera.position : a.player.pos; }
  heading() { const d = this.app.camera.getWorldDirection(this._d || (this._d = this.app.camera.position.clone())); return Math.atan2(d.x, -d.z); }
  zoneName(p) {
    if (inLockZone(p.x, p.z, 120)) return 'Esclusas de Miraflores';
    if (p.x > 55 && p.x < 180 && p.z > -170 && p.z < 90) return 'Centro de Visitantes';
    const [t, n] = [(p.x - CO.c[0]) * CO.ax[0] + (p.z - CO.c[1]) * CO.ax[1], (p.x - CO.c[0]) * CO.nn[0] + (p.z - CO.c[1]) * CO.nn[1]];
    if (t > -900 && t < 1000 && n > -200 && n < 450) return 'Esclusas de Cocolí';
    let best = null, bd = 900; for (const [name, kind, x, z] of PAC_LUGARES) { if (kind === 'city') continue; const d = Math.hypot(p.x - x, p.z - z); if (d < bd) { bd = d; best = name; } }
    if (best) return best;
    return p.z > 2400 ? 'Sector Pacífico' : 'Canal de Panamá';
  }
  // dibuja el mapa en un contexto: centro (cx, cy) en píxeles, escala s (px/m), rotación rot, foco (fx, fz) en metros
  paint(g, cx, cy, s, rot, fx, fz, wide) {
    g.save(); g.translate(cx, cy); g.rotate(rot); g.scale(s, s); g.translate(-fx, -fz);
    g.imageSmoothingEnabled = true;
    const B = this.world, C = this.core;
    g.drawImage(B.cv, B.R.x0, B.R.z0, B.R.x1 - B.R.x0, B.R.z1 - B.R.z0);
    if (s > 0.12) g.drawImage(C.cv, C.R.x0, C.R.z0, C.R.x1 - C.R.x0, C.R.z1 - C.R.z0);
    // buques en movimiento y fondeados, vehículos cercanos
    const a = this.app, ships = [...(a.director?.ships() || []).map(o => o.m.mesh), ...(a.cocoliSim?.ships() || []).map(m => m.mesh)];
    g.fillStyle = '#2a3b55';
    for (const m of ships) { if (!m.visible) continue; const L = m.userData.spec?.length || 200, Bm = m.userData.spec?.beam || 32; g.save(); g.translate(m.position.x, m.position.z); g.rotate(-m.rotation.y); g.fillRect(-Bm / 2, -L / 2, Bm, L); g.restore(); }
    g.restore();
    // destinos y etiquetas (siempre derechos)
    const toScr = (x, z) => { const dx = (x - fx) * s, dz = (z - fz) * s, c = Math.cos(rot), sn = Math.sin(rot); return [cx + dx * c - dz * sn, cy + dx * sn + dz * c]; };
    g.font = `${wide ? 13 : 10}px Segoe UI, Arial`; g.textAlign = 'center';
    for (const d of DESTINOS) {
      const [x, y] = toScr(d.x, d.z); if (!wide && (x < -20 || y < -20 || x > g.canvas.width + 20 || y > g.canvas.height + 20)) continue;
      g.fillStyle = d === this.target ? '#e2452b' : '#1f5fbf'; g.beginPath(); g.arc(x, y, wide ? 6 : 4, 0, 7); g.fill(); g.strokeStyle = '#fff'; g.lineWidth = 1.5; g.stroke();
      if (wide || s > 0.25) { g.fillStyle = '#10202e'; g.strokeStyle = 'rgba(255,255,255,0.85)'; g.lineWidth = 3; g.strokeText(d.name, x, y - 9); g.fillText(d.name, x, y - 9); }
    }
    if (wide) { g.font = '11px Segoe UI, Arial'; g.fillStyle = '#3c4a3a'; for (const [name, kind, x, z] of PAC_LUGARES) { if (!['neighbourhood', 'quarter', 'locality', 'city', 'hamlet', 'suburb'].includes(kind) || s < 0.12 && kind !== 'city') continue; const [px, py] = toScr(x, z); g.fillText(name, px, py); } }
    return toScr;
  }
  update(dt) {
    const a = this.app, show = settings.minimap !== false && a.state === 'play' && !a.hudHidden;
    this.el.classList.toggle('oculto', !show);
    if (this.big) this.drawBig();
    if (!show) return;
    this.acc += dt; if (this.acc < 1 / 30) return; this.acc = 0;
    const g = this.cv.getContext('2d'), W = this.cv.width, H = this.cv.height, p = this.playerPos(), hd = this.heading();
    const rot = settings.mapHeadingUp ? -hd : BEAR, s = (W / 2) / (250 / this.zoom);      // radio visible: 250 m con zoom 1
    g.clearRect(0, 0, W, H); g.save(); g.beginPath(); g.arc(W / 2, H / 2, W / 2 - 2 * this.dpr, 0, 7); g.clip();
    g.fillStyle = '#cfd8c1'; g.fillRect(0, 0, W, H);
    const toScr = this.paint(g, W / 2, H / 2, s, rot, p.x, p.z, false);
    // objetivo: línea hasta el destino y distancia
    if (this.target) { const [tx, ty] = toScr(this.target.x, this.target.z); g.strokeStyle = '#e2452b'; g.setLineDash([6 * this.dpr, 5 * this.dpr]); g.lineWidth = 2 * this.dpr; g.beginPath(); g.moveTo(W / 2, H / 2); g.lineTo(tx, ty); g.stroke(); g.setLineDash([]); }
    g.restore();
    // jugador: flecha con cono de visión
    const ar = hd + rot;
    g.save(); g.translate(W / 2, H / 2); g.rotate(ar);
    const grd = g.createRadialGradient(0, 0, 0, 0, 0, 40 * this.dpr); grd.addColorStop(0, 'rgba(255,255,255,0.45)'); grd.addColorStop(1, 'rgba(255,255,255,0)');
    g.fillStyle = grd; g.beginPath(); g.moveTo(0, 0); g.arc(0, 0, 40 * this.dpr, -Math.PI / 2 - 0.55, -Math.PI / 2 + 0.55); g.closePath(); g.fill();
    g.fillStyle = '#e2452b'; g.strokeStyle = '#fff'; g.lineWidth = 2 * this.dpr; const u = this.dpr; g.beginPath(); g.moveTo(0, -9 * u); g.lineTo(6 * u, 7 * u); g.lineTo(0, 3.5 * u); g.lineTo(-6 * u, 7 * u); g.closePath(); g.fill(); g.stroke();
    g.restore();
    // anillo, norte y escala
    g.strokeStyle = 'rgba(16,32,46,0.85)'; g.lineWidth = 3 * this.dpr; g.beginPath(); g.arc(W / 2, H / 2, W / 2 - 2 * this.dpr, 0, 7); g.stroke();
    const na = rot - BEAR - Math.PI / 2, nr = W / 2 - 11 * this.dpr;           // dirección del norte geográfico en pantalla
    const nx = W / 2 + Math.cos(na) * nr, ny = H / 2 + Math.sin(na) * nr;
    g.fillStyle = '#c8282a'; g.beginPath(); g.arc(nx, ny, 8 * this.dpr, 0, 7); g.fill(); g.fillStyle = '#fff'; g.font = `bold ${10 * this.dpr}px Segoe UI, Arial`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('N', nx, ny + 0.5);
    const meters = [25, 50, 100, 200, 500, 1000].find(m => m * s > W * 0.18) || 1000, bw = meters * s;
    g.fillStyle = 'rgba(16,32,46,0.8)'; g.fillRect(W / 2 - bw / 2, H - 22 * this.dpr, bw, 3 * this.dpr); g.font = `${9 * this.dpr}px Segoe UI, Arial`; g.textBaseline = 'alphabetic'; g.fillText(meters >= 1000 ? '1 km' : meters + ' m', W / 2, H - 26 * this.dpr);
    // zona, coordenadas y destino
    this.el.querySelector('.mm-zona').textContent = this.zoneName(p);
    const dTxt = this.target ? ` · ${this.target.name}: ${Math.round(Math.hypot(this.target.x - p.x, this.target.z - p.z))} m` : '';
    this.el.querySelector('.mm-coord').textContent = `x ${Math.round(p.x)} · z ${Math.round(p.z)} · ${((((-hd + BEAR) * -180 / Math.PI) % 360) + 360) % 360 | 0}°${dTxt}`;
  }
  drawBig() {
    const fc = this.fc, dpr = Math.min(2, window.devicePixelRatio || 1), W = fc.clientWidth * dpr, H = fc.clientHeight * dpr;
    if (fc.width !== W || fc.height !== H) { fc.width = W; fc.height = H; }
    const g = fc.getContext('2d'); g.fillStyle = '#cfd8c1'; g.fillRect(0, 0, W, H);
    this.toScrBig = this.paint(g, W / 2, H / 2, this.view.s * dpr, BEAR, this.view.x, this.view.z, true);
    const p = this.playerPos(), [x, y] = this.toScrBig(p.x, p.z), ar = this.heading() + BEAR;
    g.save(); g.translate(x, y); g.rotate(ar); g.fillStyle = '#e2452b'; g.strokeStyle = '#fff'; g.lineWidth = 2; g.beginPath(); g.moveTo(0, -11 * dpr); g.lineTo(7 * dpr, 8 * dpr); g.lineTo(0, 4 * dpr); g.lineTo(-7 * dpr, 8 * dpr); g.closePath(); g.fill(); g.stroke(); g.restore();
    this.full.querySelector('.mc-leyenda').innerHTML = `<span class="lg agua"></span>Agua <span class="lg calle"></span>Calles <span class="lg edif"></span>Edificios <span class="lg dest"></span>Destinos <span class="lg yo"></span>Usted · ${this.zoneName(p)} (x ${Math.round(p.x)}, z ${Math.round(p.z)})`;
  }
  pickDest(e) {
    if (!this.toScrBig) return; const dpr = Math.min(2, window.devicePixelRatio || 1), r = this.fc.getBoundingClientRect(), mx = (e.clientX - r.left) * dpr, my = (e.clientY - r.top) * dpr;
    let best = null, bd = 14 * dpr; for (const d of DESTINOS) { const [x, y] = this.toScrBig(d.x, d.z), dd = Math.hypot(x - mx, y - my); if (dd < bd) { bd = dd; best = d; } }
    if (best) { this.target = this.target === best ? null : best; this.app.ui?.toast(this.target ? 'Destino marcado: ' + best.name : 'Destino quitado', 'info', 1800); }
  }
}
