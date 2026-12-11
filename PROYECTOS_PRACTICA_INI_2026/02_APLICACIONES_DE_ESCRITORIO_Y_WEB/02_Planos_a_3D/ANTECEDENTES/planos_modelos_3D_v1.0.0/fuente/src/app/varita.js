/* Contorno automático («varita») y detección de todas las piezas de una vista. Trabaja sobre la imagen del plano (PDF o
   imagen), así sirve para planos vectoriales y escaneados:
     1. las líneas oscuras son paredes (umbral de luminancia); se engrosan «cierre» píxeles para tapar huecos pequeños;
     2. relleno por inundación desde el clic; si llega al borde de la imagen la región no está cerrada en la vista;
     3. la región crece sobre las paredes hasta el eje de la línea dibujada (distancia medida), con una dilatación
        circular exacta;
     4. se siguen los bordes píxel a píxel (todas las curvas cerradas), la mayor es el contorno y las demás, si son
        suficientemente grandes, son huecos; se simplifican (Douglas–Peucker) y se detectan círculos. */
import { simplificarCerrado, ajustarCirculo, areaPoligono, dentroPoligono } from './util.js';

function paredes(img, umbral, cierre) {
  const { width: W, height: H, data } = img, N = W * H;
  const pared = new Uint8Array(N);
  for (let i = 0, j = 0; i < N; i++, j += 4) {
    const a = data[j + 3] / 255;
    const lum = (0.299 * data[j] + 0.587 * data[j + 1] + 0.114 * data[j + 2]) * a + 255 * (1 - a);
    if (lum < umbral) pared[i] = 1;
  }
  return { W, H, N, pared, muro: cierre > 0 ? dilatar(pared, W, H, cierre) : pared };
}
// inundación por líneas horizontales desde «semilla»: marca con «valor» en reg; devuelve área, caja y si toca el borde
function inundar(muro, W, H, semilla, reg, valor, limite = Infinity) {
  const pila = [semilla]; let area = 0, borde = false, x0 = W, y0 = H, x1 = -1, y1 = -1;
  while (pila.length) {
    const k = pila.pop(); if (reg[k] || muro[k]) continue;
    const y = (k / W) | 0, f = y * W; let xa = k - f, xb = xa;
    while (xa > 0 && !muro[f + xa - 1] && !reg[f + xa - 1]) xa--;
    while (xb < W - 1 && !muro[f + xb + 1] && !reg[f + xb + 1]) xb++;
    if (xa === 0 || xb === W - 1 || y === 0 || y === H - 1) borde = true;
    if (xa < x0) x0 = xa; if (xb > x1) x1 = xb; if (y < y0) y0 = y; if (y > y1) y1 = y;
    let arribaAbierto = false, abajoAbierto = false;
    for (let x = xa; x <= xb; x++) {
      const kk = f + x; reg[kk] = valor; area++;
      if (y > 0) { const u = kk - W; const libre = !reg[u] && !muro[u]; if (libre && !arribaAbierto) pila.push(u); arribaAbierto = libre; }
      if (y < H - 1) { const d = kk + W; const libre = !reg[d] && !muro[d]; if (libre && !abajoAbierto) pila.push(d); abajoAbierto = libre; }
    }
    if (area > limite) break;
  }
  return { area, borde, caja: [x0, y0, x1, y1] };
}
// pasos 3 y 4 sobre una región binaria (reg = 1 dentro)
function contornoRegion(reg, pared, muro, W, H, op, cierre) {
  const N = W * H;
  const grosor = medirGrosor(reg, pared, W, H, cierre + 2);
  const crecer = Math.max(cierre, Math.round(grosor));
  let final = reg;
  if (crecer > 0) {
    final = dilatarRedondo(reg, W, H, crecer);
    for (let i = 0; i < N; i++) if (final[i] && !reg[i] && !muro[i] && !pared[i]) final[i] = 0;   // solo crece sobre las líneas
  }
  const lazos = seguirBordes(final, W, H);
  if (!lazos.length) return null;
  lazos.sort((a, b) => Math.abs(b.area) - Math.abs(a.area));
  const ext = lazos[0], eps = op.tolerancia ?? 0.9;
  const exterior = simplificarCerrado(ext.puntos, eps);
  const res = { exterior, grosor };
  const circ = esCirculo(ext.puntos, exterior, 0.02);
  if (circ) res.circulo = circ;
  if (op.huecos !== false) {
    res.huecos = [];
    const minimo = Math.abs(ext.area) * (op.huecoMinimo ?? 0.004);
    for (const l of lazos.slice(1)) {
      if (Math.sign(l.area) === Math.sign(ext.area) || Math.abs(l.area) < Math.max(minimo, 30)) continue;
      const pts = simplificarCerrado(l.puntos, eps);
      if (pts.length < 3) continue;
      const c = esCirculo(l.puntos, pts, 0.03);
      res.huecos.push(c ? { circulo: c, puntos: pts } : { puntos: pts });
    }
  }
  return res;
}

export function detectarContorno(img, x0, y0, op = {}) {
  const umbral = op.umbral ?? 170, cierre = op.cierre ?? 1;
  const { W, H, N, pared, muro } = paredes(img, umbral, cierre);
  x0 = Math.round(x0); y0 = Math.round(y0);
  if (x0 < 0 || y0 < 0 || x0 >= W || y0 >= H) return { error: 'El punto está fuera de la imagen.' };
  // semilla: si el clic cae en una línea se busca el píxel libre más cercano
  let semilla = y0 * W + x0;
  if (muro[semilla]) {
    let mejor = -1, dm = Infinity;
    for (let dy = -8; dy <= 8; dy++) for (let dx = -8; dx <= 8; dx++) {
      const x = x0 + dx, y = y0 + dy; if (x < 0 || y < 0 || x >= W || y >= H) continue;
      const k = y * W + x; if (!muro[k] && dx * dx + dy * dy < dm) { dm = dx * dx + dy * dy; mejor = k; }
    }
    if (mejor < 0) return { error: 'El clic cae sobre una zona rellena o una línea gruesa. Haz clic dentro de la pieza.' };
    semilla = mejor;
  }
  const reg = new Uint8Array(N);
  const { area, borde } = inundar(muro, W, H, semilla, reg, 1, N * 0.7);
  if (borde) return { error: 'La región no está cerrada dentro de la vista (llega al borde). Aleja la vista para que la pieza se vea entera o usa el polígono.', fuga: true };
  if (area > N * 0.6) return { error: 'La región es demasiado grande: parece el fondo de la hoja. Acerca la vista a la pieza.', fuga: true };
  if (area < 12) return { error: 'La región es demasiado pequeña. Amplía la vista.' };
  const r = contornoRegion(reg, pared, muro, W, H, op, cierre);
  if (!r) return { error: 'No se encontró el contorno.' };
  r.area = area;
  return r;
}

// Todas las zonas cerradas de una imagen (una vista del plano): cada una con su contorno, sus huecos y si es círculo.
// Se descartan el fondo (lo que toca el borde), las zonas diminutas (interior de letras, flechas), los globos (círculos
// pequeños con texto dentro) y, si se pide, los agujeros (zona que coincide con un hueco de otra).
export function detectarRegiones(img, op = {}) {
  const umbral = op.umbral ?? 170, cierre = op.cierre ?? 1;
  const { W, H, N, pared, muro } = paredes(img, umbral, cierre);
  const etiqueta = new Int32Array(N), zonas = [];
  const minimo = Math.max(60, N * (op.areaMinima ?? 0.0004));
  let id = 0;
  for (let k = 0; k < N; k++) {
    if (etiqueta[k] || muro[k]) continue;
    id++;
    const z = inundar(muro, W, H, k, etiqueta, id);
    if (!z.borde && z.area >= minimo && z.area < N * 0.5) zonas.push({ id, ...z });
    if (zonas.length > (op.maximo ?? 400)) break;
  }
  const out = [];
  for (const z of zonas) {
    // recorte alrededor de la zona (con margen para crecer hasta el eje de la línea)
    const m = cierre + 40, [cx0, cy0, cx1, cy1] = z.caja;
    const x0 = Math.max(0, cx0 - m), y0 = Math.max(0, cy0 - m), x1 = Math.min(W - 1, cx1 + m), y1 = Math.min(H - 1, cy1 + m);
    const w = x1 - x0 + 1, hh = y1 - y0 + 1;
    const reg = new Uint8Array(w * hh), pr = new Uint8Array(w * hh), mu = new Uint8Array(w * hh);
    let tinta = 0, dentro = 0;
    for (let y = 0; y < hh; y++) for (let x = 0; x < w; x++) {
      const k = (y + y0) * W + (x + x0), q = y * w + x;
      reg[q] = etiqueta[k] === z.id ? 1 : 0; pr[q] = pared[k]; mu[q] = muro[k];
    }
    const r = contornoRegion(reg, pr, mu, w, hh, op, cierre);
    if (!r) continue;
    const mover = ([x, y]) => [x + x0, y + y0];
    r.exterior = r.exterior.map(mover);
    if (r.circulo) { r.circulo.cx += x0; r.circulo.cy += y0; }
    for (const hu of r.huecos || []) { hu.puntos = hu.puntos.map(mover); if (hu.circulo) { hu.circulo.cx += x0; hu.circulo.cy += y0; } }
    // tinta dentro (texto): un globo es un círculo pequeño con un número dentro
    if (r.circulo) {
      const { cx, cy, r: rr } = r.circulo;
      for (let y = Math.floor(cy - rr); y <= cy + rr; y++) for (let x = Math.floor(cx - rr); x <= cx + rr; x++) {
        if (x < 0 || y < 0 || x >= W || y >= H || Math.hypot(x + 0.5 - cx, y + 0.5 - cy) > rr * 0.75) continue;
        dentro++; if (pared[y * W + x]) tinta++;
      }
      r.globo = rr < Math.hypot(W, H) * 0.035 && dentro > 0 && tinta / dentro > 0.02;
    }
    r.area = z.area; r.zona = z.id;
    out.push(r);
  }
  // Una zona que llena un hueco de otra es un agujero (o un perno dibujado en él), no una pieza. El borde del hueco queda
  // entre el borde interior de la línea (área inundada de la zona) y su eje (contorno de la zona), según el grosor.
  for (const r of out) {
    const c = r.circulo ? [r.circulo.cx, r.circulo.cy] : r.exterior[0];
    const areaR = Math.abs(areaPoligono(r.exterior));
    r.esHueco = out.some(o => o !== r && (o.huecos || []).some(hu => {
      if (!dentroPoligono(c, hu.puntos)) return false;
      const ah = Math.abs(areaPoligono(hu.puntos));
      return ah >= r.area * 0.8 && ah <= areaR * 1.25;
    }));
  }
  return out.filter(r => !(op.sinGlobos !== false && r.globo) && !(op.sinHuecos !== false && r.esHueco));
}

// ¿Es un círculo? El borde en píxeles solo guarda las esquinas de la escalera; se remuestrea a paso fijo para que el ajuste
// vea todo el contorno (si no, un cuadrado, con 4 puntos, «encaja» en un círculo). Un polígono con pocos vértices tras
// simplificar no es un círculo.
function esCirculo(borde, simplificado, tolRel) {
  if (simplificado.length < 10) return null;
  const pts = [];
  for (let i = 0; i < borde.length; i++) {
    const a = borde[i], b = borde[(i + 1) % borde.length], L = Math.hypot(b[0] - a[0], b[1] - a[1]);
    for (let t = 0; t < L; t += 1.5) pts.push([a[0] + (b[0] - a[0]) * t / L, a[1] + (b[1] - a[1]) * t / L]);
  }
  const c = ajustarCirculo(pts);
  if (!c || c.r < 3) return null;
  // error máximo, no solo el medio: un cuadrado redondeado no pasa
  let max = 0; for (const [x, y] of pts) max = Math.max(max, Math.abs(Math.hypot(x - c.cx, y - c.cy) - c.r));
  return c.rms < Math.max(0.6, c.r * tolRel) && max < Math.max(1.6, c.r * tolRel * 3) ? { cx: c.cx, cy: c.cy, r: c.r } : null;
}

// Dilatación circular de radio r con la transformada de distancia euclídea exacta (Felzenszwalb y Huttenlocher): una
// dilatación cuadrada crecería √2 veces más en diagonal y agrandaría los círculos.
function dilatarRedondo(m, W, H, r) {
  const INF = 1e12, d = new Float64Array(W * H);
  for (let i = 0; i < d.length; i++) d[i] = m[i] ? 0 : INF;
  const n = Math.max(W, H), f = new Float64Array(n), g = new Float64Array(n), v = new Int32Array(n), z = new Float64Array(n + 1);
  const corte = (q, p) => ((f[q] + q * q) - (f[p] + p * p)) / (2 * q - 2 * p);
  const pasada = (len) => {
    // envolvente inferior de parábolas: g[q] = min_p (q − p)² + f[p]
    let k = 0; v[0] = 0; z[0] = -Infinity; z[1] = Infinity;
    for (let q = 1; q < len; q++) {
      let s = corte(q, v[k]);
      while (s <= z[k]) { k--; s = corte(q, v[k]); }
      k++; v[k] = q; z[k] = s; z[k + 1] = Infinity;
    }
    k = 0;
    for (let q = 0; q < len; q++) { while (z[k + 1] < q) k++; const p = v[k]; g[q] = (q - p) * (q - p) + f[p]; }
  };
  for (let x = 0; x < W; x++) { for (let y = 0; y < H; y++) f[y] = d[y * W + x]; pasada(H); for (let y = 0; y < H; y++) d[y * W + x] = g[y]; }
  for (let y = 0; y < H; y++) { const o = y * W; for (let x = 0; x < W; x++) f[x] = d[o + x]; pasada(W); for (let x = 0; x < W; x++) d[o + x] = g[x]; }
  const out = new Uint8Array(W * H), r2 = (r + 0.5) * (r + 0.5);
  for (let i = 0; i < out.length; i++) if (d[i] <= r2) out[i] = 1;
  return out;
}

// dilatación cuadrada de radio r (dos pasadas separables)
function dilatar(m, W, H, r) {
  const t = new Uint8Array(m.length), o = new Uint8Array(m.length);
  for (let y = 0; y < H; y++) {
    let ult = -1e9; const f = y * W;
    for (let x = 0; x < W; x++) { if (m[f + x]) ult = x; if (x - ult <= r) t[f + x] = 1; }
    ult = 1e9;
    for (let x = W - 1; x >= 0; x--) { if (m[f + x]) ult = x; if (ult - x <= r) t[f + x] = 1; }
  }
  for (let x = 0; x < W; x++) {
    let ult = -1e9;
    for (let y = 0; y < H; y++) { if (t[y * W + x]) ult = y; if (y - ult <= r) o[y * W + x] = 1; }
    ult = 1e9;
    for (let y = H - 1; y >= 0; y--) { if (t[y * W + x]) ult = y; if (ult - y <= r) o[y * W + x] = 1; }
  }
  return o;
}

// Mediana de la distancia desde el borde de la región hasta el eje de la línea que la cierra: se cruza el hueco que
// dejó el cierre (píxeles que no son línea) y se recorre la línea; distancia = hueco + mitad del grosor.
function medirGrosor(reg, pared, W, H, salto) {
  const muestras = [];
  const paso = Math.max(1, Math.floor(Math.sqrt(W * H) / 300));
  const dentro = (x, y) => x >= 0 && y >= 0 && x < W && y < H;
  for (let y = 1; y < H - 1; y += paso) for (let x = 1; x < W - 1; x += paso) {
    const k = y * W + x; if (!reg[k]) continue;
    for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
      const v = k + dx + dy * W; if (reg[v]) continue;
      let xx = x + dx, yy = y + dy, s = 0, n = 0;
      while (dentro(xx, yy) && !pared[yy * W + xx] && s < salto) { s++; xx += dx; yy += dy; }
      while (dentro(xx, yy) && pared[yy * W + xx] && n < 40) { n++; xx += dx; yy += dy; }
      if (n > 0 && n < 40) muestras.push(s + n / 2);
    }
    if (muestras.length > 4000) break;
  }
  if (!muestras.length) return 0;
  muestras.sort((a, b) => a - b);
  return muestras[muestras.length >> 1];
}

// Seguimiento de bordes entre píxeles («grietas»): cada lado de un píxel de la región que da a un píxel exterior es una
// arista dirigida con la región a la izquierda. Se enlazan en lazos cerrados; el área con signo distingue el contorno
// exterior de los huecos. Los vértices están en las esquinas de los píxeles.
function seguirBordes(m, W, H) {
  const dentro = (x, y) => x >= 0 && y >= 0 && x < W && y < H && m[y * W + x] === 1;
  const W1 = W + 1;
  const salida = new Map();               // vértice → aristas que salen de él [dir…]
  const agregar = (vx, vy, dir) => { const k = vy * W1 + vx; const l = salida.get(k); if (l) l.push(dir); else salida.set(k, [dir]); };
  // direcciones: 0 → derecha, 1 → abajo, 2 → izquierda, 3 → arriba (y hacia abajo)
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    if (!m[y * W + x]) continue;
    if (!dentro(x, y - 1)) agregar(x + 1, y, 2);       // lado superior, hacia la izquierda
    if (!dentro(x, y + 1)) agregar(x, y + 1, 0);       // lado inferior, hacia la derecha
    if (!dentro(x - 1, y)) agregar(x, y, 1);           // lado izquierdo, hacia abajo
    if (!dentro(x + 1, y)) agregar(x + 1, y + 1, 3);   // lado derecho, hacia arriba
  }
  const DX = [1, 0, -1, 0], DY = [0, 1, 0, -1];
  const lazos = [];
  for (const [k0] of salida) {
    let l = salida.get(k0);
    while (l && l.length) {
      let vx = k0 % W1, vy = (k0 / W1) | 0, dir = l.pop();
      const pts = [[vx, vy]];
      let pasos = 0;
      for (;;) {
        vx += DX[dir]; vy += DY[dir];
        const k = vy * W1 + vx;
        if (k === k0) break;                      // lazo cerrado (lo que quede en k0 es otro lazo)
        const ls = salida.get(k);
        if (!ls || !ls.length) break;
        // en un vértice con dos salidas (región que se toca en diagonal) se gira siempre hacia el mismo lado
        let elegido = 0;
        if (ls.length > 1) {
          const prefer = [(dir + 3) % 4, dir, (dir + 1) % 4];
          let mejor = -1; for (const p of prefer) { const i = ls.indexOf(p); if (i >= 0) { mejor = i; break; } }
          elegido = mejor >= 0 ? mejor : 0;
        }
        const nd = ls.splice(elegido, 1)[0];
        if (nd !== dir) pts.push([vx, vy]);
        dir = nd;
        if (++pasos > 4e6) break;
      }
      if (pts.length >= 4) {
        // quitar el último punto si coincide con el primero
        const a = pts[0], b = pts[pts.length - 1]; if (a[0] === b[0] && a[1] === b[1]) pts.pop();
        lazos.push({ puntos: pts, area: areaPoligono(pts) });
      }
      l = salida.get(k0);
    }
  }
  return lazos;
}
