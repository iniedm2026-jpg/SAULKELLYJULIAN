// V4.3 · NATURE-01: barrido programático de TODOS los objetos naturales distribuidos (rocas, árboles y palmas) en el área
// principal: ninguna roca a menos de 2 m de un tronco ni bajo una copa, ninguna roca o árbol sobre calles, edificios,
// estacionamientos, esclusas o agua, todas las rocas apoyadas (semienterradas, nunca flotando) y los troncos con el pie
// bajo el suelo. Además, los árboles cercanos a la cámara usan siempre la copa detallada (sin «árboles-roca»).
// Uso: node pruebas/prueba_naturaleza.mjs <HTML> [salida.json]
import path from 'node:path'; import url from 'node:url'; import fs from 'node:fs';
import { launch } from './cdp.mjs';
const [html, out] = process.argv.slice(2);
const b = await launch({ width: 1280, height: 720, headless: true, port: 9354 });
await b.goto(url.pathToFileURL(path.resolve(html)).href);
await b.waitFor('window.__mira && window.__mira.ready', 300000);
const res = await b.eval(`(() => {
  const a = window.__mira, V = a.vegetation.userData, T = a.terrainH, rocks = V.rocks, trees = V.trees;
  const R = { rocas: rocks.length, arboles: trees.length, errores: [] };
  const err = (tipo, o) => { if (R.errores.length < 40) R.errores.push({ tipo, ...o }); };
  // índice de árboles
  const cell = 10, grid = new Map(), key = (i, j) => i * 100003 + j;
  for (const t of trees) { const k = key(Math.floor(t.x / cell), Math.floor(t.z / cell)); (grid.get(k) || grid.set(k, []).get(k)).push(t); }
  const near = (x, z, d) => { const out = []; for (let i = Math.floor((x - d) / cell); i <= Math.floor((x + d) / cell); i++) for (let j = Math.floor((z - d) / cell); j <= Math.floor((z + d) / cell); j++) for (const t of grid.get(key(i, j)) || []) if (Math.hypot(t.x - x, t.z - z) < d) out.push(t); return out; };
  let rockOk = 0;
  for (const [x, y, z, S] of rocks) {
    const ts = near(x, z, S + 2.0 + 6);
    const bad = ts.find(t => Math.hypot(t.x - x, t.z - z) < S + 2.0 + t.W * 0.12 - 1e-6);
    if (bad) err('roca junto a tronco o bajo copa', { x: +x.toFixed(1), z: +z.toFixed(1), S: +S.toFixed(2), arbol: [+bad.x.toFixed(1), +bad.z.toFixed(1)] });
    let hmin = Infinity; for (let i = 0; i < 8; i++) { const q = i / 8 * 6.283; hmin = Math.min(hmin, T(x + Math.cos(q) * S, z + Math.sin(q) * S)); }
    const sunk = hmin - y;                                    // debe estar algo enterrada (>0) y nunca flotar
    if (sunk < 0.05) err('roca flotante', { x: +x.toFixed(1), z: +z.toFixed(1), hundimiento: +sunk.toFixed(2) });
    if (a.siteBlockedAt(x, z, 1.5)) err('roca sobre calle/edificio/estacionamiento', { x, z });
    if (!bad && sunk >= 0.05) rockOk++;
  }
  let treeOnRoad = 0, treeFloat = 0;
  for (const t of trees) {
    if (Math.hypot(t.x, t.z + 200) > 1600) continue;          // área principal
    if (a.siteBlockedAt(t.x, t.z, 0)) { treeOnRoad++; err('árbol sobre calle/edificio', { x: +t.x.toFixed(1), z: +t.z.toFixed(1) }); }
    const r = 0.7, hm = Math.min(T(t.x, t.z), T(t.x + r, t.z), T(t.x - r, t.z), T(t.x, t.z + r), T(t.x, t.z - r));
    if (t.y > hm + 0.01) { treeFloat++; err('tronco con el pie sobre el suelo', { x: +t.x.toFixed(1), z: +t.z.toFixed(1), d: +(t.y - hm).toFixed(2) }); }
  }
  R.rocas_correctas = rockOk; R.arboles_sobre_calles = treeOnRoad; R.troncos_flotantes = treeFloat;
  // LOD: con la cámara en tres sitios alejados, ningún árbol a < 500 m de la cámara usa la copa lejana
  const L = V.lod; let farNear = 0;
  for (const [x, z] of [[0, 0], [-1300, 700], [600, -1500]]) { L.force(x, z); for (const t of trees) if (!t.near && Math.hypot(t.x - x, t.z - z) < 500) farNear++; }
  R.arboles_lejanos_cerca_de_la_camara = farNear; L.force(0, 0);
  return R;
})()`);
const ok = { 'NATURE-01 rocas sin solapes y apoyadas': res.rocas_correctas === res.rocas, 'NATURE-01 sin árboles sobre calles o edificios': res.arboles_sobre_calles === 0, 'NATURE-01 troncos apoyados': res.troncos_flotantes === 0, 'NATURE-01 sin «árboles-roca» cerca de la cámara': res.arboles_lejanos_cerca_de_la_camara === 0 };
res.resultado = ok; res.errores_consola = b.logs.filter(l => /error|excep/i.test(l)).slice(0, 5);
console.log(JSON.stringify(res, null, 1));
if (out) fs.writeFileSync(out, JSON.stringify(res, null, 1));
await b.close();
