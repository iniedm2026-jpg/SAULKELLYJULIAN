// Visor del plano (panel derecho): dibuja la hoja (pdf.js o trazos vectoriales de DXF), desplaza y amplía, y pinta
// encima las vistas detectadas, los tipos de línea, lo seleccionado y lo que está bajo el puntero.
import { Rejilla, cajaVacia, unirCaja, ampliarCaja, distPuntoPolilinea, puntoEnCara } from './geometria.js';

const COLOR_CLASE = { visible: '#111111', oculta: '#e07a00', eje: '#c2189b', cota: '#2f7de1', rayado: '#2e9e55', fina: '#7a8a93' };
const NOMBRE_CLASE = { visible: 'Contorno visible', oculta: 'Línea oculta', eje: 'Eje / simetría', cota: 'Cota o referencia', rayado: 'Rayado de corte' };
const PRIORIDAD = { visible: 0, oculta: 1, eje: 2, rayado: 4, cota: 3, fina: 5 };

export class VisorPlano {
  constructor(canvas, { alElegir, alPasar } = {}) {
    this.cv = canvas; this.ctx = canvas.getContext('2d');
    this.alElegir = alElegir || (() => { }); this.alPasar = alPasar || (() => { });
    this.esc = 1; this.tx = 0; this.ty = 0;
    this.W = 0; this.H = 0;
    this.base = null; this.sBase = 1;
    this.detalle = null;
    this.mostrarVistas = true; this.mostrarClases = false;
    this.seleccion = null; // {ents:[{pts, cerrado, color, ancho}], rellenos:[{pts,color}], marcas:[{x,y}]}
    this.sobre = null;
    this.etiquetasVista = [];
    this._eventos();
    new ResizeObserver(() => this._tam()).observe(canvas);
    this._tam();
  }

  // ---------------------------------------------------------------- hoja
  async ponerHoja({ pagina, trazos, W, H }) {
    this._cancelar();
    this.pagina = pagina || null; this.trazos = trazos || null;
    this.W = W; this.H = H;
    this.base = null; this.detalle = null; this.seleccion = null; this.sobre = null;
    this.an = null; this.indice = null;
    this.ajustar(false);
    await this._renderBase();
    this.dibujar();
  }
  ponerAnalisis(an, etiquetasVista = []) {
    this.an = an; this.etiquetasVista = etiquetasVista;
    // índice espacial de entidades elegibles
    const ents = an ? an.ents.filter(e => e.clase !== 'marco' && e.clase !== 'tabla' && e.tipo !== 'relleno' && e.vista != null) : [];
    let caja = cajaVacia(); for (const e of ents) caja = unirCaja(caja, e.caja);
    this.elegibles = ents;
    if (ents.length) {
      this.indice = new Rejilla(ampliarCaja(caja, 10), Math.max(4, Math.hypot(this.W, this.H) / 150));
      ents.forEach((e, k) => this.indice.meter(ampliarCaja(e.caja, 1), k));
    } else this.indice = null;
    this.dibujar();
  }
  vaciar() { this._cancelar(); this.pagina = null; this.trazos = null; this.base = null; this.detalle = null; this.an = null; this.W = 0; this.dibujar(); }

  async _renderBase() {
    if (!this.W) return;
    const maxPx = 14e6, maxLado = 5200;
    const s = Math.min(maxLado / Math.max(this.W, this.H), Math.sqrt(maxPx / (this.W * this.H)), 6);
    const c = document.createElement('canvas'); c.width = Math.ceil(this.W * s); c.height = Math.ceil(this.H * s);
    const g = c.getContext('2d'); g.fillStyle = '#fff'; g.fillRect(0, 0, c.width, c.height);
    const token = this._token = {};
    if (this.pagina) {
      const vp = this.pagina.getViewport({ scale: s });
      this._tarea = this.pagina.render({ canvasContext: g, viewport: vp, background: '#ffffff' });
      try { await this._tarea.promise; } catch (e) { if (e && e.name === 'RenderingCancelledException') return; throw e; }
    } else if (this.trazos) dibujarTrazos(g, this.trazos, s, 0, 0);
    if (token !== this._token) return;
    this.base = c; this.sBase = s;
  }
  _cancelar() { if (this._tarea) { try { this._tarea.cancel(); } catch { } this._tarea = null; } if (this._tareaDet) { try { this._tareaDet.cancel(); } catch { } this._tareaDet = null; } this._token = {}; }

  _programarDetalle() {
    clearTimeout(this._tDet);
    this._tDet = setTimeout(() => this._renderDetalle(), 140);
  }
  async _renderDetalle() {
    const dpr = this.dpr;
    if (!this.W || this.esc * dpr <= this.sBase * 1.05) { this.detalle = null; this.dibujar(); return; }
    const w = this.cv.width, h = this.cv.height;
    const s = this.esc * dpr, ox = this.tx * dpr, oy = this.ty * dpr;
    const c = document.createElement('canvas'); c.width = w; c.height = h;
    const g = c.getContext('2d'); g.fillStyle = '#fff'; g.fillRect(0, 0, w, h);
    if (this._tareaDet) { try { this._tareaDet.cancel(); } catch { } }
    const clave = { s, ox, oy };
    if (this.pagina) {
      const vp = this.pagina.getViewport({ scale: s, offsetX: ox, offsetY: oy });
      this._tareaDet = this.pagina.render({ canvasContext: g, viewport: vp, background: '#ffffff' });
      try { await this._tareaDet.promise; } catch (e) { return; }
    } else if (this.trazos) dibujarTrazos(g, this.trazos, s, ox, oy);
    this.detalle = { c, ...clave };
    this.dibujar();
  }

  // ---------------------------------------------------------------- transformación
  _tam() {
    const r = this.cv.getBoundingClientRect();
    this.dpr = Math.min(window.devicePixelRatio || 1, 2);
    this.cw = Math.max(1, r.width); this.ch = Math.max(1, r.height);
    this.cv.width = Math.round(this.cw * this.dpr); this.cv.height = Math.round(this.ch * this.dpr);
    if (!this._yaAjustado && this.W) { this.ajustar(false); }
    this.dibujar(); this._programarDetalle();
  }
  aPantalla(x, y) { return [x * this.esc + this.tx, y * this.esc + this.ty]; }
  aHoja(sx, sy) { return [(sx - this.tx) / this.esc, (sy - this.ty) / this.esc]; }
  ajustar(animar = true) {
    if (!this.W) return;
    const m = 16;
    const esc = Math.min((this.cw - 2 * m) / this.W, (this.ch - 2 * m) / this.H);
    this._irTransform(esc, (this.cw - this.W * esc) / 2, (this.ch - this.H * esc) / 2, animar);
    this._yaAjustado = true;
  }
  // Encuadra una caja de la hoja (como «Ver en plano»): centrada y ampliada con margen.
  irA(caja, { margen = 0.6, maxEsc = null, animar = true } = {}) {
    if (!this.W || !caja) return;
    const w = Math.max(caja.x1 - caja.x0, 4), h = Math.max(caja.y1 - caja.y0, 4);
    let esc = Math.min(this.cw / (w * (1 + 2 * margen)), this.ch / (h * (1 + 2 * margen)));
    const minEsc = Math.min(this.cw / this.W, this.ch / this.H);
    esc = Math.max(minEsc, Math.min(esc, maxEsc || minEsc * 14));
    const cx = (caja.x0 + caja.x1) / 2, cy = (caja.y0 + caja.y1) / 2;
    this._irTransform(esc, this.cw / 2 - cx * esc, this.ch / 2 - cy * esc, animar);
  }
  _irTransform(esc, tx, ty, animar) {
    cancelAnimationFrame(this._anim);
    if (!animar) { this.esc = esc; this.tx = tx; this.ty = ty; this.dibujar(); this._programarDetalle(); return; }
    const e0 = this.esc, x0 = this.tx, y0 = this.ty, t0 = performance.now(), dur = 380;
    // interpolación en el espacio de la hoja (centro de pantalla) para que el movimiento sea natural
    const c0 = this.aHoja(this.cw / 2, this.ch / 2), c1 = [(this.cw / 2 - tx) / esc, (this.ch / 2 - ty) / esc];
    const paso = t => {
      const k = Math.min(1, (t - t0) / dur), s = k < .5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2;
      const e = Math.exp(Math.log(e0) + (Math.log(esc) - Math.log(e0)) * s);
      const cx = c0[0] + (c1[0] - c0[0]) * s, cy = c0[1] + (c1[1] - c0[1]) * s;
      this.esc = e; this.tx = this.cw / 2 - cx * e; this.ty = this.ch / 2 - cy * e;
      this.dibujar();
      if (k < 1) this._anim = requestAnimationFrame(paso); else { this.esc = esc; this.tx = tx; this.ty = ty; this.dibujar(); this._programarDetalle(); }
    };
    void x0; void y0;
    this._anim = requestAnimationFrame(paso);
  }

  // ---------------------------------------------------------------- eventos
  _eventos() {
    const cv = this.cv;
    let arrastre = null;
    cv.addEventListener('pointerdown', e => {
      cv.setPointerCapture(e.pointerId);
      arrastre = { x: e.clientX, y: e.clientY, tx: this.tx, ty: this.ty, movido: false, boton: e.button };
    });
    cv.addEventListener('pointermove', e => {
      const r = cv.getBoundingClientRect();
      if (arrastre) {
        const dx = e.clientX - arrastre.x, dy = e.clientY - arrastre.y;
        if (!arrastre.movido && Math.hypot(dx, dy) > 4) { arrastre.movido = true; cv.classList.add('mano'); }
        if (arrastre.movido) { this.tx = arrastre.tx + dx; this.ty = arrastre.ty + dy; this.dibujar(); this._programarDetalle(); }
        return;
      }
      const [x, y] = this.aHoja(e.clientX - r.left, e.clientY - r.top);
      const ent = this.entidadEn(x, y);
      if (ent !== this.sobre) { this.sobre = ent; cv.classList.toggle('sobre', !!ent); this.dibujar(); this.alPasar(ent, x, y); }
    });
    const soltar = e => {
      if (!arrastre) return;
      const a = arrastre; arrastre = null; cv.classList.remove('mano');
      if (!a.movido && a.boton === 0) {
        const r = cv.getBoundingClientRect();
        const [x, y] = this.aHoja(e.clientX - r.left, e.clientY - r.top);
        this.alElegir(this.entidadEn(x, y), x, y);
      }
    };
    cv.addEventListener('pointerup', soltar);
    cv.addEventListener('pointercancel', () => { arrastre = null; cv.classList.remove('mano'); });
    cv.addEventListener('pointerleave', () => { if (this.sobre) { this.sobre = null; this.dibujar(); this.alPasar(null); } });
    cv.addEventListener('contextmenu', e => e.preventDefault());
    cv.addEventListener('wheel', e => {
      e.preventDefault();
      if (!this.W) return;
      const r = cv.getBoundingClientRect(), sx = e.clientX - r.left, sy = e.clientY - r.top;
      const f = Math.exp(-e.deltaY * (e.deltaMode === 1 ? 0.05 : 0.0016));
      const minEsc = Math.min(this.cw / this.W, this.ch / this.H) * 0.5;
      const esc = Math.max(minEsc, Math.min(this.esc * f, minEsc * 120));
      const [hx, hy] = this.aHoja(sx, sy);
      cancelAnimationFrame(this._anim);
      this.esc = esc; this.tx = sx - hx * esc; this.ty = sy - hy * esc;
      this.dibujar(); this._programarDetalle();
    }, { passive: false });
    cv.addEventListener('dblclick', e => {
      const r = cv.getBoundingClientRect(), sx = e.clientX - r.left, sy = e.clientY - r.top;
      const [hx, hy] = this.aHoja(sx, sy);
      const esc = this.esc * 2.2;
      this._irTransform(esc, this.cw / 2 - hx * esc, this.ch / 2 - hy * esc, true);
    });
  }

  // Entidad del plano más cercana al punto (dentro de unos píxeles), con prioridad al contorno visible.
  entidadEn(x, y) {
    if (!this.indice) return null;
    const tol = 7 / this.esc;
    let mejor = null, md = Infinity;
    const lista = this.elegibles;
    this.indice.paraCada({ x0: x - tol, y0: y - tol, x1: x + tol, y1: y + tol }, lista.length, k => {
      const e = lista[k];
      const d = distPuntoPolilinea(x, y, e.pts, e.tipo === 'circulo');
      if (d > tol) return;
      const pen = d + (PRIORIDAD[e.clase] ?? 5) * tol * 0.35;
      if (pen < md) { md = pen; mejor = e; }
    });
    return mejor;
  }
  // Vista (del análisis) que contiene el punto
  vistaEn(x, y) {
    if (!this.an) return null;
    for (const v of this.an.vistas) { const c = v.caja; if (x >= c.x0 - 3 && x <= c.x1 + 3 && y >= c.y0 - 3 && y <= c.y1 + 3) return v; }
    return null;
  }
  caraEn(v, x, y) {
    if (!v || !v.caras) return null;
    for (const f of v.caras) if (puntoEnCara(x, y, f)) return f; // las caras van de menor a mayor área
    return null;
  }

  // ---------------------------------------------------------------- dibujo
  dibujar() {
    if (this._pend) return;
    this._pend = requestAnimationFrame(() => { this._pend = 0; this._dibujar(); });
  }
  _dibujar() {
    const g = this.ctx, dpr = this.dpr, cv = this.cv;
    g.setTransform(1, 0, 0, 1, 0, 0);
    g.fillStyle = '#c9d3d9'; g.fillRect(0, 0, cv.width, cv.height);
    if (!this.W) return;
    // papel
    g.setTransform(dpr, 0, 0, dpr, 0, 0);
    g.fillStyle = 'rgba(0,0,0,.18)'; g.fillRect(this.tx + 3, this.ty + 3, this.W * this.esc, this.H * this.esc);
    g.fillStyle = '#fff'; g.fillRect(this.tx, this.ty, this.W * this.esc, this.H * this.esc);
    if (this.base) {
      g.imageSmoothingEnabled = true; g.imageSmoothingQuality = 'high';
      g.drawImage(this.base, this.tx, this.ty, this.W * this.esc, this.H * this.esc);
    }
    if (this.detalle) {
      const d = this.detalle;
      // el detalle cubre la hoja en [(-ox)/s ... ] con escala s (px de lienzo por unidad)
      const k = this.esc * dpr / d.s;
      g.setTransform(1, 0, 0, 1, 0, 0);
      g.drawImage(d.c, this.tx * dpr - d.ox * k, this.ty * dpr - d.oy * k, d.c.width * k, d.c.height * k);
    }
    // capa en coordenadas de hoja
    g.setTransform(dpr * this.esc, 0, 0, dpr * this.esc, dpr * this.tx, dpr * this.ty);
    const px = 1 / this.esc; // un píxel de pantalla en unidades de hoja
    const an = this.an;
    if (an && this.mostrarClases) {
      g.globalAlpha = 0.9;
      for (const e of an.ents) {
        if (e.tipo === 'relleno' || e.vista == null) continue;
        const col = COLOR_CLASE[e.clase]; if (!col) continue;
        trazar(g, e.pts, e.tipo === 'circulo'); g.strokeStyle = col; g.lineWidth = (e.clase === 'visible' ? 2.2 : 1.6) * px; g.stroke();
      }
      g.globalAlpha = 1;
    }
    if (an && this.mostrarVistas) {
      g.font = `${12 * px}px Segoe UI, sans-serif`;
      for (const v of an.vistas) {
        const et = this.etiquetasVista.find(x => x.id === v.id);
        const usada = et && et.usada;
        const c = ampliarCaja(v.caja, 6 * px);
        g.setLineDash([6 * px, 4 * px]); g.lineWidth = 1.2 * px;
        g.strokeStyle = usada ? 'rgba(28,134,196,.85)' : 'rgba(120,130,140,.55)';
        g.strokeRect(c.x0, c.y0, c.x1 - c.x0, c.y1 - c.y0);
        g.setLineDash([]);
        const txt = et ? et.texto : `Vista ${v.id + 1}`;
        const w = g.measureText(txt).width + 8 * px;
        g.fillStyle = usada ? 'rgba(28,134,196,.92)' : 'rgba(110,120,130,.8)';
        g.fillRect(c.x0, c.y0 - 16 * px, w, 15 * px);
        g.fillStyle = '#fff'; g.fillText(txt, c.x0 + 4 * px, c.y0 - 4.5 * px);
      }
    }
    // selección
    const s = this.seleccion;
    if (s) {
      for (const r of s.rellenos || []) {
        g.beginPath();
        // todos los triángulos en el mismo sentido: si no, las caras delantera y trasera proyectadas se anulan
        for (const t of r.tris) {
          const cr = (t[2] - t[0]) * (t[5] - t[1]) - (t[3] - t[1]) * (t[4] - t[0]);
          if (Math.abs(cr) < 1e-9) continue;
          g.moveTo(t[0], t[1]);
          if (cr > 0) { g.lineTo(t[2], t[3]); g.lineTo(t[4], t[5]); } else { g.lineTo(t[4], t[5]); g.lineTo(t[2], t[3]); }
          g.closePath();
        }
        g.fillStyle = r.color || 'rgba(255,106,26,.22)'; g.fill();
      }
      for (const e of s.ents || []) {
        trazar(g, e.pts, e.cerrado);
        g.strokeStyle = 'rgba(255,255,255,.95)'; g.lineWidth = (e.ancho || 4) * px + 3 * px; g.lineCap = 'round'; g.lineJoin = 'round'; g.stroke();
        g.strokeStyle = e.color || '#ff6a1a'; g.lineWidth = (e.ancho || 4) * px; g.stroke();
      }
      for (const m of s.marcas || []) {
        const r = 9 * px;
        g.beginPath(); g.arc(m.x, m.y, r, 0, Math.PI * 2);
        g.strokeStyle = '#ff6a1a'; g.lineWidth = 2 * px; g.stroke();
        g.beginPath(); g.moveTo(m.x - 1.8 * r, m.y); g.lineTo(m.x - 0.5 * r, m.y); g.moveTo(m.x + 0.5 * r, m.y); g.lineTo(m.x + 1.8 * r, m.y);
        g.moveTo(m.x, m.y - 1.8 * r); g.lineTo(m.x, m.y - 0.5 * r); g.moveTo(m.x, m.y + 0.5 * r); g.lineTo(m.x, m.y + 1.8 * r); g.stroke();
      }
    }
    if (this.sobre) {
      const e = this.sobre;
      trazar(g, e.pts, e.tipo === 'circulo');
      g.strokeStyle = 'rgba(79,179,232,.95)'; g.lineWidth = 3.5 * px; g.lineCap = 'round'; g.stroke();
    }
  }
  leyenda(el) {
    el.innerHTML = Object.entries(NOMBRE_CLASE).map(([k, n]) => `<div><i style="background:${COLOR_CLASE[k]}"></i>${n}</div>`).join('');
  }
}

function trazar(g, p, cerrado) {
  g.beginPath(); g.moveTo(p[0], p[1]);
  for (let i = 2; i < p.length; i += 2) g.lineTo(p[i], p[i + 1]);
  if (cerrado) g.closePath();
}
// Dibujo de trazos vectoriales (planos DXF): s = escala, (ox, oy) = desplazamiento en píxeles
export function dibujarTrazos(g, trazos, s, ox, oy) {
  g.save(); g.setTransform(s, 0, 0, s, -ox, -oy);
  g.lineCap = 'round'; g.lineJoin = 'round';
  for (const t of trazos) {
    const p = t.pts; if (p.length < 4) continue;
    g.beginPath(); g.moveTo(p[0], p[1]);
    for (let i = 2; i < p.length; i += 2) g.lineTo(p[i], p[i + 1]);
    if (t.cerrado) g.closePath();
    if (t.relleno) { g.fillStyle = t.color || '#000'; g.fill(); }
    if (t.trazo) { g.strokeStyle = t.color && t.color !== '#ffffff' ? t.color : '#000'; g.lineWidth = Math.max(t.ancho, 0.6 / s); g.setLineDash(t.guion || []); g.stroke(); }
  }
  for (const t of trazos.textos || []) {
    g.save(); g.translate(t.x, t.y); g.rotate(t.ang); g.font = `${t.h}px Arial, sans-serif`; g.fillStyle = '#000'; g.fillText(t.s, 0, 0); g.restore();
  }
  g.restore();
}
