// Interfaz en español: carga, menú principal, pausa, configuración gráfica, controles, panel de compuertas,
// tránsito de ejemplo, fichas de información, avisos y HUD discreto.
import { LoadingScreen, MainMenu } from './inicio.js';
import { REF_VIEWS } from '../player/refviews.js';
import { AUDIO_CATS } from '../render/audio.js';
import { settings, save, PRESETS, ACTIONS, keyLabel, resetKeys, quality } from '../core/settings.js';
import { events } from '../core/events.js';
import { LANES, GATE_SETS, LEVEL } from '../core/config.js';
import { TIMES } from '../world/sky.js';

const $ = (sel, root = document) => root.querySelector(sel);
const fmt = v => v.toFixed(2).replace('.', ',');
const ICON = {
  play: '<svg viewBox="0 0 24 24"><path d="M8 5v14l11-7z"/></svg>',
  walk: '<svg viewBox="0 0 24 24"><path d="M13.5 5.5a2 2 0 1 0 0-4 2 2 0 0 0 0 4zM9.8 8.9 7 23h2.1l1.8-8 2.1 2v6h2v-7.5l-2.1-2 .6-3A7.3 7.3 0 0 0 19 13v-2c-1.9 0-3.5-1-4.3-2.4l-1-1.6c-.4-.6-1-1-1.7-1-.3 0-.5.1-.8.1L6 8.3V13h2V9.6l1.8-.7"/></svg>',
  plane: '<svg viewBox="0 0 24 24"><path d="M21 16v-2l-8-5V3.5a1.5 1.5 0 0 0-3 0V9l-8 5v2l8-2.5V19l-2 1.5V22l3.5-1 3.5 1v-1.5L13 19v-5.5z"/></svg>',
  ship: '<svg viewBox="0 0 24 24"><path d="M20 21c-1.4 0-2.8-.5-4-1.3a6.9 6.9 0 0 1-8 0A6.9 6.9 0 0 1 4 21H2v2h2c1.4 0 2.7-.3 4-1a8.8 8.8 0 0 0 8 0c1.3.7 2.6 1 4 1h2v-2h-2zM3.9 19H4c1.6 0 3-.9 4-2 1 1.1 2.4 2 4 2s3-.9 4-2c1 1.1 2.4 2 4 2h.1l1.9-6.7c.1-.3 0-.5-.1-.8a1 1 0 0 0-.6-.4L20 10.6V6c0-1.1-.9-2-2-2h-3V1H9v3H6a2 2 0 0 0-2 2v4.6l-1.3.4c-.3.1-.5.3-.6.5-.1.2-.2.5-.1.8L3.9 19zM6 6h12v4l-6-2-6 2V6z"/></svg>',
  gear: '<svg viewBox="0 0 24 24"><path d="M19.4 13a7.6 7.6 0 0 0 0-2l2.1-1.6-2-3.5-2.5 1a7.4 7.4 0 0 0-1.7-1L15 3h-4l-.4 2.9c-.6.2-1.2.6-1.7 1l-2.5-1-2 3.5L6.6 11a7.6 7.6 0 0 0 0 2l-2.1 1.6 2 3.5 2.5-1c.5.4 1.1.7 1.7 1L11 21h4l.4-2.9c.6-.2 1.2-.6 1.7-1l2.5 1 2-3.5L19.4 13zM13 15.5a3.5 3.5 0 1 1 0-7 3.5 3.5 0 0 1 0 7z"/></svg>',
  keys: '<svg viewBox="0 0 24 24"><path d="M20 5H4a2 2 0 0 0-2 2v10c0 1.1.9 2 2 2h16a2 2 0 0 0 2-2V7a2 2 0 0 0-2-2zm-9 3h2v2h-2V8zm0 3h2v2h-2v-2zM8 8h2v2H8V8zm0 3h2v2H8v-2zm-1 2H5v-2h2v2zm0-3H5V8h2v2zm9 7H8v-2h8v2zm0-4h-2v-2h2v2zm0-3h-2V8h2v2zm3 3h-2v-2h2v2zm0-3h-2V8h2v2z"/></svg>',
  exit: '<svg viewBox="0 0 24 24"><path d="M10.1 15.6 11.5 17l5-5-5-5-1.4 1.4 2.6 2.6H3v2h9.7l-2.6 2.6zM19 3H5a2 2 0 0 0-2 2v4h2V5h14v14H5v-4H3v4c0 1.1.9 2 2 2h14a2 2 0 0 0 2-2V5a2 2 0 0 0-2-2z"/></svg>',
  gate: '<svg viewBox="0 0 24 24"><path d="M3 3h3v18H3zM18 3h3v18h-3zM7 6l4.5 6L7 18zM17 6l-4.5 6L17 18z"/></svg>',
  menu: '<svg viewBox="0 0 24 24"><path d="M3 6h18v2H3zm0 5h18v2H3zm0 5h18v2H3z"/></svg>',
  eye: '<svg viewBox="0 0 24 24"><path d="M12 4.5C7 4.5 2.7 7.6 1 12c1.7 4.4 6 7.5 11 7.5s9.3-3.1 11-7.5c-1.7-4.4-6-7.5-11-7.5zM12 17a5 5 0 1 1 0-10 5 5 0 0 1 0 10zm0-8a3 3 0 1 0 0 6 3 3 0 0 0 0-6z"/></svg>',
  person: '<svg viewBox="0 0 24 24"><path d="M12 12a4 4 0 1 0 0-8 4 4 0 0 0 0 8zm0 2c-2.7 0-8 1.3-8 4v2h16v-2c0-2.7-5.3-4-8-4z"/></svg>',
};

export class UI {
  constructor(app) {
    this.app = app;
    this.root = document.getElementById('ui');
    this.root.innerHTML = `
      <div id="pausa" class="pantalla oculto">
        <div class="tarjeta pausa">
          <h2>Pausa</h2>
          <button data-a="resume" class="primario">Continuar</button>
          <button data-a="vr" class="vr-op oculto primario">Entrar en realidad virtual</button>
          <div class="fila3">
            <button data-a="cam-fp">${ICON.eye}<span>1ª persona</span></button>
            <button data-a="cam-tp">${ICON.person}<span>3ª persona</span></button>
            <button data-a="cam-aerial">${ICON.plane}<span>Aérea</span></button>
          </div>
          <button data-a="gates">${ICON.gate}<span>Panel de compuertas</span></button>
          <button data-a="transit">${ICON.ship}<span>Tránsito de ejemplo</span></button>
          <button data-a="tour">${ICON.play}<span>Recorrido cinematográfico</span></button>
          <button data-a="graphics">${ICON.gear}<span>Configuración gráfica</span></button>
          <button data-a="controls">${ICON.keys}<span>Controles</span></button>
          <button data-a="tomenu">${ICON.menu}<span>Menú principal</span></button>
        </div>
      </div>
      <div id="hud" class="oculto">
        <div class="hud-modo"><b id="hud-modo">Primera persona</b><span id="hud-ayuda"></span></div>
        <div class="hud-der"><div id="brujula"><div class="aguja">N</div></div><div id="fps" class="oculto"></div></div>
        <div id="mira"></div>
        <div id="aviso-e" class="oculto"></div>
        <div id="capturar" class="oculto">Haga clic en la escena para controlar la cámara</div>
        <div class="hud-botones">
          <button data-a="cam-fp" title="Primera persona (C)">${ICON.eye}</button>
          <button data-a="cam-tp" title="Tercera persona (C)">${ICON.person}</button>
          <button data-a="cam-aerial" title="Vista aérea (V)">${ICON.plane}</button>
          <button data-a="gates" title="Panel de compuertas (G)">${ICON.gate}</button>
          <button data-a="pause" title="Menú (Esc)">${ICON.menu}</button>
        </div>
      </div>
      <div id="leyenda" class="oculto"></div>
      <div id="ficha" class="tarjeta lateral oculto"><button class="cerrar" data-a="close-ficha">✕</button><h3></h3><p></p><div class="acciones"></div></div>
      <div id="panel" class="tarjeta panel oculto"></div>
      <div id="transito" class="oculto"></div>
      <div id="avisos"></div>
      <div id="fundido"></div>`;
    // V4.1: pantalla de carga y menú principal según las imágenes aprobadas (src/ui/inicio.js)
    this.loader = new LoadingScreen(this.root);
    this.menu = new MainMenu(this.root, ICON, '1.8 VR', { hover: () => this.app.audio?.uiHover(), select: () => this.app.audio?.uiSelect() });
    this.root.addEventListener('click', e => {
      const b = e.target.closest('[data-a]'); if (!b) return;
      e.stopPropagation();
      this.app.action(b.dataset.a, b.dataset);
    });
    events.on('ops:message', m => this.toast(m.text, m.type));
    events.on('ops:change', () => { if (this.panelKind === 'compuertas') this.renderGates(); this.refreshFicha?.(); });
    events.on('hud:hint', t => this.toast(t, 'info', 1800));
    events.on('caption', t => this.caption(t));
    events.on('transit:stage', s => this.renderTransitBar(s));
    events.on('transit:end', () => this.hideTransitBar());
    events.on('transit:pause', () => this.renderTransitBar());
  }

  // ---------------------------------------------------------------- pantallas
  loading(p0, p1, ms, text) { this.loader.stage(p0, p1, ms, text); }
  showMenu(v, animate = false) { if (v) this.menu.show(animate); else this.menu.hide(false); }
  showPause(v) { $('#pausa').classList.toggle('oculto', !v); }
  // V5.0 · fundido: flash() = pulso breve; flash(true) oscurece y resuelve al terminar; flash(false) aclara
  flash(state) {
    const el = $('#fundido'), T = settings.reduceMotion ? 120 : 280;
    if (state === undefined) { el.classList.add('on'); setTimeout(() => el.classList.remove('on'), T); return Promise.resolve(); }
    el.classList.toggle('on', !!state); return new Promise(r => setTimeout(r, T));
  }
  showHud(v) { $('#hud').classList.toggle('oculto', !v); }
  setMode(label, help) { $('#hud-modo').textContent = label; $('#hud-ayuda').textContent = help || ''; $('#mira').classList.toggle('oculto', label !== 'Primera persona'); }
  prompt(text) { const el = $('#aviso-e'); if (!text) { el.classList.add('oculto'); return; } el.innerHTML = text; el.classList.remove('oculto'); }
  clickHint(v) { $('#capturar').classList.toggle('oculto', !v); }
  fps(v) { const el = $('#fps'); el.classList.toggle('oculto', !settings.showFps); el.textContent = v + ' FPS'; }
  compass(yawDeg) { $('#brujula .aguja').style.transform = `rotate(${yawDeg}deg)`; }
  caption(t) { const el = $('#leyenda'); if (!t) { el.classList.add('oculto'); return; } el.textContent = t; el.classList.remove('oculto'); el.style.animation = 'none'; void el.offsetWidth; el.style.animation = ''; }
  toast(text, type = 'info', ms = 4200) {
    const el = document.createElement('div'); el.className = 'aviso ' + type; el.textContent = text;
    $('#avisos').appendChild(el); setTimeout(() => el.classList.add('salir'), ms); setTimeout(() => el.remove(), ms + 600);
    while ($('#avisos').children.length > 4) $('#avisos').firstChild.remove();
  }

  // ---------------------------------------------------------------- ficha de información
  showInfo(title, text, actions = []) {
    const f = $('#ficha'); f.classList.remove('oculto');
    f.querySelector('h3').textContent = title; f.querySelector('p').textContent = text;
    f.querySelector('.acciones').innerHTML = actions.map(a => `<button data-a="${a.a}" ${Object.entries(a.data || {}).map(([k, v]) => `data-${k}="${v}"`).join(' ')} class="${a.cls || ''}">${a.label}</button>`).join('');
    this.refreshFicha = null;
  }
  hideInfo() { $('#ficha').classList.add('oculto'); this.refreshFicha = null; }
  showGateInfo(laneId, setId) {
    const draw = () => {
      const ops = this.app.ops, d = ops.describe(laneId, setId), lane = LANES.find(l => l.id === laneId);
      const open = ops.lanes[laneId].sets[setId].target > 0.5;
      const diff = Math.abs(d.up - d.down);
      const text = `${d.set.note}\nHoja: 19,5 m × 2,1 m · altura ${(d.set.leafTop - d.set.sill).toFixed(1).replace('.', ',')} m · ${d.set.pairs.length > 1 ? 'dos pares (dobles)' : 'un par'}.\nEstado: ${d.state}. Agua: ${d.upName} ${fmt(d.up)} m · ${d.downName} ${fmt(d.down)} m.`;
      const actions = [{ a: 'gate-toggle', label: open ? 'Cerrar compuertas' : 'Abrir compuertas', data: { lane: laneId, set: setId }, cls: 'primario' }];
      if (d.set.up !== d.set.down && diff > 0.05 && !open) actions.push({ a: 'gate-eq', label: 'Igualar niveles', data: { lane: laneId, set: setId } });
      actions.push({ a: 'gates', label: 'Panel de compuertas' });
      this.showInfo(`${d.set.name} · ${lane.name}`, text, actions);
      this.refreshFicha = draw;
    };
    draw();
  }

  // ---------------------------------------------------------------- paneles
  openPanel(kind) { this.panelKind = kind; const p = $('#panel'); p.classList.remove('oculto'); ({ graficos: () => this.renderGraphics(), controles: () => this.renderControls(), compuertas: () => this.renderGates(), transito: () => this.renderTransitDialog(), vistas: () => this.renderRefViews() })[kind](); }
  closePanel() { this.panelKind = null; $('#panel').classList.add('oculto'); }

  renderGraphics() {
    const q = quality();
    const sel = (id, opts, val) => `<select id="${id}">${opts.map(([v, l]) => `<option value="${v}" ${String(v) === String(val) ? 'selected' : ''}>${l}</option>`).join('')}</select>`;
    $('#panel').innerHTML = `
      <button class="cerrar" data-a="close-panel">✕</button>
      <h2>Configuración gráfica</h2>
      <div class="presets">${Object.entries(PRESETS).map(([k, p]) => `<button data-a="preset" data-p="${k}" class="${settings.preset === k && !Object.keys(settings.custom).length ? 'activo' : ''}">${p.label}</button>`).join('')}</div>
      <div class="rejilla">
        <label>Resolución de render</label><div><input type="range" id="g-res" min="0.5" max="1.5" step="0.05" value="${q.resolution}"><span id="g-res-v">${Math.round(q.resolution * 100)} %</span></div>
        <label>Sombras</label>${sel('g-sh', [['off', 'Desactivadas'], ['bajas', 'Bajas'], ['altas', 'Altas']], q.shadows)}
        <label>Reflejos del agua</label>${sel('g-rf', [['cielo', 'Cielo'], ['completos', 'Cielo y nubes animadas']], q.reflections)}
        <label>Posproceso (color cinematográfico)</label>${sel('g-pp', [['1', 'Activado'], ['0', 'Desactivado']], q.post ? 1 : 0)}
        <label>Resplandor (bloom)</label>${sel('g-bl', [['1', 'Activado'], ['0', 'Desactivado']], q.bloom ? 1 : 0)}
        <label>Densidad de vegetación *</label><div><input type="range" id="g-tr" min="0.1" max="1" step="0.05" value="${q.treeDensity}"><span id="g-tr-v">${Math.round(q.treeDensity * 100)} %</span></div>
        <label>Hora del día</label>${sel('g-tm', Object.entries(TIMES).map(([k, t]) => [k, t.label]), settings.timeOfDay)}
        <label>Campo de visión</label><div><input type="range" id="g-fov" min="50" max="100" step="1" value="${settings.fov}"><span id="g-fov-v">${settings.fov}°</span></div>
        <label>Minimapa</label>${sel('g-mm', [['1', 'Visible'], ['0', 'Oculto']], settings.minimap === false ? 0 : 1)}
        <label>Tamaño del minimapa</label>${sel('g-mms', [['pequeño', 'Pequeño'], ['mediano', 'Mediano'], ['grande', 'Grande']], settings.mapSize || 'mediano')}
        <label>Orientación del minimapa</label>${sel('g-mmo', [['0', 'Norte arriba'], ['1', 'Rumbo arriba']], settings.mapHeadingUp ? 1 : 0)}
        <label>Reducir movimiento de cámara</label>${sel('g-rm', [['0', 'No'], ['1', 'Sí (fundidos en vez de vuelos)']], settings.reduceMotion ? 1 : 0)}
        <label>Mostrar FPS</label>${sel('g-fps', [['0', 'No'], ['1', 'Sí']], settings.showFps ? 1 : 0)}
        <label>Volumen general</label><div><input type="range" id="g-vol" min="0" max="1" step="0.05" value="${settings.volume}"><span id="g-vol-v">${Math.round(settings.volume * 100)} %</span></div>
        ${AUDIO_CATS.map(([k, label]) => `<label>· ${label}</label><div><input type="range" id="g-vol-${k}" min="0" max="1" step="0.05" value="${settings.vol?.[k] ?? 1}"><span id="g-vol-${k}-v">${Math.round((settings.vol?.[k] ?? 1) * 100)} %</span></div>`).join('')}
      </div>
      <p class="nota">* La densidad de vegetación y la calidad de texturas se aplican al reiniciar.</p>
      <div class="acciones">
        <button data-a="fullscreen">${document.fullscreenElement ? 'Salir de pantalla completa' : 'Pantalla completa'}</button>
        <button data-a="apply-graphics" class="primario">Aplicar</button>
        <button data-a="reload">Reiniciar ahora</button>
      </div>`;
    for (const [id, suf, k] of [['g-res', ' %', 100], ['g-tr', ' %', 100], ['g-fov', '°', 1], ['g-vol', ' %', 100], ...AUDIO_CATS.map(([c]) => ['g-vol-' + c, ' %', 100])]) {
      $('#' + id).addEventListener('input', e => { $('#' + id + '-v').textContent = Math.round(e.target.value * k) + suf; });
    }
  }
  readGraphics() {
    return {
      resolution: parseFloat($('#g-res').value), shadows: $('#g-sh').value, reflections: $('#g-rf').value,
      post: $('#g-pp').value === '1', bloom: $('#g-bl').value === '1', treeDensity: parseFloat($('#g-tr').value),
      time: $('#g-tm').value, fov: parseInt($('#g-fov').value), showFps: $('#g-fps').value === '1', volume: parseFloat($('#g-vol').value),
      minimap: $('#g-mm').value === '1', mapSize: $('#g-mms').value, mapHeadingUp: $('#g-mmo').value === '1', reduceMotion: $('#g-rm').value === '1',
      vol: Object.fromEntries(AUDIO_CATS.map(([c]) => [c, parseFloat($('#g-vol-' + c).value)])),
    };
  }

  renderControls() {
    $('#panel').innerHTML = `
      <button class="cerrar" data-a="close-panel">✕</button>
      <h2>Controles</h2>
      <div class="teclas">${ACTIONS.map(a => `<div class="tecla"><span>${a.label}</span><button data-a="rebind" data-k="${a.id}" class="kbd">${keyLabel(settings.keys[a.id])}</button></div>`).join('')}
        <div class="tecla"><span>Mirar</span><span class="kbd fija">Ratón</span></div>
        <div class="tecla"><span>Menú de pausa</span><span class="kbd fija">Esc</span></div>
        <div class="tecla"><span>Vista aérea: girar / desplazar / acercar</span><span class="kbd fija">Arrastrar · Clic der. · Rueda</span></div>
        <div class="tecla"><span>Seleccionar elementos (vista aérea)</span><span class="kbd fija">Clic</span></div>
      </div>
      <div class="rejilla">
        <label>Sensibilidad del ratón</label><div><input type="range" id="c-sens" min="0.3" max="2.5" step="0.05" value="${settings.sensitivity}"><span id="c-sens-v">${settings.sensitivity.toFixed(2)}</span></div>
        <label>Invertir eje vertical</label><select id="c-inv"><option value="0">No</option><option value="1" ${settings.invertY ? 'selected' : ''}>Sí</option></select>
      </div>
      <div class="acciones"><button data-a="reset-keys">Restablecer teclas</button><button data-a="close-panel" class="primario">Listo</button></div>`;
    $('#c-sens').addEventListener('input', e => { settings.sensitivity = parseFloat(e.target.value); $('#c-sens-v').textContent = settings.sensitivity.toFixed(2); save(); });
    $('#c-inv').addEventListener('change', e => { settings.invertY = e.target.value === '1'; save(); });
  }
  rebind(btn, id) {
    btn.textContent = 'Pulse una tecla…'; btn.classList.add('esperando');
    this.app.input.captureNext = code => {
      if (code !== 'Escape') { for (const k of Object.keys(settings.keys)) if (settings.keys[k] === code && k !== id) settings.keys[k] = null; settings.keys[id] = code; save(); }
      this.renderControls();
    };
  }

  renderGates() {
    const ops = this.app.ops;
    const lanes = LANES.map(lane => {
      const ln = ops.lanes[lane.id];
      const rows = GATE_SETS.map(s => {
        const st = ln.sets[s.id], d = ops.describe(lane.id, s.id);
        const open = st.target > 0.5, moving = ops.isMoving(lane.id, s.id);
        const canEq = s.up !== s.down && Math.abs(d.up - d.down) > 0.05 && !open;
        return `<div class="compuerta ${open ? 'abierta' : ''} ${moving ? 'moviendo' : ''}">
          <div class="c-nombre">${s.name}<small>${d.state}</small></div>
          <div class="c-acc">
            <button data-a="gate-toggle" data-lane="${lane.id}" data-set="${s.id}" ${ops.locked[lane.id] ? 'disabled' : ''}>${open ? 'Cerrar' : 'Abrir'}</button>
            ${s.up !== s.down ? `<button data-a="gate-eq" data-lane="${lane.id}" data-set="${s.id}" ${canEq && !ops.locked[lane.id] && !ln.flow ? '' : 'disabled'}>Igualar</button>` : ''}
            <button data-a="gate-look" data-lane="${lane.id}" data-set="${s.id}" title="Ver">◎</button>
          </div></div>`;
      }).join('');
      const bar = (v, min, max) => `<div class="nivel"><div style="height:${Math.round((v - min) / (max - min) * 100)}%"></div></div>`;
      const dl = this.app.director?.lanes[lane.id], modo = dl ? (dl.mode === 'manual' ? 'control manual' : dl.mode === 'pendiente' ? 'manual pendiente (termina el tránsito)' : 'automática') : '';
      return `<div class="via"><h3>${lane.name}${ops.locked[lane.id] ? ' <em>· en tránsito</em>' : ''}</h3>
        ${dl ? `<p class="nota">Operación: <b>${modo}</b>${dl.cur ? ` · ${dl.cur.stages[dl.cur.i]?.label || ''}` : ''} <button data-a="lane-manual" data-lane="${lane.id}">${dl.mode === 'auto' ? 'Tomar control manual' : 'Volver a automático'}</button></p>` : ''}
        <div class="niveles">
          <div><span>Lago</span>${bar(LEVEL.lake, -3, 17)}<b>${fmt(LEVEL.lake)}</b></div>
          <div><span>Superior</span>${bar(ln.levels.U, -3, 17)}<b>${fmt(ln.levels.U)}</b></div>
          <div><span>Inferior</span>${bar(ln.levels.L, -3, 17)}<b>${fmt(ln.levels.L)}</b></div>
          <div><span>Pacífico</span>${bar(LEVEL.sea, -3, 17)}<b>${fmt(LEVEL.sea)}</b></div>
        </div>${rows}</div>`;
    }).join('');
    $('#panel').innerHTML = `
      <button class="cerrar" data-a="close-panel">✕</button>
      <h2>Compuertas y niveles</h2>
      <p class="nota">Demostración visual segura. Las compuertas solo abren con el agua al mismo nivel a ambos lados; "Igualar" pasa el agua por las alcantarillas (por gravedad).</p>
      <div class="vias">${lanes}</div>
      <div class="acciones">
        <label class="vel">Velocidad de la demostración
          <select data-role="speed">${[1, 5, 10, 20, 40].map(v => `<option value="${v}" ${ops.speed === v ? 'selected' : ''}>×${v}${v === 1 ? ' (tiempo real)' : ''}</option>`).join('')}</select></label>
        <button data-a="ops-reset">Restablecer operación automática</button>
        <button data-a="close-panel" class="primario">Cerrar</button>
      </div>`;
    $('#panel [data-role="speed"]').addEventListener('change', e => { ops.speed = parseInt(e.target.value); this.renderTransitBar(); });
  }

  renderRefViews() {
    $('#panel').innerHTML = `<button class="cerrar" data-a="close-panel">✕</button><h2>Vistas de referencia</h2>
      <p class="nota">Cámaras situadas en los mismos puntos de vista que las fotografías y la imagen satelital usadas para reconstruir el sitio. Compare el modelo con la referencia indicada.</p>
      <div class="lista-vistas">${REF_VIEWS.map((v, i) => `<button data-a="refview" data-k="${i}"><span>${v.name}</span><small>${v.ref}</small></button>`).join('')}</div>
      <div class="acciones"><button data-a="close-panel">Cerrar</button></div>`;
  }
  renderTransitDialog() {
    $('#panel').innerHTML = `
      <button class="cerrar" data-a="close-panel">✕</button>
      <h2>🚢 Tránsito de ejemplo</h2>
      <p class="nota">Aparece un buque de demostración que cruza una vía coordinando compuertas, niveles de agua y locomotoras. Puede observarlo desde cualquier cámara.</p>
      <div class="rejilla">
        <label>Vía</label><select id="t-via"><option value="E">Vía Este (junto al Centro de Visitantes)</option><option value="O">Vía Oeste</option></select>
        <label>Sentido</label><select id="t-dir"><option value="norte">Subida: Pacífico → Lago Miraflores</option><option value="sur">Bajada: Lago Miraflores → Pacífico</option></select>
        <label>Cámara</label><select id="t-cam"><option value="follow">Aérea siguiendo al buque</option><option value="keep">Mantener la cámara actual</option></select>
      </div>
      <div class="acciones"><button data-a="close-panel">Cancelar</button><button data-a="transit-start" class="primario">Iniciar tránsito</button></div>`;
  }
  readTransit() { return { lane: $('#t-via').value, dir: $('#t-dir').value, cam: $('#t-cam').value }; }

  renderTransitBar(s) {
    const t = this.app.transit; const el = $('#transito');
    if (!t || !t.active) { if (!s || s.index < s.total) return; }
    if (s) this.lastStage = s;
    const st = this.lastStage || { index: 0, total: 1, label: '' };
    el.classList.remove('oculto');
    const pct = Math.round(Math.min(1, st.index / Math.max(1, st.total - 1)) * 100);
    el.innerHTML = `
      <div class="t-info"><span class="t-tit">🚢 Tránsito de ejemplo · ${t?.dir === 'sur' ? 'Bajada' : 'Subida'} · ${t?.laneId === 'O' ? 'Vía Oeste' : 'Vía Este'}</span>
        <span class="t-etapa">${st.label}</span><div class="t-prog"><div style="width:${pct}%"></div></div></div>
      <div class="t-btn">
        <button data-a="transit-pause">${t?.paused ? '▶ Continuar' : '⏸ Pausar'}</button>
        <button data-a="transit-restart">↺ Reiniciar</button>
        <button data-a="transit-stop">■ Detener</button>
        <button data-a="transit-follow">🎥 Seguir buque</button>
        <select data-role="tspeed">${[1, 5, 10, 20, 40].map(v => `<option value="${v}" ${this.app.ops.speed === v ? 'selected' : ''}>×${v}</option>`).join('')}</select>
      </div>`;
    el.querySelector('[data-role="tspeed"]').addEventListener('change', e => { this.app.ops.speed = parseInt(e.target.value); });
  }
  hideTransitBar() { setTimeout(() => { if (!this.app.transit.active) $('#transito').classList.add('oculto'); }, 1500); }
}
