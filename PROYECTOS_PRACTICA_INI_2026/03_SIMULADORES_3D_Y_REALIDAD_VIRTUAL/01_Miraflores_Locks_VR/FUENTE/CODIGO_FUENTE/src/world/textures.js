// Texturas procedurales (generadas al iniciar en lienzos 2D): sin archivos externos ni licencias de terceros.
// Todas son periódicas (sin costuras) y se aplican con coordenadas UV en metros del mundo.
import * as THREE from 'three';
import { vnoise, fbm, hash2, mulberry32, clamp } from '../core/noise.js';

const cache = new Map();
let maxAniso = 8;
export function setAnisotropy(a) { maxAniso = a; cache.forEach(t => { if (t.isTexture) { t.anisotropy = a; t.needsUpdate = true; } }); }

function canvas(w, h) { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; }

function toTexture(cv, { srgb = true, repeatMeters = 1, wrap = true, mips = true } = {}) {
  const t = new THREE.CanvasTexture(cv);
  t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace;
  if (wrap) { t.wrapS = t.wrapT = THREE.RepeatWrapping; }
  t.repeat.set(1 / repeatMeters, 1 / repeatMeters);
  t.anisotropy = maxAniso;
  t.generateMipmaps = mips;
  t.minFilter = mips ? THREE.LinearMipmapLinearFilter : THREE.LinearFilter;
  t.needsUpdate = true;
  return t;
}

// Mapa de normales a partir de un campo de alturas (Float32Array w*h), periódico.
function normalFromHeight(hgt, w, h, strength = 2) {
  const cv = canvas(w, h), ctx = cv.getContext('2d'), img = ctx.createImageData(w, h), d = img.data;
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const l = hgt[y * w + ((x - 1 + w) % w)], r = hgt[y * w + ((x + 1) % w)];
    const u = hgt[((y - 1 + h) % h) * w + x], dn = hgt[((y + 1) % h) * w + x];
    let nx = (l - r) * strength, ny = (u - dn) * strength, nz = 1;
    const len = Math.hypot(nx, ny, nz); nx /= len; ny /= len; nz /= len;
    const i = (y * w + x) * 4;
    d[i] = (nx * 0.5 + 0.5) * 255; d[i + 1] = (ny * 0.5 + 0.5) * 255; d[i + 2] = (nz * 0.5 + 0.5) * 255; d[i + 3] = 255;
  }
  ctx.putImageData(img, 0, 0);
  return cv;
}

function buildSet(key, w, h, fn, { meters = 1, normalStrength = 2, alpha = false } = {}) {
  if (cache.has(key)) return cache.get(key);
  const col = canvas(w, h), rough = canvas(w, h);
  const cctx = col.getContext('2d'), rctx = rough.getContext('2d');
  const ci = cctx.createImageData(w, h), ri = rctx.createImageData(w, h);
  const hgt = new Float32Array(w * h);
  const out = { r: 0, g: 0, b: 0, a: 1, rough: 0.8, h: 0 };
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    out.a = 1; fn(x, y, out);
    const i = (y * w + x) * 4;
    ci.data[i] = clamp(out.r, 0, 1) * 255; ci.data[i + 1] = clamp(out.g, 0, 1) * 255; ci.data[i + 2] = clamp(out.b, 0, 1) * 255; ci.data[i + 3] = alpha ? clamp(out.a, 0, 1) * 255 : 255;
    const rv = clamp(out.rough, 0, 1) * 255; ri.data[i] = rv; ri.data[i + 1] = rv; ri.data[i + 2] = rv; ri.data[i + 3] = 255;
    hgt[y * w + x] = out.h;
  }
  cctx.putImageData(ci, 0, 0); rctx.putImageData(ri, 0, 0);
  const set = {
    map: toTexture(col, { repeatMeters: meters }),
    roughnessMap: toTexture(rough, { srgb: false, repeatMeters: meters }),
    normalMap: toTexture(normalFromHeight(hgt, w, h, normalStrength), { srgb: false, repeatMeters: meters }),
  };
  cache.set(key, set);
  return set;
}

// ---------------------------------------------------------------- Hormigón de los paramentos (32 m)
export function concreteWall(res = 1024) {
  const M = 32, P = res; // píxeles por textura
  const pxm = P / M;     // píxeles por metro
  // franjas verticales de escurrimiento (dependen de x)
  const streak = new Float32Array(P);
  for (let x = 0; x < P; x++) streak[x] = Math.pow(fbm(x / P * 48, 0.5, 3, 91, 48), 2.2);
  return buildSet('concreteWall' + res, P, P, (x, y, o) => {
    const u = x / P, v = y / P;
    const big = fbm(u * 6, v * 6, 4, 1, 6);
    const fine = fbm(u * 96, v * 96, 3, 2, 96);
    const pores = vnoise(u * 420, v * 420, 3, 420);
    const s = streak[x] * (0.55 + 0.45 * fbm(u * 24, v * 3, 3, 7, 24)) ;
    // juntas: horizontales cada 1.5 m (tongadas), verticales cada 16 m (monolitos)
    const yy = (y / pxm) % 1.5, xx = (x / pxm) % 16;
    const jointH = yy < 0.035 ? 1 : 0;
    const jointV = xx < 0.06 ? 1 : 0;
    let base = 0.56 + 0.10 * (big - 0.5) + 0.05 * (fine - 0.5);
    base -= s * 0.22;                       // manchas oscuras de escurrimiento
    base -= jointH * 0.05 + jointV * 0.12;
    base -= (pores > 0.86 ? 0.06 : 0);
    const tint = 0.02 * (fbm(u * 3, v * 3, 2, 13, 3) - 0.5);
    o.r = base * 1.0 + tint; o.g = base * 0.985; o.b = base * 0.94 - tint;
    // eflorescencia/óxido leve
    const rust = Math.max(0, fbm(u * 10, v * 10, 3, 17, 10) - 0.68) * 1.6;
    o.r += rust * 0.10; o.g += rust * 0.04;
    o.rough = 0.86 + 0.1 * fine - s * 0.1;
    o.h = fine * 0.5 + pores * 0.25 - jointH * 0.6 - jointV * 0.9 + big * 0.3;
  }, { meters: M, normalStrength: 3.0 });
}

// ---------------------------------------------------------------- Losas de la corona (16 m)
export function concreteDeck(res = 1024) {
  const M = 16, P = res, pxm = P / M;
  return buildSet('concreteDeck' + res, P, P, (x, y, o) => {
    const u = x / P, v = y / P;
    const big = fbm(u * 4, v * 4, 4, 21, 4), fine = fbm(u * 128, v * 128, 3, 22, 128);
    const slabX = (x / pxm) % 4, slabZ = (y / pxm) % 8;
    const joint = (slabX < 0.03 || slabZ < 0.03) ? 1 : 0;
    const cell = hash2(Math.floor(x / pxm / 4), Math.floor(y / pxm / 8), 5);
    let b = 0.63 + 0.07 * (big - 0.5) + 0.04 * (fine - 0.5) + 0.04 * (cell - 0.5) - joint * 0.16;
    const stain = Math.max(0, fbm(u * 8, v * 8, 4, 23, 8) - 0.6) * 0.5;
    b -= stain;
    o.r = b; o.g = b * 0.99; o.b = b * 0.955;
    o.rough = 0.9 - stain * 0.3;
    o.h = fine * 0.4 - joint * 0.8 + big * 0.2;
  }, { meters: M, normalStrength: 2.0 });
}

// ---------------------------------------------------------------- Acero pintado y remachado de las hojas (8 m)
export function steelPlate(res = 1024) {
  const M = 8, P = res, pxm = P / M;
  return buildSet('steelPlate' + res, P, P, (x, y, o) => {
    const u = x / P, v = y / P;
    const mx = x / pxm, my = y / pxm;
    const px = mx % 2.0, py = my % 1.25;              // planchas de 2.0 x 1.25 m
    const seam = (px < 0.025 || py < 0.025) ? 1 : 0;
    // filas de remaches a 8 cm de cada junta, paso 10 cm
    let rivet = 0;
    const rx = (px - 0.08), ry = (py - 0.08);
    const nearV = Math.abs(rx) < 0.03 || Math.abs(px - 1.92) < 0.03;
    const nearH = Math.abs(ry) < 0.03 || Math.abs(py - 1.17) < 0.03;
    if (nearV) { const t = (my % 0.1) - 0.05; const dx = Math.min(Math.abs(rx), Math.abs(px - 1.92)); const r = Math.hypot(dx, t); if (r < 0.022) rivet = 1 - r / 0.022; }
    if (nearH) { const t = (mx % 0.1) - 0.05; const dy = Math.min(Math.abs(ry), Math.abs(py - 1.17)); const r = Math.hypot(dy, t); if (r < 0.022) rivet = Math.max(rivet, 1 - r / 0.022); }
    const girder = (my % 2.5) < 0.18 ? 1 : 0;          // vigas horizontales cada 2.5 m
    const big = fbm(u * 5, v * 5, 4, 31, 5), fine = fbm(u * 80, v * 80, 3, 32, 80);
    const rustStreak = Math.pow(Math.max(0, fbm(u * 30, v * 2, 3, 33, 30) - 0.45), 1.5) * 1.6;
    const blotch = Math.max(0, fbm(u * 12, v * 12, 4, 34, 12) - 0.62) * 2.2;
    let b = 0.24 + 0.05 * (big - 0.5) + 0.02 * (fine - 0.5) - seam * 0.05 + girder * 0.03 + rivet * 0.05;
    o.r = b * 0.96 + rustStreak * 0.18 + blotch * 0.16;
    o.g = b * 1.0 + rustStreak * 0.08 + blotch * 0.07;
    o.b = b * 1.02 + rustStreak * 0.02;
    o.rough = 0.55 + 0.25 * big + blotch * 0.3 + rustStreak * 0.2;
    o.h = rivet * 0.9 - seam * 0.5 + girder * 0.6 + fine * 0.1;
  }, { meters: M, normalStrength: 4.0 });
}

// ---------------------------------------------------------------- Césped tropical (4 m)
export function grass(res = 512) {
  const M = 4, P = res;
  return buildSet('grass' + res, P, P, (x, y, o) => {
    const u = x / P, v = y / P;
    const blades = vnoise(u * 300, v * 80, 41, 300) * 0.6 + vnoise(u * 90, v * 260, 42, 90) * 0.4;
    const clump = fbm(u * 8, v * 8, 4, 43, 8), dry = Math.max(0, fbm(u * 3, v * 3, 3, 44, 3) - 0.55) * 2;
    const g = 0.36 + 0.15 * blades + 0.08 * (clump - 0.5);
    o.r = g * 0.66 + dry * 0.12; o.g = g * 0.86 + dry * 0.05; o.b = g * 0.36;
    o.rough = 0.95;
    o.h = blades;
  }, { meters: M, normalStrength: 2.5 });
}

// ---------------------------------------------------------------- Suelo natural (detalle, 8 m) en gris neutro
export function groundDetail(res = 512) {
  const M = 8, P = res;
  return buildSet('ground' + res, P, P, (x, y, o) => {
    const u = x / P, v = y / P;
    const n = fbm(u * 16, v * 16, 5, 51, 16), f = vnoise(u * 200, v * 200, 52, 200);
    const b = 0.78 + 0.28 * (n - 0.5) + 0.12 * (f - 0.5);
    o.r = b; o.g = b; o.b = b; o.rough = 0.95; o.h = n * 0.6 + f * 0.4;
  }, { meters: M, normalStrength: 2.0 });
}

// ---------------------------------------------------------------- Tejas de barro (3 m)
export function roofTiles(res = 512) {
  const M = 3, P = res, pxm = P / M;
  return buildSet('roof' + res, P, P, (x, y, o) => {
    const mx = x / pxm, my = y / pxm;
    const row = Math.floor(my / 0.3), off = (row % 2) * 0.1;
    const cx = ((mx + off) % 0.2) / 0.2, cy = (my % 0.3) / 0.3;
    const curve = Math.sin(cx * Math.PI);
    const tileId = hash2(Math.floor((mx + off) / 0.2), row, 61);
    const shade = 0.75 + 0.25 * curve - (cy > 0.92 ? 0.25 : 0) ;
    const dirt = fbm(x / P * 6, y / P * 6, 3, 62, 6);
    o.r = (0.62 + 0.12 * tileId) * shade - dirt * 0.08; o.g = (0.27 + 0.06 * tileId) * shade - dirt * 0.05; o.b = (0.16 + 0.04 * tileId) * shade - dirt * 0.03;
    o.rough = 0.8; o.h = curve * 0.8 - (cy > 0.92 ? 0.6 : 0);
  }, { meters: M, normalStrength: 3.5 });
}

// ---------------------------------------------------------------- Estuco blanco envejecido (4 m)
export function stucco(res = 512) {
  const M = 4, P = res;
  return buildSet('stucco' + res, P, P, (x, y, o) => {
    const u = x / P, v = y / P;
    const n = fbm(u * 10, v * 10, 5, 71, 10), f = vnoise(u * 300, v * 300, 72, 300);
    const streak = Math.max(0, fbm(u * 20, v * 2.5, 3, 73, 20) - 0.6) * 0.5;
    const b = 0.88 + 0.06 * (n - 0.5) + 0.03 * (f - 0.5) - streak * 0.3;
    o.r = b; o.g = b * 0.985; o.b = b * 0.95; o.rough = 0.85; o.h = f * 0.5 + n * 0.5;
  }, { meters: M, normalStrength: 1.2 });
}

// ---------------------------------------------------------------- Asfalto (8 m)
export function asphalt(res = 512) {
  const M = 8, P = res;
  return buildSet('asphalt' + res, P, P, (x, y, o) => {
    const u = x / P, v = y / P;
    const g = vnoise(u * 500, v * 500, 81, 500), n = fbm(u * 6, v * 6, 4, 82, 6);
    const b = 0.16 + 0.05 * g + 0.05 * (n - 0.5) + (g > 0.93 ? 0.08 : 0);
    o.r = b; o.g = b; o.b = b * 1.03; o.rough = 0.92 - (n > 0.7 ? 0.1 : 0); o.h = g;
  }, { meters: M, normalStrength: 1.5 });
}

// ---------------------------------------------------------------- Follaje (copas de árboles), 6 m
export function foliage(res = 512) {
  const M = 6, P = res;
  return buildSet('foliage' + res, P, P, (x, y, o) => {
    const u = x / P, v = y / P;
    const leaves = vnoise(u * 90, v * 90, 91, 90) * 0.55 + vnoise(u * 220, v * 220, 92, 220) * 0.45;
    const clusters = fbm(u * 12, v * 12, 4, 93, 12);
    const gaps = leaves * clusters;
    const b = 0.35 + 0.65 * gaps;
    o.r = b * 0.85; o.g = b; o.b = b * 0.75; o.rough = 0.9; o.h = gaps;
  }, { meters: M, normalStrength: 5.0 });
}

// ---------------------------------------------------------------- V3 · Racimo de hojas (tarjetas de follaje con transparencia)
// Hojas elípticas dibujadas a mano alzada por código (sin recursos externos); el tono final lo da el color de cada árbol.
export function leafCluster(res = 256) {
  if (cache.has('leafc' + res)) return cache.get('leafc' + res);
  const cv = canvas(res, res), ctx = cv.getContext('2d'), rnd = mulberry32(4242), R = res / 2;
  for (let i = 0; i < res * 3.2; i++) {
    const a = rnd() * Math.PI * 2, r = Math.sqrt(rnd()) * R * 0.92, x = R + Math.cos(a) * r, y = R + Math.sin(a) * r * 0.9;
    const L = res * (0.035 + rnd() * 0.05), W = L * (0.35 + rnd() * 0.2), ang = rnd() * Math.PI;
    const shade = 105 + (rnd() * 80 | 0) - (r / R) * 30, g = Math.min(255, shade + 22);
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang);
    ctx.fillStyle = `rgb(${shade * 0.78 | 0},${g | 0},${shade * 0.58 | 0})`;
    ctx.beginPath(); ctx.ellipse(0, 0, L, W, 0, 0, Math.PI * 2); ctx.fill();
    ctx.strokeStyle = 'rgba(40,60,20,0.35)'; ctx.lineWidth = 1; ctx.beginPath(); ctx.moveTo(-L, 0); ctx.lineTo(L, 0); ctx.stroke();
    ctx.restore();
  }
  const t = toTexture(cv, { wrap: false });
  cache.set('leafc' + res, t);
  return t;
}

// ---------------------------------------------------------------- Hoja de palma (con transparencia)
export function palmFrond() {
  if (cache.has('frond')) return cache.get('frond');
  const W = 128, H = 512, cv = canvas(W, H), ctx = cv.getContext('2d');
  ctx.clearRect(0, 0, W, H);
  ctx.strokeStyle = '#4f6b2a'; ctx.lineWidth = 3;
  ctx.beginPath(); ctx.moveTo(W / 2, H); ctx.lineTo(W / 2, 0); ctx.stroke();
  const rnd = mulberry32(7);
  for (let i = 0; i < 70; i++) {
    const t = i / 70, y = H - t * H;
    const len = (W / 2 - 4) * Math.sin(Math.PI * Math.min(1, t * 1.05 + 0.05)) * (0.85 + 0.15 * rnd());
    for (const s of [-1, 1]) {
      const g = 90 + rnd() * 50 | 0;
      ctx.strokeStyle = `rgb(${50 + rnd() * 30 | 0},${g},${30 + rnd() * 20 | 0})`;
      ctx.lineWidth = 2.2;
      ctx.beginPath(); ctx.moveTo(W / 2, y); ctx.quadraticCurveTo(W / 2 + s * len * 0.5, y - 6, W / 2 + s * len, y - 18 - rnd() * 8); ctx.stroke();
    }
  }
  const t = toTexture(cv, { wrap: false });
  cache.set('frond', t);
  return t;
}

// ---------------------------------------------------------------- Rejilla metálica (1 m) con transparencia
export function grating() {
  if (cache.has('grating')) return cache.get('grating');
  const P = 128, cv = canvas(P, P), ctx = cv.getContext('2d');
  ctx.clearRect(0, 0, P, P);
  ctx.fillStyle = '#5d6063';
  for (let i = 0; i < P; i += 16) ctx.fillRect(i, 0, 4, P);      // portantes
  for (let j = 0; j < P; j += 32) ctx.fillRect(0, j, P, 3);      // travesaños
  const t = toTexture(cv, { repeatMeters: 1 });
  cache.set('grating', t);
  return t;
}

// ---------------------------------------------------------------- Normales del agua (oleaje fino), 24 m
export function waterNormals(res = 512) {
  if (cache.has('waterN' + res)) return cache.get('waterN' + res);
  const P = res, hgt = new Float32Array(P * P);
  for (let y = 0; y < P; y++) for (let x = 0; x < P; x++) {
    const u = x / P, v = y / P;
    hgt[y * P + x] = fbm(u * 8, v * 8, 5, 101, 8, 2, 0.55) + 0.35 * fbm(u * 3 + 0.3, v * 5, 3, 102, 3);
  }
  const t = toTexture(normalFromHeight(hgt, P, P, 9), { srgb: false, repeatMeters: 24 });
  cache.set('waterN' + res, t);
  return t;
}

// ---------------------------------------------------------------- Ruido genérico (variación a gran escala)
export function macroNoise() {
  if (cache.has('macro')) return cache.get('macro');
  const P = 256, cv = canvas(P, P), ctx = cv.getContext('2d'), img = ctx.createImageData(P, P);
  for (let y = 0; y < P; y++) for (let x = 0; x < P; x++) {
    const i = (y * P + x) * 4;
    img.data[i] = fbm(x / P * 4, y / P * 4, 5, 111, 4) * 255;
    img.data[i + 1] = fbm(x / P * 16, y / P * 16, 4, 112, 16) * 255;
    img.data[i + 2] = vnoise(x / P * 64, y / P * 64, 113, 64) * 255;
    img.data[i + 3] = 255;
  }
  ctx.putImageData(img, 0, 0);
  const t = toTexture(cv, { srgb: false });
  cache.set('macro', t);
  return t;
}

// ---------------------------------------------------------------- Fachada con ventanas (edificios)
export function facade({ key, w = 512, h = 512, wall = '#d9cfb8', glass = '#2c3a44', cols = 6, rows = 4, frame = '#f2efe8', band = null }) {
  if (cache.has(key)) return cache.get(key);
  const cv = canvas(w, h), ctx = cv.getContext('2d');
  ctx.fillStyle = wall; ctx.fillRect(0, 0, w, h);
  const rnd = mulberry32(w + h + cols);
  for (let i = 0; i < 4000; i++) { ctx.fillStyle = `rgba(0,0,0,${rnd() * 0.04})`; ctx.fillRect(rnd() * w, rnd() * h, 2 + rnd() * 6, 2 + rnd() * 6); }
  const cw = w / cols, rh = h / rows;
  for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
    const x = c * cw + cw * 0.18, y = r * rh + rh * 0.22, ww = cw * 0.64, hh = rh * 0.56;
    ctx.fillStyle = frame; ctx.fillRect(x - 3, y - 3, ww + 6, hh + 6);
    const g = ctx.createLinearGradient(x, y, x + ww, y + hh);
    g.addColorStop(0, glass); g.addColorStop(0.6, '#4b6270'); g.addColorStop(1, glass);
    ctx.fillStyle = g; ctx.fillRect(x, y, ww, hh);
    ctx.fillStyle = frame; ctx.fillRect(x + ww / 2 - 1.5, y, 3, hh);
  }
  if (band) { ctx.fillStyle = band; ctx.fillRect(0, h - h * 0.04, w, h * 0.04); }
  const t = toTexture(cv, { wrap: true });
  cache.set(key, t);
  return t;
}

// ---------------------------------------------------------------- Rótulos de texto
export function textTexture(lines, { w = 1024, h = 256, bg = null, color = '#111', font = 'bold 120px Segoe UI, Arial', key, align = 'center', stroke = null } = {}) {
  const k = key || ('txt:' + lines.join('|') + w + h + color + font + bg);
  if (cache.has(k)) return cache.get(k);
  const cv = canvas(w, h), ctx = cv.getContext('2d');
  if (bg) { ctx.fillStyle = bg; ctx.fillRect(0, 0, w, h); } else ctx.clearRect(0, 0, w, h);
  ctx.fillStyle = color; ctx.font = font; ctx.textAlign = align; ctx.textBaseline = 'middle';
  const lh = h / lines.length;
  lines.forEach((l, i) => {
    const x = align === 'center' ? w / 2 : 20;
    if (stroke) { ctx.strokeStyle = stroke; ctx.lineWidth = 6; ctx.strokeText(l, x, lh * (i + 0.5)); }
    ctx.fillText(l, x, lh * (i + 0.5));
  });
  const t = toTexture(cv, { wrap: false });
  cache.set(k, t);
  return t;
}

// ---------------------------------------------------------------- Contenedores (lateral corrugado), por color
export function containerSide() {
  if (cache.has('container')) return cache.get('container');
  const W = 256, H = 64, cv = canvas(W, H), ctx = cv.getContext('2d');
  ctx.fillStyle = '#ffffff'; ctx.fillRect(0, 0, W, H);
  for (let x = 0; x < W; x += 6) { ctx.fillStyle = 'rgba(0,0,0,0.16)'; ctx.fillRect(x, 0, 2, H); ctx.fillStyle = 'rgba(255,255,255,0.25)'; ctx.fillRect(x + 3, 0, 1, H); }
  ctx.fillStyle = 'rgba(0,0,0,0.25)'; ctx.fillRect(0, 0, W, 3); ctx.fillRect(0, H - 3, W, 3); ctx.fillRect(0, 0, 3, H); ctx.fillRect(W - 3, 0, 3, H);
  const rnd = mulberry32(3);
  for (let i = 0; i < 300; i++) { ctx.fillStyle = `rgba(90,50,20,${rnd() * 0.12})`; ctx.fillRect(rnd() * W, rnd() * H, 1 + rnd() * 4, 1 + rnd() * 10); }
  const t = toTexture(cv, { wrap: false });
  cache.set('container', t);
  return t;
}
