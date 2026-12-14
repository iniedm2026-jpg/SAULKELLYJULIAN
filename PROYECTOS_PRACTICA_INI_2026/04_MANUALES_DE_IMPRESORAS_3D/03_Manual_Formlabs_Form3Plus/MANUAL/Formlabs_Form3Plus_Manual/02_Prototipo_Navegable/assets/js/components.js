/* =====================================================================
   Visor interactivo de componentes (mapa con puntos sobre fotografías
   oficiales). Incluye un modo de ajuste para recolocar puntos y exportar
   las coordenadas cuando se reemplacen las fotografías.
   ===================================================================== */
(function () {
  'use strict';
  const H = window.F3P;
  const { esc, $, norm } = H;
  const ic = H.icon;
  const C = () => H.componentes || { vistas: [], componentes: [] };
  const POS = 'comp.pos';

  H.registerModule('visor-componentes', {
    t: 'Mapa interactivo de componentes', icon: 'target', href: '#/componentes',
    render(el0, o) {
      el0.innerHTML = '<div></div>'; const el = el0.firstChild;
      const d = C();
      if (!d.vistas.length) { el.innerHTML = '<p class="muted">Sin datos de componentes.</p>'; return; }
      const pos = H.store.get(POS, {});
      const xy = (c) => pos[c.id] || [c.x, c.y];
      let sel = o.c && d.componentes.find((c) => c.id === o.c);
      let vista = (sel && sel.vista) || o.vista || d.vistas[0].id;
      let q = '', edit = false;
      const draw = () => {
        const v = d.vistas.find((x) => x.id === vista) || d.vistas[0];
        const comps = d.componentes.filter((c) => c.vista === v.id);
        const p = H.P(v.img);
        const src = p ? H.photoSrc(p) : '';
        const ratio = p && p.w && p.h ? p.w + ' / ' + p.h : '4 / 3';
        const list = d.componentes.filter((c) => !q || norm(c.nombre + ' ' + (c.en || '') + ' ' + (c.funcion || '')).indexOf(norm(q)) >= 0);
        el.innerHTML = '<div class="view-tabs segmented sm" role="tablist">' + d.vistas.map((x) => '<button role="tab" data-v="' + esc(x.id) + '" aria-selected="' + (x.id === v.id) + '">' + esc(x.t) + ' <span class="cnt">' + d.componentes.filter((c) => c.vista === x.id).length + '</span></button>').join('') + '</div>' +
          '<div class="viewer"><div><div class="viewer-stage' + (edit ? ' editing' : '') + '"><div class="ph-frame" style="aspect-ratio:' + ratio + '"><img src="' + esc(src) + '" alt="' + esc(p ? p.descripcion || v.t : v.t) + '" style="opacity:1;object-fit:contain"></div>' +
          comps.map((c) => { const [x, y] = xy(c); const n = d.componentes.filter((k) => k.vista === v.id).indexOf(c) + 1; return '<button class="hotspot' + (sel && sel.id === c.id ? ' active' : '') + '" style="left:' + x + '%;top:' + y + '%" data-c="' + esc(c.id) + '" aria-label="' + esc(c.nombre) + '" title="' + esc(c.nombre) + '">' + n + '</button>'; }).join('') + '</div>' +
          '<p class="small muted" style="margin-top:6px">' + (p ? esc(p.credito || '') + (p.modelo ? ' · ' + esc(p.modelo) : '') + ' · ' : '') + 'Pulse un número para ver la ficha del componente.' + (edit ? ' <b class="txt-amber">Modo de ajuste: elija un componente y pulse sobre la imagen para colocar su punto.</b>' : '') + '</p></div>' +
          '<div><input class="input" type="search" data-q placeholder="Buscar componente…" value="' + esc(q) + '" aria-label="Buscar componente" style="margin-bottom:8px"><ul class="comp-list">' +
          list.map((c) => { const same = c.vista === v.id; const n = d.componentes.filter((k) => k.vista === c.vista).indexOf(c) + 1; return '<li><button data-c="' + esc(c.id) + '" class="' + (sel && sel.id === c.id ? 'active' : '') + '"><span class="n">' + (same ? n : ic('chevR', 'sm')) + '</span>' + esc(c.nombre) + (same ? '' : ' <span class="small muted">(' + esc((d.vistas.find((x) => x.id === c.vista) || {}).t || '') + ')</span>') + '</button></li>'; }).join('') + '</ul>' +
          '<div class="comp-panel card" aria-live="polite">' + (sel ? panel(sel) : '<p class="muted small">Seleccione un componente en la imagen o en la lista.</p>') + '</div>' +
          '<details class="small" style="margin-top:10px"' + (edit ? ' open' : '') + '><summary>Ajustar puntos (para mantenimiento del manual)</summary><p class="muted">Use este modo si reemplaza las fotografías por las del laboratorio. Los ajustes se guardan en este navegador; exporte el archivo y entréguelo a quien actualiza el manual (ver Guía de actualización).</p><div class="row"><button class="btn sm" data-e="toggle">' + (edit ? 'Terminar ajuste' : 'Activar ajuste') + '</button><button class="btn sm" data-e="export">' + ic('download', 'sm') + ' Exportar coordenadas</button><button class="btn sm ghost" data-e="clear">Restablecer</button></div></details></div></div>';
      };
      const panel = (c) => {
        const ph = c.img ? H.figure(c.img, { compact: true }) : '';
        return '<h3 style="margin:0">' + esc(c.nombre) + '</h3>' + (c.en ? '<div class="small muted">' + esc(c.en) + '</div>' : '') + ph +
          '<dl>' + [['Función', c.funcion], ['Ubicación', c.ubicacion], ['Importancia', c.importancia], ['Mantenimiento', c.mantenimiento], ['Precauciones', c.precauciones]].filter((x) => x[1]).map((x) => '<dt>' + x[0] + '</dt><dd>' + esc(x[1]) + '</dd>').join('') +
          (c.problemas && c.problemas.length ? '<dt>Problemas frecuentes</dt><dd>' + H.list(c.problemas) + '</dd>' : '') + '</dl>' +
          (c.cap ? '<a class="btn sm" href="' + (String(c.cap).indexOf('#') === 0 ? H.routeFor(c.cap) : '#/cap/' + esc(c.cap)) + '">' + ic('book-open', 'sm') + ' Ver capítulo ' + esc(String(c.cap).replace(/^#?(cap-)?/, '')) + '</a>' : '');
      };
      el.addEventListener('click', (e) => {
        const stage = e.target.closest('.viewer-stage');
        if (edit && stage && !e.target.closest('.hotspot') && sel) {
          const r = stage.getBoundingClientRect(); pos[sel.id] = [+((e.clientX - r.left) / r.width * 100).toFixed(1), +((e.clientY - r.top) / r.height * 100).toFixed(1)];
          sel.vista = vista; H.store.set(POS, pos); draw(); return;
        }
        const t = e.target.closest('[data-v],[data-c],[data-e]'); if (!t) return;
        if (t.dataset.v) { vista = t.dataset.v; draw(); }
        else if (t.dataset.c) { sel = d.componentes.find((c) => c.id === t.dataset.c); if (sel.vista !== vista) vista = sel.vista; draw(); if (window.innerWidth < 900) { const pnl = $('.comp-panel', el); pnl && pnl.scrollIntoView({ block: 'nearest', behavior: 'smooth' }); } }
        else if (t.dataset.e === 'toggle') { edit = !edit; draw(); }
        else if (t.dataset.e === 'export') H.download('componentes_coordenadas_' + H.today() + '.json', JSON.stringify(d.componentes.map((c) => ({ id: c.id, vista: c.vista, x: xy(c)[0], y: xy(c)[1] })), null, 2), 'application/json');
        else if (t.dataset.e === 'clear') H.confirm('¿Restablecer las posiciones originales de todos los puntos?', () => { Object.keys(pos).forEach((k) => delete pos[k]); H.store.set(POS, {}); draw(); }, 'Restablecer');
      });
      el.addEventListener('input', (e) => { if (e.target.matches('[data-q]')) { q = e.target.value; const p = e.target.selectionStart; draw(); const n = $('[data-q]', el); n.focus(); n.setSelectionRange(p, p); } });
      el.addEventListener('keydown', (e) => {
        if (!sel || !['ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown'].includes(e.key) || !e.target.closest('.hotspot')) return;
        const vs = d.componentes.filter((c) => c.vista === vista); let i = vs.indexOf(sel); if (i < 0) return;
        i = (i + (e.key === 'ArrowRight' || e.key === 'ArrowDown' ? 1 : -1) + vs.length) % vs.length; sel = vs[i]; draw();
        const b = el.querySelector('.hotspot[data-c="' + sel.id + '"]'); b && b.focus(); e.preventDefault();
      });
      draw();
    }
  });
  H.toolPage(/^\/componentes$/, 'visor-componentes', 'target', 'Capítulo 3', 'Mapa interactivo de componentes', 'Explore la Form 3+ sobre fotografías oficiales: pulse cada punto para ver la función, ubicación, problemas frecuentes, mantenimiento y precauciones del componente.');
})();
