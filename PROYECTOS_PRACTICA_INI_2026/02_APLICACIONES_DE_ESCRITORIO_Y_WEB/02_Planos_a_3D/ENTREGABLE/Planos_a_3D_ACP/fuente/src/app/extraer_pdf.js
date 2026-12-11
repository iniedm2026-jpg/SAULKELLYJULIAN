// Extrae de una hoja PDF los trazos vectoriales (con su grosor, guiones y color) y los textos, en coordenadas de la
// hoja (unidades PDF, origen arriba a la izquierda, y hacia abajo), que son las mismas del dibujo de pdf.js a escala 1.
// No usa el DOM: funciona igual en el navegador y en Node (pruebas).

const M_ID = [1, 0, 0, 1, 0, 0];
const mul = (m, n) => [ // m · n (aplica primero m y luego n, convención de pdf.js Util.transform(n, m))
  m[0] * n[0] + m[1] * n[2], m[0] * n[1] + m[1] * n[3],
  m[2] * n[0] + m[3] * n[2], m[2] * n[1] + m[3] * n[3],
  m[4] * n[0] + m[5] * n[2] + n[4], m[4] * n[1] + m[5] * n[3] + n[5],
];
const apl = (m, x, y) => [m[0] * x + m[2] * y + m[4], m[1] * x + m[3] * y + m[5]];

function colorHex(args) {
  if (!args) return '#000000';
  if (typeof args[0] === 'string') return args[0];
  if (args.length === 1) { const g = Math.round(args[0] * 255); return '#' + [g, g, g].map(v => v.toString(16).padStart(2, '0')).join(''); }
  if (args.length === 3) return '#' + args.map(v => Math.round((v > 1 ? v / 255 : v) * 255).toString(16).padStart(2, '0')).join('');
  if (args.length === 4) { const [c, m, y, k] = args; return '#' + [c, m, y].map(v => Math.round(255 * (1 - v) * (1 - k)).toString(16).padStart(2, '0')).join(''); }
  return '#000000';
}

// Aplana una curva de Bézier cúbica en n tramos.
function bezier(out, x0, y0, x1, y1, x2, y2, x3, y3) {
  const L = Math.hypot(x1 - x0, y1 - y0) + Math.hypot(x2 - x1, y2 - y1) + Math.hypot(x3 - x2, y3 - y2);
  const n = Math.max(4, Math.min(48, Math.ceil(L / 1.5)));
  for (let i = 1; i <= n; i++) {
    const t = i / n, u = 1 - t;
    out.push(u * u * u * x0 + 3 * u * u * t * x1 + 3 * u * t * t * x2 + t * t * t * x3,
      u * u * u * y0 + 3 * u * u * t * y1 + 3 * u * t * t * y2 + t * t * t * y3);
  }
}

/**
 * @param pdfjs módulo pdf.js (para OPS)
 * @param page  PDFPageProxy
 * @returns {{ancho, alto, trazos, textos}}
 */
export async function extraerHoja(pdfjs, page) {
  const vp = page.getViewport({ scale: 1 });
  const VPT = vp.transform; // espacio de usuario PDF → hoja (y hacia abajo)
  const OPS = pdfjs.OPS;
  const nombre = {}; for (const k in OPS) nombre[OPS[k]] = k;
  const ol = await page.getOperatorList();
  const trazos = [];
  let st = { ctm: M_ID.slice(), lw: 1, dash: null, color: '#000000', fill: '#000000' };
  const pila = [];
  const formas = [];
  for (let i = 0; i < ol.fnArray.length; i++) {
    const fn = nombre[ol.fnArray[i]], a = ol.argsArray[i];
    switch (fn) {
      case 'save': pila.push({ ...st, ctm: st.ctm.slice() }); break;
      case 'restore': if (pila.length) st = pila.pop(); break;
      case 'transform': st.ctm = mul(a, st.ctm); break;
      case 'paintFormXObjectBegin': {
        pila.push({ ...st, ctm: st.ctm.slice() }); formas.push(pila.length);
        if (a && Array.isArray(a[0]) && a[0].length === 6) st.ctm = mul(a[0], st.ctm);
        break;
      }
      case 'paintFormXObjectEnd': if (formas.length) { formas.pop(); if (pila.length) st = pila.pop(); } break;
      case 'setLineWidth': st.lw = a[0]; break;
      case 'setDash': st.dash = a && a[0] && a[0].length ? Array.from(a[0]) : null; break;
      case 'setGState': for (const [k, v] of (a && a[0]) || []) { if (k === 'LW') st.lw = v; else if (k === 'D') st.dash = v && v[0] && v[0].length ? Array.from(v[0]) : null; } break;
      case 'setStrokeRGBColor': case 'setStrokeGray': case 'setStrokeColor': case 'setStrokeCMYKColor': st.color = colorHex(a); break;
      case 'setFillRGBColor': case 'setFillGray': case 'setFillColor': case 'setFillCMYKColor': st.fill = colorHex(a); break;
      case 'constructPath': {
        const op = nombre[a[0]];
        const datos = a[1] && a[1][0];
        if (!datos || op === 'endPath') break;
        const traza = /[Ss]troke/.test(op), relleno = /[Ff]ill/.test(op);
        if (!traza && !relleno) break;
        const m = mul(st.ctm, VPT);
        const esc = Math.sqrt(Math.abs(m[0] * m[3] - m[1] * m[2])) || 1;
        const subs = []; let cur = null, curva = false, x = 0, y = 0, sx = 0, sy = 0;
        const fin = cerrado => { if (cur && cur.length >= 4) subs.push({ pts: cur, cerrado, curva }); cur = null; curva = false; };
        for (let j = 0; j < datos.length;) {
          const c = datos[j++];
          if (c === 0) { fin(false); x = sx = datos[j++]; y = sy = datos[j++]; cur = [x, y]; }
          else if (c === 1) { x = datos[j++]; y = datos[j++]; if (!cur) cur = [sx, sy]; cur.push(x, y); }
          else if (c === 2) {
            if (!cur) cur = [x, y];
            const x1 = datos[j++], y1 = datos[j++], x2 = datos[j++], y2 = datos[j++], x3 = datos[j++], y3 = datos[j++];
            bezier(cur, x, y, x1, y1, x2, y2, x3, y3); x = x3; y = y3; curva = true;
          } else if (c === 3) {
            if (!cur) cur = [x, y];
            const x1 = datos[j++], y1 = datos[j++], x2 = datos[j++], y2 = datos[j++];
            bezier(cur, x, y, x + 2 / 3 * (x1 - x), y + 2 / 3 * (y1 - y), x2 + 2 / 3 * (x1 - x2), y2 + 2 / 3 * (y1 - y2), x2, y2); x = x2; y = y2; curva = true;
          } else if (c === 4) { if (cur) { if (cur[0] !== x || cur[1] !== y) cur.push(cur[0], cur[1]); fin(true); } x = sx; y = sy; }
          else break; // código desconocido
        }
        fin(/^close/.test(op));
        for (const s of subs) {
          const p = s.pts, q = new Float64Array(p.length);
          for (let k = 0; k < p.length; k += 2) { const r = apl(m, p[k], p[k + 1]); q[k] = r[0]; q[k + 1] = r[1]; }
          trazos.push({
            pts: q, cerrado: s.cerrado, curva: s.curva, trazo: traza, relleno: relleno,
            ancho: traza ? Math.max(st.lw * esc, 0) : 0, guion: traza && st.dash ? st.dash.map(d => d * esc) : null,
            color: traza ? st.color : st.fill,
          });
        }
        break;
      }
    }
  }
  // textos
  const textos = [];
  const tc = await page.getTextContent();
  for (const it of tc.items) {
    const s = (it.str || '').trim();
    if (!s) continue;
    const t = mul(it.transform, VPT);
    const ang = Math.atan2(t[1], t[0]);
    const h = Math.hypot(t[2], t[3]) || it.height || 1;
    const sx = Math.hypot(t[0], t[1]) / (Math.hypot(it.transform[0], it.transform[1]) || 1);
    textos.push({ s, x: t[4], y: t[5], h, ang, w: (it.width || 0) * sx });
  }
  return { ancho: vp.width, alto: vp.height, trazos, textos };
}
