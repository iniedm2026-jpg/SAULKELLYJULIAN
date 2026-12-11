// V4.1 · Pantalla de carga cinematográfica y menú principal, implementados a partir de las dos imágenes aprobadas
// (recursos/interfaz_aprobada/). Las capas gráficas (fondo, logotipo, título, emblema, subtítulo y cabecera del menú)
// salen de esas imágenes con herramientas/preparar_interfaz.py, sin rediseñarlas; la barra de progreso, los mensajes,
// las opciones del menú, el marco de selección y el pie son elementos reales.
// Las animaciones usan solo opacidad y transformaciones: el compositor del navegador las mantiene fluidas aunque el
// hilo principal esté ocupado construyendo el mundo 3D.
import FONDO from '../assets/inicio/carga_fondo.webp';
import LOGO from '../assets/inicio/carga_logo.webp';
import TITULO from '../assets/inicio/carga_titulo.webp';
import EMBLEMA from '../assets/inicio/carga_emblema.webp';
import SUBTITULO from '../assets/inicio/carga_subtitulo.webp';
import CABECERA from '../assets/inicio/menu_cabecera.webp';
import { CAPAS } from './inicio_capas.js';

const pctBox = (b, W, H) => `left:${(b[0] / W * 100).toFixed(3)}%;top:${(b[1] / H * 100).toFixed(3)}%;width:${((b[2] - b[0]) / W * 100).toFixed(3)}%;height:${((b[3] - b[1]) / H * 100).toFixed(3)}%`;

// ---------------------------------------------------------------------------------------------------- carga
export class LoadingScreen {
  constructor(root) {
    const C = CAPAS.carga, W = C.w, H = C.h, k = C.capas;
    // barra y mensaje en las posiciones de la imagen aprobada (px de la imagen de 1672 × 941)
    const bar = [434, 712, 1240, 720], msgTop = 743;
    root.insertAdjacentHTML('beforeend', `
      <div id="carga" class="carga2" role="progressbar" aria-valuemin="0" aria-valuemax="100" aria-valuenow="0" aria-label="Cargando Miraflores Locks">
        <div class="c2-lienzo">
          <div class="c2-fondo"><div class="c2-entra"><div class="c2-mov">
            <img class="c2-img" src="${FONDO}" alt="" draggable="false">
            <img class="c2-reflejo" src="${FONDO}" alt="" draggable="false">
            <div class="c2-brillo"></div>
          </div></div></div>
          <img class="c2-capa c2-logo" src="${LOGO}" alt="Canal de Panamá" style="${pctBox(k.logo, W, H)}" draggable="false">
          <img class="c2-capa c2-titulo" src="${TITULO}" alt="MIRAFLORES LOCKS" style="${pctBox(k.titulo, W, H)}" draggable="false">
          <img class="c2-capa c2-emblema" src="${EMBLEMA}" alt="" style="${pctBox(k.emblema, W, H)}" draggable="false">
          <img class="c2-capa c2-subtitulo" src="${SUBTITULO}" alt="Simulador Interactivo 3D | Canal de Panamá" style="${pctBox(k.subtitulo, W, H)}" draggable="false">
          <div class="c2-barra" style="${pctBox(bar, W, H)}">
            <div class="c2-pista"></div>
            <div class="c2-relleno"></div>
            <div class="c2-cabeza-mov"><div class="c2-cabeza"></div></div>
          </div>
          <div class="c2-texto" style="top:${(msgTop / H * 100).toFixed(3)}%">Inicializando el simulador…</div>
          <div class="c2-error oculto"><p></p><button type="button" class="c2-reintentar">Reintentar</button></div>
        </div>
      </div>`);
    this.el = root.querySelector('#carga');
    this.fill = this.el.querySelector('.c2-relleno');
    this.head = this.el.querySelector('.c2-cabeza-mov');
    this.text = this.el.querySelector('.c2-texto');
    this.shown = 0;
    this.el.querySelector('.c2-reintentar').addEventListener('click', () => location.reload());
    // la pantalla aparece cuando su fondo está decodificado (sin parpadeo de imágenes a medio cargar)
    const imgs = [...this.el.querySelectorAll('img')];
    Promise.all(imgs.map(i => i.decode().catch(() => { }))).then(() => this.el.classList.add('lista'));
    setTimeout(() => this.el.classList.add('lista'), 1200);
  }
  // Lleva la barra a la fracción p en 'ms' milisegundos (animación del compositor). Nunca retrocede ni llega a 1 aquí.
  set(p, ms) {
    const f = Math.max(this.shown, Math.min(p, 0.995));
    const tr = `transform ${Math.max(120, ms | 0)}ms cubic-bezier(.22,.61,.36,1)`;
    this.fill.style.transition = tr; this.head.style.transition = tr;
    this.fill.style.transform = `scaleX(${f.toFixed(4)})`; this.head.style.transform = `translateX(${(f * 100).toFixed(3)}%)`;
    this.shown = f; this.el.setAttribute('aria-valuenow', Math.round(f * 100));
  }
  // Inicio de una fase real de la carga: el avance dentro de la fase se interpola hasta el 90 % de su tramo durante el
  // tiempo estimado; el resto solo se muestra cuando la fase termina de verdad (siguiente llamada).
  stage(p0, p1, expectedMs, text) {
    if (text) this.text.textContent = text;
    this.set(p0, 180);
    requestAnimationFrame(() => this.set(p0 + (p1 - p0) * 0.9, expectedMs));
  }
  // 100 %: el brillo llega al extremo, aparece el mensaje de bienvenida y se resuelve la promesa
  complete(text = '¡Bienvenido a Miraflores Locks!') {
    this.el.dataset.fin = '1';            // la carga terminó: a partir de aquí la barra puede llegar al 100 %
    return new Promise(res => {
      const tr = 'transform 520ms cubic-bezier(.3,.7,.3,1)';
      this.fill.style.transition = tr; this.head.style.transition = tr;
      this.fill.style.transform = 'scaleX(1)'; this.head.style.transform = 'translateX(100%)';
      this.shown = 1; this.el.setAttribute('aria-valuenow', 100);
      setTimeout(() => { this.text.textContent = text; this.text.classList.add('c2-bienvenida'); this.el.classList.add('completa'); }, 520);
      setTimeout(res, 1250);
    });
  }
  // Desvanece la interfaz de carga y deja ver la escena 3D que ya se renderiza detrás
  reveal() {
    this.el.classList.add('saliendo');
    return new Promise(res => setTimeout(() => { this.el.remove(); res(); }, 2300));
  }
  error(msg) {
    const box = this.el.querySelector('.c2-error');
    box.querySelector('p').textContent = msg; box.classList.remove('oculto');
    this.el.classList.add('con-error'); this.text.textContent = 'No se pudo completar la carga.';
  }
}

// ---------------------------------------------------------------------------------------------------- menú
// Textura de curvas de nivel doradas para el marco de la opción seleccionada (como en la imagen aprobada)
function topoTexture() {
  const W = 892, H = 116, c = document.createElement('canvas'); c.width = W; c.height = H;
  const g = c.getContext('2d'), img = g.createImageData(W, H), d = img.data;
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const v = Math.sin(x * 0.0105 + Math.sin(y * 0.025) * 1.4) + 0.8 * Math.sin(y * 0.021 + x * 0.004) + 0.6 * Math.sin((x + y) * 0.0065) + 0.35 * Math.sin(x * 0.03 - y * 0.015);
    const f = (v * 2.4) % 1, l = Math.max(0, 1 - Math.abs((f < 0 ? f + 1 : f) - 0.5) * 22);
    const fade = 0.35 + 0.65 * Math.min(1, x / W * 1.6);
    const i = (y * W + x) * 4; d[i] = 238; d[i + 1] = 186; d[i + 2] = 96; d[i + 3] = l * 120 * fade;
  }
  g.putImageData(img, 0, 0);
  return c.toDataURL();
}

const OPCIONES = [
  ['tour', 'play', 'Iniciar recorrido', 'Recorrido guiado y luego a pie'],
  ['free', 'walk', 'Exploración libre', 'Camina por el complejo'],
  ['aerial', 'plane', 'Vista aérea', 'Sobrevuela las esclusas'],
  ['transit', 'ship', 'Tránsito de ejemplo', 'Un buque cruza las esclusas', 'destacado'],
  // V4.3: «Vistas de referencia» se retiró del menú del jugador (queda como herramienta interna: ?dev=1 y F9)
  ['graphics', 'gear', 'Configuración gráfica'],
  ['controls', 'keys', 'Controles'],
  ['exit', 'exit', 'Salir'],
];

export class MainMenu {
  constructor(root, ICON, version, sounds = {}) {
    const M = CAPAS.menu, b = M.capas.cabecera;
    const frame = `
      <svg class="m2-marco" viewBox="0 0 446 58" preserveAspectRatio="none" aria-hidden="true">
        <defs>
          <linearGradient id="m2-oro" x1="0" x2="1"><stop offset="0" stop-color="#8d5c14"/><stop offset=".18" stop-color="#e9b552"/><stop offset=".5" stop-color="#fff0c2"/><stop offset=".82" stop-color="#e9b552"/><stop offset="1" stop-color="#8d5c14"/></linearGradient>
          <linearGradient id="m2-fondo" x1="0" x2="1"><stop offset="0" stop-color="#2b1c07" stop-opacity=".88"/><stop offset=".5" stop-color="#3b2709" stop-opacity=".78"/><stop offset="1" stop-color="#1d1405" stop-opacity=".84"/></linearGradient>
          <linearGradient id="m2-brillo" x1="0" x2="1"><stop offset="0" stop-color="#ffe7a8" stop-opacity="0"/><stop offset=".5" stop-color="#fff6dc" stop-opacity="1"/><stop offset="1" stop-color="#ffe7a8" stop-opacity="0"/></linearGradient>
          <clipPath id="m2-recorte"><polygon points="22,1 424,1 445,29 424,57 22,57 1,29"/></clipPath>
        </defs>
        <polygon points="22,1 424,1 445,29 424,57 22,57 1,29" fill="url(#m2-fondo)"/>
        <image href="${topoTexture()}" x="0" y="0" width="446" height="58" preserveAspectRatio="none" clip-path="url(#m2-recorte)"/>
        <polygon points="25,4.5 421,4.5 440.5,29 421,53.5 25,53.5 5.5,29" fill="none" stroke="rgba(255,214,140,.30)" stroke-width="1" vector-effect="non-scaling-stroke"/>
        <polygon points="22,1 424,1 445,29 424,57 22,57 1,29" fill="none" stroke="url(#m2-oro)" stroke-width="1.7" vector-effect="non-scaling-stroke"/>
        <rect class="m2-destello" x="120" y="0" width="206" height="2.2" fill="url(#m2-brillo)"/>
        <rect class="m2-destello" x="150" y="55.8" width="146" height="1.6" fill="url(#m2-brillo)" opacity=".7"/>
      </svg>`;
    root.insertAdjacentHTML('afterbegin', `
      <div id="menu" class="menu2 oculto">
        <div class="m2-sombra"></div>
        <div class="m2-panel">
          <img class="m2-cabecera" src="${CABECERA}" alt="Canal de Panamá · MIRAFLORES LOCKS · Simulador Interactivo 3D | Canal de Panamá" draggable="false"
               style="left:calc(${b[0]} * var(--k));top:calc(${b[1]} * var(--k));width:calc(${b[2] - b[0]} * var(--k))">
          <nav class="m2-lista" aria-label="Menú principal">
            <div class="m2-selector">${frame}</div>
            ${OPCIONES.map(([a, ic, label, desc, cls], i) => `
              <button type="button" class="m2-op ${desc ? 'doble' : 'simple'} ${cls || ''}" data-a="${a}" style="--i:${i}">
                <span class="m2-icono">${ICON[ic]}</span><span class="m2-etiqueta"><span class="b">${label}</span><span class="o" aria-hidden="true">${label}</span></span>${desc ? `<small>${desc}</small>` : ''}
              </button>`).join('')}
          </nav>
          <div class="m2-pie"><span class="m2-linea"></span><p>Versión ${version} - Demostración visual independiente<br>de los sistemas reales del Canal.</p></div>
        </div>
      </div>`);
    this.el = root.querySelector('#menu');
    this.items = [...this.el.querySelectorAll('.m2-op')];
    this.selector = this.el.querySelector('.m2-selector');
    this.sounds = sounds; this.sel = 0; this.visible = false; this.enabled = false;
    this.items.forEach(btn => this.enlazar(btn));
    addEventListener('resize', () => this.place());
  }
  enlazar(btn) {
    btn.addEventListener('pointerenter', () => { if (this.enabled) this.select(this.items.indexOf(btn), true); });
    btn.addEventListener('focus', () => { if (this.enabled) this.select(this.items.indexOf(btn), false); });
  }
  // VR: opción «Realidad virtual» al principio de la lista (solo si el navegador ofrece WebXR inmersivo)
  agregarOpcionVR() {
    if (this.el.querySelector('.m2-op[data-a="vr"]')) return;
    const lista = this.el.querySelector('.m2-lista'), primero = this.items[0];
    const icono = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"><path d="M3 8.5C3 7.1 4.1 6 5.5 6h13C19.9 6 21 7.1 21 8.5v6c0 1.4-1.1 2.5-2.5 2.5h-3.2l-1.6-2.3a2 2 0 0 0-3.4 0L8.7 17H5.5A2.5 2.5 0 0 1 3 14.5z"/><circle cx="8" cy="11.5" r="1.6"/><circle cx="16" cy="11.5" r="1.6"/></svg>';
    primero.insertAdjacentHTML('beforebegin', `<button type="button" class="m2-op doble destacado" data-a="vr" style="--i:0"><span class="m2-icono">${icono}</span><span class="m2-etiqueta"><span class="b">Realidad virtual</span><span class="o" aria-hidden="true">Realidad virtual</span></span><small>Entrar con el visor y los controles</small></button>`);
    const btn = lista.querySelector('.m2-op[data-a="vr"]');
    this.items = [...this.el.querySelectorAll('.m2-op')]; this.enlazar(btn);
    if (this.visible) this.select(this.sel + 1, false);
  }
  place() {
    const b = this.items[this.sel]; if (!b) return;
    this.selector.style.transform = `translateY(${b.offsetTop}px)`;
    this.selector.style.height = b.offsetHeight + 'px';
  }
  select(i, sound) {
    i = (i + this.items.length) % this.items.length;
    if (i !== this.sel && sound) this.sounds.hover?.();
    this.sel = i;
    this.items.forEach((b, k) => b.classList.toggle('activo', k === i));
    this.place();
  }
  move(d) { this.select(this.sel + d, true); this.items[this.sel].focus({ preventScroll: true }); }
  activate() { const b = this.items[this.sel]; if (b && this.enabled) b.click(); }
  // Aparición progresiva (cabecera, opciones escalonadas, marco de selección y pie)
  show(animate = true) {
    this.el.classList.remove('oculto', 'saliendo', 'pulsado', 'm2-inactivo');
    this.el.classList.toggle('entrando', animate);
    this.visible = true; this.enabled = true;
    requestAnimationFrame(() => this.select(this.sel, false));
    clearTimeout(this._t); if (animate) this._t = setTimeout(() => this.el.classList.remove('entrando'), 2000);
  }
  // Desaparición elegante; 'pressed' resalta la opción elegida. Devuelve una promesa al terminar el desvanecimiento.
  hide(animate = true) {
    this.enabled = false; this.visible = false;
    // ocultación inmediata (pruebas, modos que se activan sin pasar por el menú); si ya se está desvaneciendo, se deja
    // terminar: el menú pasa a 'invisible' sin recalcular el diseño de la página en mitad de la transición
    if (!animate) { if (!this.el.classList.contains('saliendo')) { clearTimeout(this._t); this.el.classList.add('oculto'); this.el.classList.remove('entrando', 'pulsado'); } return Promise.resolve(); }
    clearTimeout(this._t);
    this.sounds.select?.();
    this.el.classList.remove('entrando'); this.el.classList.add('pulsado');
    return new Promise(res => {
      setTimeout(() => this.el.classList.add('saliendo'), 140);
      setTimeout(res, 640);
      this._t = setTimeout(() => { if (!this.visible) this.el.classList.add('m2-inactivo'); }, 1100);
    });
  }
}
