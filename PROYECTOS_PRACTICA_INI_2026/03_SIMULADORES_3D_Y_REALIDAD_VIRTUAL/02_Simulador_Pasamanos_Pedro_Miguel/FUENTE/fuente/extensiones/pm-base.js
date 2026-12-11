/* Simulador del pasamanos · base común de las extensiones (operación de la esclusa, entorno de Pedro Miguel,
   piezas y líneas, tutorial).
   Se carga como script clásico antes del módulo de la aplicación: define los puntos de enganche window.__pm*
   que leen los parches del bundle. */
(function () {
  'use strict';
  const PM = (window.PM = window.PM || {});
  PM.version = window.__pmVersion || '5.8.4';
  window.__pmReplicasCAD = true;

  // ---- opciones que leen los parches durante la construcción de la escena
  window.__pmAbrirCamaras = true;   // prolongar las cámaras más allá del tramo original de 92 m
  window.__pmCasa = true;           // la casa de control la construye pm-entorno.js (Pedro Miguel)
  window.__pmFondo = 20.5;          // m que se baja el fondo de las cámaras (fondo a −23 m)
  window.__pmCasetaZ = 9.0;         // casetas de la isla centradas, fuera de las vías de las locomotoras
  window.__pmSustitutoCV = function () { // el centro de visitantes de Miraflores no se construye
    const T = PM.T();
    return T ? new T.Group() : { position: { set() {} }, updateMatrixWorld() {}, traverse() {} };
  };

  // ---- acceso a la aplicación
  PM.sim = () => window.__sim;
  PM.T = () => window.__sim && window.__sim.THREE;
  PM.st = () => window.__sim.getState();
  PM.set = s => window.__sim.setState(s);
  PM.run = (...a) => window.__sim.run(...a);
  PM.interno = () => (window.__sim && window.__sim.pm) || {};
  PM.aviso = (txt, ms = 2600) => { try { PM.interno().aviso(txt, ms); } catch (e) { /* sin aviso */ } };
  PM.enVR = () => { const s = window.__sim; return !!(s && s.xr && s.xr.presenting); };
  PM.herramientas = () => !!(window.__pmUI && window.__pmUI.herramientas);
  PM.listo = () => {
    const s = window.__sim; if (!s) return false;
    const st = s.getState();
    return !!(st.loaded && st.worldReady && st.twinReady && s.machine && s.machine.ready && s.machine.revealStage >= 4 && s.lock && s.lock.ready);
  };

  // ---- eventos
  const oyentes = {};
  PM.on = (ev, fn) => { (oyentes[ev] = oyentes[ev] || []).push(fn); return () => { oyentes[ev] = oyentes[ev].filter(f => f !== fn); }; };
  PM.emit = (ev, data) => (oyentes[ev] || []).slice().forEach(f => { try { f(data); } catch (e) { console.error('[PM]', ev, e); } });

  // ---- almacenamiento local (preferencias; puede no estar disponible)
  PM.prefs = {
    get(k, d) { try { const v = localStorage.getItem('pm53.' + k); return v == null ? d : JSON.parse(v); } catch (e) { return d; } },
    set(k, v) { try { localStorage.setItem('pm53.' + k, JSON.stringify(v)); return true; } catch (e) { return false; } },
  };

  // ---- bucle por fotograma (llamado desde el parche PMtick, también en VR)
  const ticks = [];
  PM.alTick = fn => ticks.push(fn);
  PM.t = 0;
  window.__pmTick = function (estado, dt) {
    if (!PM._iniciado) {
      if (!PM.listo()) return;
      PM._iniciado = true;
      PM.emit('listo');
    }
    PM.t += dt;
    for (const f of ticks) {
      try { f(dt, estado); } catch (e) { if (!f._fallo) { f._fallo = true; console.error('[PM] tick', e); } }
    }
  };

  // ---- catálogo de piezas (generado desde el plano 5184-0002)
  try { PM.catalogo = JSON.parse(document.getElementById('pm-catalogo').textContent); } catch (e) { PM.catalogo = null; console.error('[PM] catálogo', e); }

  // ---- utilidades DOM
  PM.h = function (tag, attrs, ...hijos) {
    const el = document.createElement(tag);
    if (attrs) for (const [k, v] of Object.entries(attrs)) {
      if (v == null || v === false) continue;
      if (k === 'class') el.className = v;
      else if (k === 'text') el.textContent = v;
      else if (k === 'html') el.innerHTML = v;
      else if (k.startsWith('on') && typeof v === 'function') el.addEventListener(k.slice(2), v);
      else if (k === 'style' && typeof v === 'object') Object.assign(el.style, v);
      else el.setAttribute(k, v === true ? '' : v);
    }
    for (const h of hijos.flat()) if (h != null && h !== false) el.append(h.nodeType ? h : document.createTextNode(String(h)));
    return el;
  };
  PM.esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);
  PM.norm = s => String(s || '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();

  // Iconos SVG (trazo, 24 x 24) para los botones nuevos.
  const ICONOS = {
    entorno: '<path d="M3 20h18M5 20V9l4-3 4 3v11M13 20v-7h6v7M8 12h2M8 15h2"/>',
    piezas: '<path d="M4 7l8-4 8 4-8 4-8-4z"/><path d="M4 7v10l8 4 8-4V7M12 11v10"/>',
    ayuda: '<circle cx="12" cy="12" r="9"/><path d="M9.5 9.5a2.5 2.5 0 1 1 3.5 2.3c-.6.3-1 .9-1 1.6v.6M12 17h.01"/>',
    cerrar: '<path d="M6 6l12 12M18 6L6 18"/>',
    play: '<path d="M8 5v14l11-7z"/>',
    pausa: '<path d="M8 5v14M16 5v14"/>',
    reiniciar: '<path d="M4 12a8 8 0 1 0 2.3-5.7M4 4v4h4"/>',
    vista: '<path d="M3 12s3.5-6 9-6 9 6 9 6-3.5 6-9 6-9-6-9-6z"/><circle cx="12" cy="12" r="2.5"/>',
    buscar: '<circle cx="11" cy="11" r="6"/><path d="M20 20l-4.5-4.5"/>',
    enfocar: '<path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/><circle cx="12" cy="12" r="2"/>',
    ojo: '<path d="M3 12s3.5-6 9-6 9 6 9 6-3.5 6-9 6-9-6-9-6z"/><circle cx="12" cy="12" r="2.5"/>',
    ojoNo: '<path d="M3 12s3.5-6 9-6c2 0 3.7.8 5 1.7M21 12s-3.5 6-9 6c-2 0-3.7-.8-5-1.7M4 20L20 4"/>',
    flecha: '<path d="M9 6l6 6-6 6"/>',
    flechaIzq: '<path d="M15 6l-6 6 6 6"/>',
    arriba: '<path d="M12 19V5M6 11l6-6 6 6"/>',
    abajo: '<path d="M12 5v14M6 13l6 6 6-6"/>',
    reloj: '<circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3 2"/>',
    plano: '<path d="M4 4h11l5 5v11H4z"/><path d="M15 4v5h5M8 13h8M8 16.5h5"/>',
    esclusa: '<path d="M2 17c2 0 2-1.5 4-1.5S8 17 10 17s2-1.5 4-1.5 2 1.5 4 1.5 2-1.5 4-1.5"/><path d="M4 13V6h3v7M17 13V6h3v7M7 9l5 3 5-3"/>',
    pasamanos: '<path d="M3 17h18M5 17v-6M19 17v-6M3 11l9-4 9 4M9 17v-3h6v3"/>',
    ajustes: '<circle cx="12" cy="12" r="3"/><path d="M12 2v3M12 19v3M4.2 4.2l2.1 2.1M17.7 17.7l2.1 2.1M2 12h3M19 12h3M4.2 19.8l2.1-2.1M17.7 6.3l2.1-2.1"/>',
    desarmar: '<path d="M4 8l4-2 4 2-4 2z"/><path d="M12 14l4-2 4 2-4 2z"/><path d="M4 8v4l4 2M12 14v4l4 2 4-2v-4"/>',
    armar: '<path d="M4 7l8-4 8 4-8 4-8-4z"/><path d="M4 7v10l8 4 8-4V7M12 11v10"/>',
  };
  PM.icono = (n, t = 16) => `<svg width="${t}" height="${t}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${ICONOS[n] || ''}</svg>`;

  // ---- geometría: resta de cajas alineadas a los ejes ({x0,x1,y0,y1,z0,z1}); devuelve piezas disjuntas
  PM.restarCajas = function (caja, huecos) {
    let piezas = [caja];
    for (const h of huecos) {
      const sig = [];
      for (const p of piezas) {
        if (h.x0 >= p.x1 || h.x1 <= p.x0 || h.y0 >= p.y1 || h.y1 <= p.y0 || h.z0 >= p.z1 || h.z1 <= p.z0) { sig.push(p); continue; }
        let r = Object.assign({}, p);
        for (const [a, b] of [['x0', 'x1'], ['z0', 'z1'], ['y0', 'y1']]) {
          if (h[a] > r[a]) { sig.push(Object.assign({}, r, { [b]: h[a] })); r[a] = h[a]; }
          if (h[b] < r[b]) { sig.push(Object.assign({}, r, { [a]: h[b] })); r[b] = h[b]; }
        }
      }
      piezas = sig.filter(p => p.x1 - p.x0 > 1e-3 && p.y1 - p.y0 > 1e-3 && p.z1 - p.z0 > 1e-3);
    }
    return piezas;
  };
  PM.clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  PM.suave = t => { t = PM.clamp(t, 0, 1); return t * t * (3 - 2 * t); };
  PM.fmt = (v, d = 1) => Number(v).toFixed(d).replace('.', ',');

  // ---- dispositivo / modalidad del tutorial
  PM.modalidad = function () {
    const forzada = PM.prefs.get('modalidad', null);
    if (forzada === 'pc' || forzada === 'vr') return forzada;
    return PM.enVR() ? 'vr' : 'pc';
  };
})();
