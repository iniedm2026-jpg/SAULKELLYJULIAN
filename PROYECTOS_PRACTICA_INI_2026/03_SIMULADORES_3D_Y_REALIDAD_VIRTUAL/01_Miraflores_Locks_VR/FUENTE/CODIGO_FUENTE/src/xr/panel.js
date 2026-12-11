// VR · Panel 3D de interfaz dibujado en un canvas (texto en español, botones grandes, alto contraste).
// Se usa para el menú en la mano, la ayuda inicial y los avisos. El panel no lo tapa el escenario (depthTest desactivado)
// y no lo afectan la niebla ni el mapeo tonal.
import * as THREE from 'three';

const FUENTE = '"Segoe UI", Roboto, "Noto Sans", Arial, sans-serif';
export const COLOR = {
  fondo: 'rgba(9, 27, 46, 0.93)', borde: 'rgba(141, 187, 232, 0.55)', titulo: '#ffffff', texto: '#dbe7f3', suave: '#9fb6cc',
  boton: '#1b4469', botonHover: '#2c6aa3', botonActivo: '#1a7f45', botonInactivo: '#2a3a4a', acento: '#f0a04b', aviso: '#f0c04b',
};

export class Panel {
  // ancho y alto en metros; px = resolución horizontal del canvas
  constructor({ ancho = 0.24, alto = 0.3, px = 900, nombre = 'panel', orden = 1000 } = {}) {
    this.ancho = ancho; this.alto = alto; this.W = px; this.H = Math.round(px * alto / ancho);
    this.canvas = document.createElement('canvas'); this.canvas.width = this.W; this.canvas.height = this.H;
    this.ctx = this.canvas.getContext('2d');
    this.tex = new THREE.CanvasTexture(this.canvas);
    this.tex.colorSpace = THREE.SRGBColorSpace; this.tex.anisotropy = 4;
    const mat = new THREE.MeshBasicMaterial({ map: this.tex, transparent: true, toneMapped: false, fog: false, depthTest: false, depthWrite: false, side: THREE.DoubleSide });
    this.mesh = new THREE.Mesh(new THREE.PlaneGeometry(ancho, alto), mat);
    this.mesh.renderOrder = orden; this.mesh.name = nombre; this.mesh.userData.panel = this; this.mesh.frustumCulled = false;
    this.botones = []; this.hover = -1; this.version = 0;
  }
  get visible() { return this.mesh.visible; }
  set visible(v) { this.mesh.visible = v; }

  // fn(api) dibuja el contenido; api: { ctx, W, H, boton(x, y, w, h, texto, accion, opc), texto(...), titulo(...) }
  dibujar(fn) {
    const c = this.ctx, W = this.W, H = this.H;
    this.botones = []; this._fn = fn;
    c.clearRect(0, 0, W, H);
    redondeado(c, 4, 4, W - 8, H - 8, 34); c.fillStyle = COLOR.fondo; c.fill();
    c.lineWidth = 4; c.strokeStyle = COLOR.borde; c.stroke();
    const api = {
      ctx: c, W, H,
      boton: (x, y, w, h, texto, accion, o = {}) => {
        const i = this.botones.length; this.botones.push({ x, y, w, h, accion, inactivo: !!o.inactivo, texto: Array.isArray(texto) ? texto[0] : texto });
        const hov = i === this.hover && !o.inactivo;
        redondeado(c, x, y, w, h, 22);
        c.fillStyle = o.inactivo ? COLOR.botonInactivo : o.activo ? COLOR.botonActivo : hov ? COLOR.botonHover : (o.color || COLOR.boton);
        c.fill();
        if (hov) { c.lineWidth = 6; c.strokeStyle = '#ffffff'; c.stroke(); }
        c.fillStyle = o.inactivo ? '#7d8c9a' : '#ffffff';
        const t = Array.isArray(texto) ? texto : [texto];
        const sz = o.tam || (t.length > 1 ? 34 : 40);
        c.font = `600 ${sz}px ${FUENTE}`; c.textBaseline = 'middle'; c.textAlign = o.izq ? 'left' : 'center';
        const tx = o.izq ? x + 30 : x + w / 2;
        if (t.length === 1) c.fillText(ajustar(c, t[0], w - 40), tx, y + h / 2 + 1);
        else {
          c.fillText(ajustar(c, t[0], w - 40), tx, y + h / 2 - sz * 0.55);
          c.font = `400 ${Math.round(sz * 0.78)}px ${FUENTE}`; c.fillStyle = o.inactivo ? '#7d8c9a' : COLOR.texto;
          c.fillText(ajustar(c, t[1], w - 40), tx, y + h / 2 + sz * 0.62);
        }
        return i;
      },
      titulo: (t, y = 70, sub = null) => {
        c.fillStyle = COLOR.titulo; c.font = `700 52px ${FUENTE}`; c.textAlign = 'center'; c.textBaseline = 'middle';
        c.fillText(ajustar(c, t, W - 80), W / 2, y);
        if (sub) { c.fillStyle = COLOR.suave; c.font = `400 32px ${FUENTE}`; c.fillText(ajustar(c, sub, W - 80), W / 2, y + 50); }
      },
      texto: (t, x, y, w, o = {}) => parrafo(c, t, x, y, w, o),
    };
    fn(api);
    this.tex.needsUpdate = true; this.version++;
  }
  redibujar() { if (this._fn) this.dibujar(this._fn); }

  // índice del botón bajo un punto (uv de la intersección) o −1
  botonEn(uv) {
    const x = uv.x * this.W, y = (1 - uv.y) * this.H;
    return this.botones.findIndex(b => !b.inactivo && x >= b.x && x <= b.x + b.w && y >= b.y && y <= b.y + b.h);
  }
  setHover(i) { if (i !== this.hover) { this.hover = i; this.redibujar(); return true; } return false; }
}

function redondeado(c, x, y, w, h, r) {
  c.beginPath(); c.moveTo(x + r, y); c.arcTo(x + w, y, x + w, y + h, r); c.arcTo(x + w, y + h, x, y + h, r);
  c.arcTo(x, y + h, x, y, r); c.arcTo(x, y, x + w, y, r); c.closePath();
}
function ajustar(c, t, w) {
  t = String(t ?? '');
  if (c.measureText(t).width <= w) return t;
  while (t.length > 1 && c.measureText(t + '…').width > w) t = t.slice(0, -1);
  return t + '…';
}
// párrafo con ajuste de línea; devuelve la y siguiente
export function parrafo(c, t, x, y, w, { tam = 34, color = COLOR.texto, peso = 400, inter = 1.32, centro = false, max = 99 } = {}) {
  c.fillStyle = color; c.font = `${peso} ${tam}px ${FUENTE}`; c.textBaseline = 'top'; c.textAlign = centro ? 'center' : 'left';
  let n = 0;
  for (const par of String(t).split('\n')) {
    let linea = '';
    for (const p of par.split(' ')) {
      const prueba = linea ? linea + ' ' + p : p;
      if (c.measureText(prueba).width > w && linea) { if (n < max) c.fillText(linea, centro ? x + w / 2 : x, y); y += tam * inter; n++; linea = p; }
      else linea = prueba;
    }
    if (n < max) c.fillText(linea, centro ? x + w / 2 : x, y); y += tam * inter; n++;
  }
  return y;
}
