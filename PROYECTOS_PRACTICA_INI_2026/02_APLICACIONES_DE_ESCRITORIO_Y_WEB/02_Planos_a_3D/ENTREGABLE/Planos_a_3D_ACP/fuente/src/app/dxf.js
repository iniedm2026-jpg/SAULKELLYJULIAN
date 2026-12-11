// Lector de planos DXF (ASCII): convierte las entidades a trazos y textos con el mismo formato que extraer_pdf.js, para
// que el análisis sea el mismo. El tipo de línea (contorno, oculta, eje, cota, rayado) se deduce de la entidad, su
// tipo de línea, su grosor y el nombre de su capa.

const RX_OCULTA = /HIDDEN|DASHED|OCULT|TRAZOS|DASH(?!DOT)|PHANTOM/i;
const RX_EJE = /CENTER|CENTRE|DASHDOT|EJE|AXIS|CHAIN|DIVIDE/i;
const RX_COTA = /DIM|COTA|ACOT|TEXT|TEXTO|NOTA|ANNO|HATCH|RAYAD|SOMBR|TITLE|ROTUL|MARCO|BORDER|FRAME/i;

function pares(texto) {
  const l = texto.split(/\r?\n/);
  const out = [];
  for (let i = 0; i + 1 < l.length; i += 2) out.push([parseInt(l[i].trim(), 10), l[i + 1].replace(/\s+$/, '')]);
  return out;
}

export function leerDxf(texto) {
  const P = pares(texto);
  // secciones
  const capas = new Map(), bloques = new Map();
  let insunits = 0;
  let i = 0;
  const entidadesSec = [];
  while (i < P.length) {
    if (P[i][0] === 0 && P[i][1] === 'SECTION') {
      const nombre = P[i + 1][1]; i += 2;
      const ini = i;
      while (i < P.length && !(P[i][0] === 0 && P[i][1] === 'ENDSEC')) i++;
      const sec = P.slice(ini, i);
      if (nombre === 'HEADER') {
        for (let k = 0; k < sec.length; k++) if (sec[k][0] === 9 && sec[k][1] === '$INSUNITS') insunits = parseInt(sec[k + 1][1], 10);
      } else if (nombre === 'TABLES') {
        for (const e of trocear(sec)) if (e.tipo === 'LAYER') capas.set(val(e, 2), { lt: val(e, 6) || '', lw: num(e, 370, -3), color: num(e, 62, 7) });
      } else if (nombre === 'BLOCKS') {
        let actual = null;
        for (const e of trocear(sec)) {
          if (e.tipo === 'BLOCK') { actual = { nombre: val(e, 2), bx: num(e, 10, 0), by: num(e, 20, 0), ents: [] }; bloques.set(actual.nombre, actual); }
          else if (e.tipo === 'ENDBLK') actual = null;
          else if (actual) actual.ents.push(e);
        }
      } else if (nombre === 'ENTITIES') entidadesSec.push(...trocear(sec));
    }
    i++;
  }
  const trazos = [], textos = [];
  const M0 = [1, 0, 0, 1, 0, 0];
  const emitir = (e, M, heredado) => convertir(e, M, heredado, capas, bloques, trazos, textos, 0);
  // agrupar POLYLINE + VERTEX
  for (const e of agruparPolilineas(entidadesSec)) emitir(e, M0, null);
  // normalización: y hacia abajo y tamaño de hoja comparable a un PDF
  let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
  for (const t of trazos) for (let k = 0; k < t.pts.length; k += 2) { x0 = Math.min(x0, t.pts[k]); x1 = Math.max(x1, t.pts[k]); y0 = Math.min(y0, t.pts[k + 1]); y1 = Math.max(y1, t.pts[k + 1]); }
  if (!isFinite(x0)) { x0 = y0 = 0; x1 = y1 = 1; }
  const ext = Math.max(x1 - x0, y1 - y0) || 1;
  const k = 1100 / ext, m = 30;
  const tx = x => (x - x0) * k + m, ty = y => (y1 - y) * k + m;
  for (const t of trazos) {
    const q = new Float64Array(t.pts.length);
    for (let j = 0; j < t.pts.length; j += 2) { q[j] = tx(t.pts[j]); q[j + 1] = ty(t.pts[j + 1]); }
    t.pts = q;
    if (t.guion) t.guion = t.guion.map(g => g);
  }
  for (const t of textos) { t.x = tx(t.x); t.y = ty(t.y); t.h *= k; t.w *= k; t.ang = -t.ang; }
  const unidades = insunits === 1 ? 'in' : insunits === 4 ? 'mm' : insunits === 5 ? 'cm' : null;
  if (unidades === 'in') textos.push({ s: 'INCHES', x: -1000, y: -1000, h: 1, w: 1, ang: 0 });
  return { ancho: (x1 - x0) * k + 2 * m, alto: (y1 - y0) * k + 2 * m, trazos, textos, paginaPorUnidad: k, unidades };
}

function trocear(sec) {
  const out = []; let e = null;
  for (const [c, v] of sec) {
    if (c === 0) { e = { tipo: v, c: [] }; out.push(e); }
    else if (e) e.c.push([c, v]);
  }
  return out;
}
const val = (e, c) => { const p = e.c.find(x => x[0] === c); return p ? p[1] : null; };
const num = (e, c, d = 0) => { const p = e.c.find(x => x[0] === c); return p ? parseFloat(p[1]) : d; };
const todos = (e, c) => e.c.filter(x => x[0] === c).map(x => parseFloat(x[1]));

function agruparPolilineas(ents) {
  const out = [];
  for (let i = 0; i < ents.length; i++) {
    const e = ents[i];
    if (e.tipo === 'POLYLINE') {
      const v = [];
      i++;
      while (i < ents.length && ents[i].tipo === 'VERTEX') { v.push(ents[i]); i++; }
      e.vertices = v; out.push(e);
      if (i < ents.length && ents[i].tipo !== 'SEQEND') i--;
    } else out.push(e);
  }
  return out;
}

const apl = (M, x, y) => [M[0] * x + M[2] * y + M[4], M[1] * x + M[3] * y + M[5]];
const mul = (a, b) => [a[0] * b[0] + a[2] * b[1], a[1] * b[0] + a[3] * b[1], a[0] * b[2] + a[2] * b[3], a[1] * b[2] + a[3] * b[3], a[0] * b[4] + a[2] * b[5] + a[4], a[1] * b[4] + a[3] * b[5] + a[5]];

function estilo(e, capas, heredado) {
  let capa = val(e, 8) || '0';
  if (capa === '0' && heredado) capa = heredado.capa;
  const C = capas.get(capa) || {};
  let lt = val(e, 6) || 'BYLAYER';
  if (/BYLAYER/i.test(lt)) lt = C.lt || '';
  if (/BYBLOCK/i.test(lt)) lt = heredado ? heredado.lt : '';
  let lw = num(e, 370, -1);
  if (lw === -1) lw = C.lw ?? -3; if (lw === -2) lw = heredado ? heredado.lw : -3;
  return { capa, lt, lw, cota: heredado && heredado.cota };
}
function trazo(pts, cerrado, est, trazos, extra = {}) {
  if (pts.length < 4) return;
  let ancho, guion = null;
  const nombre = est.capa + ' ' + est.lt;
  if (est.cota || extra.cota) ancho = 0.25;
  else if (extra.rayado) ancho = 0.18;
  else if (RX_EJE.test(est.lt) || /EJE|CENTER|AXIS/i.test(est.capa)) { ancho = 0.35; guion = [12, 3, 3, 3]; }
  else if (RX_OCULTA.test(est.lt) || /HIDDEN|OCULT/i.test(est.capa)) { ancho = 0.35; guion = [5, 3]; }
  else if (RX_COTA.test(est.capa)) ancho = 0.25;
  else if (est.lw > 0) ancho = Math.max(0.2, est.lw / 100 * 2.835 * 0.6);
  else ancho = 0.7;
  void nombre;
  trazos.push({ pts, cerrado, curva: !!extra.curva, trazo: true, relleno: false, ancho, guion, color: '#000000' });
}

function arcoPts(cx, cy, r, a0, a1, M) {
  let da = a1 - a0; while (da <= 0) da += 2 * Math.PI;
  const n = Math.max(8, Math.min(180, Math.ceil(da / (2 * Math.PI) * 96)));
  const out = [];
  for (let k = 0; k <= n; k++) { const a = a0 + da * k / n; out.push(...apl(M, cx + r * Math.cos(a), cy + r * Math.sin(a))); }
  return out;
}

function convertir(e, M, her, capas, bloques, trazos, textos, prof) {
  if (prof > 12) return;
  const est = estilo(e, capas, her);
  const deg = Math.PI / 180;
  switch (e.tipo) {
    case 'LINE': trazo([...apl(M, num(e, 10), num(e, 20)), ...apl(M, num(e, 11), num(e, 21))], false, est, trazos); break;
    case 'CIRCLE': { const p = arcoPts(num(e, 10), num(e, 20), num(e, 40), 0, 2 * Math.PI, M); p.length -= 2; trazo(p, true, est, trazos, { curva: true }); break; }
    case 'ARC': trazo(arcoPts(num(e, 10), num(e, 20), num(e, 40), num(e, 50) * deg, num(e, 51) * deg, M), false, est, trazos, { curva: true }); break;
    case 'ELLIPSE': {
      const cx = num(e, 10), cy = num(e, 20), mx = num(e, 11), my = num(e, 21), ra = num(e, 40, 1);
      const t0 = num(e, 41, 0), t1 = num(e, 42, 2 * Math.PI);
      const L = Math.hypot(mx, my), ux = mx / L, uy = my / L, b = L * ra;
      let dt = t1 - t0; while (dt <= 0) dt += 2 * Math.PI;
      const n = 96, p = [];
      for (let k = 0; k <= n; k++) { const t = t0 + dt * k / n; const x = cx + L * Math.cos(t) * ux - b * Math.sin(t) * uy, y = cy + L * Math.cos(t) * uy + b * Math.sin(t) * ux; p.push(...apl(M, x, y)); }
      trazo(p, dt > 6.28, est, trazos, { curva: true }); break;
    }
    case 'LWPOLYLINE': {
      const xs = todos(e, 10), ys = todos(e, 20);
      const bul = []; let vi = -1;
      for (const [c, v] of e.c) { if (c === 10) { vi++; bul[vi] = 0; } else if (c === 42 && vi >= 0) bul[vi] = parseFloat(v); }
      const cerr = (num(e, 70, 0) & 1) === 1;
      trazo(polilineaConBulge(xs, ys, bul, cerr, M), cerr, est, trazos); break;
    }
    case 'POLYLINE': {
      const vs = e.vertices || [];
      const xs = vs.map(v => num(v, 10)), ys = vs.map(v => num(v, 20)), bul = vs.map(v => num(v, 42, 0));
      const cerr = (num(e, 70, 0) & 1) === 1;
      trazo(polilineaConBulge(xs, ys, bul, cerr, M), cerr, est, trazos); break;
    }
    case 'SPLINE': {
      const fx = todos(e, 11), fy = todos(e, 21);
      const xs = fx.length >= 2 ? fx : todos(e, 10), ys = fx.length >= 2 ? fy : todos(e, 20);
      const p = []; for (let k = 0; k < xs.length; k++) p.push(...apl(M, xs[k], ys[k]));
      trazo(p, (num(e, 70, 0) & 1) === 1, est, trazos, { curva: true }); break;
    }
    case 'TEXT': case 'MTEXT': case 'ATTRIB': {
      let s = e.c.filter(x => x[0] === 3).map(x => x[1]).join('') + (val(e, 1) || '');
      s = s.replace(/\\[A-Za-z][^;]*;/g, '').replace(/\\P/g, ' ').replace(/[{}]/g, '').replace(/%%[cC]/g, 'Ø').replace(/%%[dD]/g, '°').replace(/%%[pP]/g, '±');
      const [x, y] = apl(M, num(e, 10), num(e, 20));
      const h = num(e, 40, 2.5) * Math.hypot(M[0], M[1]);
      const ang = (e.tipo === 'MTEXT' ? Math.atan2(num(e, 21, 0), num(e, 11, 1)) : num(e, 50, 0) * deg) + Math.atan2(M[1], M[0]);
      if (s.trim()) textos.push({ s: s.trim(), x, y, h, w: h * 0.6 * s.length, ang });
      break;
    }
    case 'INSERT': case 'DIMENSION': {
      const b = bloques.get(val(e, 2)); if (!b) break;
      const esDim = e.tipo === 'DIMENSION';
      const sx = esDim ? 1 : num(e, 41, 1), sy = esDim ? 1 : num(e, 42, 1), rot = esDim ? 0 : num(e, 50, 0) * deg;
      const px = esDim ? 0 : num(e, 10), py = esDim ? 0 : num(e, 20);
      const c = Math.cos(rot), s = Math.sin(rot);
      const L = [sx * c, sx * s, -sy * s, sy * c, px, py];
      const T = [1, 0, 0, 1, -b.bx, -b.by];
      const Mb = mul(M, mul(L, T));
      const h2 = { capa: est.capa, lt: est.lt, lw: est.lw, cota: esDim || est.cota };
      for (const x of agruparPolilineas(b.ents)) convertir(x, Mb, h2, capas, bloques, trazos, textos, prof + 1);
      break;
    }
    case 'HATCH': {
      // contorno de la zona rayada → líneas a 45° dentro (como hace el CAD al imprimir)
      const bxs = todos(e, 10), bys = todos(e, 20);
      if (bxs.length < 4) break;
      const poly = []; for (let k = 1; k < bxs.length; k++) poly.push(...apl(M, bxs[k], bys[k]));
      if (val(e, 2) && /SOLID/i.test(val(e, 2))) break;
      rayar(poly, est, trazos);
      break;
    }
    case 'SOLID': case '3DFACE': break;
    default: break;
  }
}

function polilineaConBulge(xs, ys, bul, cerr, M) {
  const p = []; const n = xs.length;
  for (let k = 0; k < n; k++) {
    const j = (k + 1) % n;
    if (k === n - 1 && !cerr) { p.push(...apl(M, xs[k], ys[k])); break; }
    const b = bul[k] || 0;
    p.push(...apl(M, xs[k], ys[k]));
    if (Math.abs(b) > 1e-9) {
      const x0 = xs[k], y0 = ys[k], x1 = xs[j], y1 = ys[j];
      const th = 4 * Math.atan(b), d = Math.hypot(x1 - x0, y1 - y0), r = d / (2 * Math.sin(th / 2));
      const mx = (x0 + x1) / 2, my = (y0 + y1) / 2, h = Math.sqrt(Math.max(0, r * r - d * d / 4)) * Math.sign(b) * (Math.abs(th) > Math.PI ? -1 : 1);
      const cx = mx - h * (y1 - y0) / d, cy = my + h * (x1 - x0) / d;
      const a0 = Math.atan2(y0 - cy, x0 - cx);
      const nn = Math.max(4, Math.ceil(Math.abs(th) / (2 * Math.PI) * 96));
      for (let s = 1; s < nn; s++) { const a = a0 + th * s / nn; p.push(...apl(M, cx + Math.abs(r) * Math.cos(a), cy + Math.abs(r) * Math.sin(a))); }
    }
  }
  if (cerr && p.length >= 4) { /* se cierra con cerrado=true */ }
  return p;
}

function rayar(poly, est, trazos) {
  let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
  for (let k = 0; k < poly.length; k += 2) { x0 = Math.min(x0, poly[k]); x1 = Math.max(x1, poly[k]); y0 = Math.min(y0, poly[k + 1]); y1 = Math.max(y1, poly[k + 1]); }
  const paso = Math.max(x1 - x0, y1 - y0) / 18;
  const n = poly.length / 2;
  // líneas x - y = c
  for (let c = (x0 - y1) + paso / 2; c < x1 - y0; c += paso) {
    const cortes = [];
    for (let k = 0; k < n; k++) {
      const j = (k + 1) % n;
      const ax = poly[2 * k], ay = poly[2 * k + 1], bx = poly[2 * j], by = poly[2 * j + 1];
      const fa = ax - ay - c, fb = bx - by - c;
      if ((fa > 0) !== (fb > 0)) { const t = fa / (fa - fb); cortes.push(ax + (bx - ax) * t); }
    }
    cortes.sort((a, b) => a - b);
    for (let k = 0; k + 1 < cortes.length; k += 2) trazo([cortes[k], cortes[k] - c, cortes[k + 1], cortes[k + 1] - c], false, est, trazos, { rayado: true });
  }
}
