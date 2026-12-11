// V5.0 · Diagnóstico general del escenario (herramienta de desarrollo, no visible para el jugador).
// Busca de forma programática los tipos de error de las capturas del paquete V5.0 en TODO el mapa:
//  A) tierra dentro del agua: celdas donde se dibuja agua y el terreno asoma por encima de ella;
//  B) edificios enterrados o flotantes respecto del relieve (huella + franja de 3 m);
//  C) rutas de los buques (Miraflores y Cocolí) que pasan sobre terreno o fuera del agua;
//  D) calles sin puente que cruzan agua;
//  E) resumen de objetos (rocas/árboles) ya cubierto por prueba_naturaleza.mjs.
// Uso: node pruebas/diagnostico.mjs <HTML> [salida.json]
import path from 'node:path'; import url from 'node:url'; import fs from 'node:fs';
import { launch } from './cdp.mjs';
const [html, out] = process.argv.slice(2);
const b = await launch({ width: 1024, height: 600, headless: true, port: 9355 });
await b.goto(url.pathToFileURL(path.resolve(html)).href);
await b.waitFor('window.__mira && window.__mira.ready', 300000);
const res = await b.eval(`(() => {
  const a = window.__mira, D = a.dev, T = D.terrainAt, G = D.WATER_GRID, W = { id: 0, level: 0, inside: false, dist: 0 };
  const R = {};
  // A) celdas de agua dibujada (bloques de 2×2 celdas de la máscara, como water.js) con terreno por encima del agua
  const C2 = 2, nx = Math.floor(G.nx / C2), nz = Math.floor(G.nz / C2), cs = G.step * C2, land = [];
  for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) {
    let id = 0; for (let p = 0; p < C2 && !id; p++) for (let q = 0; q < C2 && !id; q++) id = D.bodyCellsAt(i * C2 + p, j * C2 + q);
    if (!id) continue;
    const lvl = D.BODY[id].nivel, x0 = G.x0 + i * cs, z0 = G.z0 + j * cs;
    let worst = -99, wx = 0, wz = 0;
    for (let u = 0.1; u < 1; u += 0.2) for (let v = 0.1; v < 1; v += 0.2) { const x = x0 + u * cs, z = z0 + v * cs, h = T(x, z) - lvl; if (h > worst) { worst = h; wx = x; wz = z; } }
    const ww = D.waterAt(wx, wz, W); if (worst > 0.15 && ww.inside && ww.dist > 8 && (!D.cocoliDeck || D.cocoliDeck(wx, wz) === null)) land.push([Math.round(wx), Math.round(wz), +worst.toFixed(2), id]);   // sólo bien dentro del agua (no orillas)
  }
  // agrupar en manchas (radio 40 m)
  const blobs = [];
  for (const p of land) { const bl = blobs.find(b => Math.hypot(b.x - p[0], b.z - p[1]) < 40 + b.r); if (bl) { bl.n++; bl.max = Math.max(bl.max, p[2]); bl.r = Math.min(200, bl.r + 4); } else blobs.push({ x: p[0], z: p[1], n: 1, max: p[2], cuerpo: p[3], r: 0 }); }
  R.tierra_en_agua = { celdas: land.length, manchas: blobs.sort((p, q) => q.n - p.n).slice(0, 25) };
  // B) edificios genéricos (OSM): V5.0 · terreno que asoma sobre el piso dentro de la huella (fachada cortada) o en una
  //    franja de 1,5 m alrededor (más de 0,6 m sobre el piso), y piso flotando (más de 1,2 m sobre el terreno sin zócalo)
  const bad = [], flo = []; let nb = 0;
  for (const bd of D.BUILDINGS) {
    const pts = bd.pts; if (pts.length < 3 || bd.floor === undefined) continue;
    const cx = pts.reduce((s, p) => s + p[0], 0) / pts.length, cz = pts.reduce((s, p) => s + p[1], 0) / pts.length;
    nb++;
    const bb = bd.box, inside = (x, z) => { let c = false; for (let i = 0, j = pts.length - 1; i < pts.length; j = i++) { const [xi, zi] = pts[i], [xj, zj] = pts[j]; if ((zi > z) !== (zj > z) && x < (xj - xi) * (z - zi) / (zj - zi) + xi) c = !c; } return c; };
    const edgeD = (x, z) => { let d = 1e9; for (let i = 0, j = pts.length - 1; i < pts.length; j = i++) { const A = pts[j], B = pts[i], vx = B[0] - A[0], vz = B[1] - A[1], L = vx * vx + vz * vz || 1, t = Math.max(0, Math.min(1, ((x - A[0]) * vx + (z - A[1]) * vz) / L)); d = Math.min(d, Math.hypot(x - A[0] - vx * t, z - A[1] - vz * t)); } return d; };
    let worst = -1e9, tmin = 1e9;
    for (let x = bb[0] - 1.5; x <= bb[2] + 1.5; x += 0.75) for (let z = bb[1] - 1.5; z <= bb[3] + 1.5; z += 0.75) {
      const inn = inside(x, z); if (!inn && edgeD(x, z) > 1.5) continue;   // franja real de 1,5 m alrededor del polígono
      const h = T(x, z), lim = inn ? 0 : 0.6;
      if (inn) tmin = Math.min(tmin, h);
      worst = Math.max(worst, h - bd.floor - lim);
    }
    if (worst > 0.05) bad.push({ x: Math.round(cx), z: Math.round(cz), terreno_sobre_piso_m: +worst.toFixed(2) });
    if (bd.base > tmin + 0.05) flo.push({ x: Math.round(cx), z: Math.round(cz), hueco_m: +(bd.base - tmin).toFixed(2) });
  }
  R.edificios = { revisados: nb, enterrados: bad.length, flotantes: flo.length, peores: bad.sort((p, q) => q.terreno_sobre_piso_m - p.terreno_sobre_piso_m).slice(0, 15), flotantes_ej: flo.slice(0, 10) };
  // C) rutas de los buques: terreno bajo el casco (eje y bordes) frente al nivel del agua
  const routes = [];
  for (const ln of Object.values(a.director.lanes)) for (const north of [true, false]) routes.push(['Miraflores ' + ln.id + (north ? ' subida' : ' bajada'), ln.makePath(north), 32.2, 11.6]);
  for (const north of [true, false]) routes.push(['Cocolí ' + (north ? 'subida' : 'bajada'), a.cocoliSim.path(north), 48.2, 14.2]);
  R.rutas = routes.map(([name, p, beam, draft]) => {
    let obst = 0, peor = null;
    for (let s = 0; s <= p.len; s += 10) {
      const [x, z] = p.at(s), [x2, z2] = p.at(Math.min(p.len, s + 5)), dx = x2 - x, dz = z2 - z, l = Math.hypot(dx, dz) || 1, nx2 = -dz / l, nz2 = dx / l;
      for (const o of [-beam / 2, 0, beam / 2]) {
        const px = x + nx2 * o, pz = z + nz2 * o, lvl = name.startsWith('Cocolí') ? a.cocoliSim.levelAtT((px - (-950)) * -0.1051 + (pz - 1454.8) * 0.9945) : a.water.levelAt(px, pz);
        const h = T(px, pz);
        if (h > lvl - 2) { obst++; if (!peor || h - lvl > peor.d) peor = { x: Math.round(px), z: Math.round(pz), d: +(h - lvl).toFixed(1) }; }
      }
    }
    return { ruta: name, largo_m: Math.round(p.len), puntos_obstruidos: obst, peor };
  });
  // D) calles sin puente sobre agua
  const roadWater = [];
  for (const r of D.ROADS) { if (r.bridge || r.cls === 4) continue; for (let k = 0; k < r.pts.length - 1; k++) { const [ax, az] = r.pts[k], [bx, bz] = r.pts[k + 1], n = Math.ceil(Math.hypot(bx - ax, bz - az) / 4); for (let s = 0; s <= n; s++) { const x = ax + (bx - ax) * s / n, z = az + (bz - az) * s / n; const w = D.waterAt(x, z, W); if (w.id && w.inside && w.dist > 3) { roadWater.push([Math.round(x), Math.round(z)]); break; } } } }
  R.calles_sobre_agua = { tramos: roadWater.length, ejemplos: roadWater.slice(0, 12) };
  return R;
})()`);
res.errores_consola = b.logs.filter(l => /error|excep/i.test(l)).slice(0, 5);
console.log(JSON.stringify(res, null, 1));
if (out) fs.writeFileSync(out, JSON.stringify(res, null, 1));
await b.close();
