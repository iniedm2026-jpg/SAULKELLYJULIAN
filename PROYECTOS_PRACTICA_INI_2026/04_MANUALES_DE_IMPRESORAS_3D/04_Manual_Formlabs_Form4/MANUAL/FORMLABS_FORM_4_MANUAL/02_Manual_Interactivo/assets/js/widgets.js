/* =====================================================================
   Widgets interactivos del manual Formlabs Form 4. Cada widget recibe
   un contenedor (elemento DOM) y lo llena y enlaza.
   Persistencia solo en el navegador (localStorage). Sin servicios externos.
   ===================================================================== */
(function () {
  'use strict';
  const H = window.FL4, esc = H.esc, ic = H.icon, tb = H.tagBadges;
  const W = H.W = {};
  const list = (a) => (a && a.length ? '<ul class="small">' + a.map((x) => '<li>' + tb(x) + '</li>').join('') + '</ul>' : '<p class="small muted">Sin información documentada.</p>');
  const extLink = (u, t) => u ? '<a href="' + esc(u) + '" target="_blank" rel="noopener">' + esc(t || u.replace(/^https?:\/\/(www\.)?/, '').replace(/\/$/, '')) + ' ' + ic('link', 'sm') + '</a>' : '';
  H.extLink = extLink;
  const guideLinks = (ids) => (ids || []).filter((g) => H.guias[g]).map((g) => '<a class="btn sm" href="#/guia/' + g + '">' + ic('graduation', 'sm') + esc(H.guias[g].t) + '</a>').join(' ');
  H.guideLinks = guideLinks;

  /* ================= Avisos con palabra de señal (ANSI Z535 / ISO 3864) ================= */
  const SIG = { 'PELIGRO': 'danger', 'ADVERTENCIA': 'warning', 'PRECAUCIÓN': 'caution', 'AVISO': 'notice', 'NOTA': 'notice', 'CONSEJO': 'tip' };
  const avNorm = (a) => (typeof a === 'string' ? { nivel: 'PRECAUCIÓN', txt: a } : a);
  W.callout = function (a) {
    a = avNorm(a); const c = SIG[a.nivel] || 'notice';
    return '<div class="callout ' + c + '"><div class="ico">' + ic(a.nivel === 'NOTA' || a.nivel === 'AVISO' ? 'info' : a.nivel === 'CONSEJO' ? 'star' : 'alert', 'sm') + '</div><div><b class="sig">' + esc(a.nivel) + '</b><p>' + tb(a.txt) + '</p></div></div>';
  };
  W.senales = function (el) {
    el.innerHTML = [['danger', 'PELIGRO', 'flame', 'Situación que, si no se evita, causará lesiones graves o la muerte.'], ['warning', 'ADVERTENCIA', 'alert', 'Situación que, si no se evita, podría causar lesiones graves.'], ['caution', 'PRECAUCIÓN', 'alert', 'Situación que, si no se evita, podría causar lesiones leves o moderadas.'], ['notice', 'AVISO', 'info', 'Prácticas que pueden dañar el equipo o el trabajo, sin riesgo de lesiones.'], ['tip', 'CONSEJO', 'star', 'Buenas prácticas que mejoran el resultado.']]
      .map((s) => '<div class="callout ' + s[0] + '"><div class="ico">' + ic(s[2], 'sm') + '</div><div><b class="sig">' + s[1] + '</b><p>' + s[3] + '</p></div></div>').join('') +
      '<h4 style="margin-top:16px">Etiquetas de origen del contenido</h4><div class="chip-row">' + Object.keys(H.TAGS).map((k) => '<span class="tg ' + H.TAGS[k][1] + '">' + H.TAGS[k][0] + '</span>').join('') + '</div>' +
      '<p class="small muted" style="margin-top:8px">OFICIAL FORMLABS: artículo, manual o especificación oficial. SDS/TDS: hojas de seguridad o técnicas del material. RECOMENDACIÓN ACP PROPUESTA: buena práctica sugerida, aún no aprobada como política. POR VERIFICAR: confirmar en el equipo institucional. TÉCNICO AUTORIZADO: no lo realiza el operador.</p>';
  };

  /* ================= Videos y QR ================= */
  W.videoMini = function (v) {
    return '<div class="vid-mini"><a class="vthumb" href="' + esc(v.url) + '" target="_blank" rel="noopener" title="Abrir en YouTube (requiere internet)">' + (v.thumb ? '<img src="' + esc(v.thumb) + '" alt="" loading="lazy">' : '') + '<span class="play">' + ic('play') + '</span><span class="dur">' + esc(v.dur) + '</span></a>' +
      '<div class="vm-txt"><b>' + esc(v.t) + '</b><span class="small muted">' + esc(v.canal) + ' · ' + esc(v.modelo) + ' · ' + esc(v.idioma) + '</span><button class="btn sm" data-qr="' + esc(v.id) + '">' + ic('qr', 'sm') + 'Ver en el teléfono (QR)</button></div></div>';
  };
  document.addEventListener('click', (e) => {
    const q = e.target.closest('[data-qr]'); if (!q) return;
    const v = (H.videos || []).find((x) => x.id === q.dataset.qr); if (v) { e.preventDefault(); H.qrModal(v.url, v.t, 'Abre el video oficial en el teléfono (YouTube). Requiere internet en el teléfono.'); }
  });
  let keyHandler = null;
  document.addEventListener('keydown', (e) => { if (keyHandler) keyHandler(e); });

  /* ================= Mapa interactivo de componentes ================= */
  W.componentes = function (el, sel) {
    const V = H.componentViews || [], CC = H.components || [];
    const saved = () => H.store.get('hotspots', {});
    let view = (V[0] || {}).id, comp = null, editing = false;
    if (sel) { const c = CC.find((x) => x.id === sel); if (c) { view = c.vista; comp = c.id; } }
    function pos(c) { const s = saved()[c.id]; return s ? s : c.x != null ? { x: c.x, y: c.y } : null; }
    function draw() {
      const v = V.find((x) => x.id === view) || V[0];
      const lst = CC.filter((c) => c.vista === view);
      if (v && v.oficial) lst.sort((a, b) => (a.num || 99) - (b.num || 99)); // lista en el orden de la numeración oficial
      if (!comp || !lst.some((c) => c.id === comp)) comp = lst[0] && lst[0].id;
      const c = CC.find((x) => x.id === comp);
      const lab = (x, i) => (v && v.oficial ? (x.num || '•') : i + 1); // numeración oficial de la imagen cuando existe
      el.innerHTML =
        '<div class="row" style="justify-content:space-between;margin-bottom:12px"><div class="view-tabs chip-row" role="tablist">' +
        V.map((x) => '<button class="chip" role="tab" data-view="' + x.id + '" aria-pressed="' + (x.id === view) + '">' + esc(x.t) + ' <span class="cnt">' + CC.filter((c2) => c2.vista === x.id).length + '</span></button>').join('') +
        '</div><div class="row"><button class="btn sm ' + (editing ? 'primary' : 'ghost') + '" data-edit>' + ic('edit', 'sm') + (editing ? 'Terminar edición' : 'Ajustar puntos') + '</button>' +
        (editing ? '<button class="btn sm" data-export>' + ic('download', 'sm') + 'Exportar coordenadas</button><button class="btn sm ghost" data-reset>Restablecer</button>' : '') + '</div></div>' +
        (editing ? W.callout({ nivel: 'NOTA', txt: 'Modo de ajuste: seleccione un componente de la lista y haga clic sobre la imagen para mover su punto. Las coordenadas se guardan en este navegador y pueden exportarse.' }) : '') +
        '<div class="viewer"><div><div class="viewer-stage' + (editing ? ' editing' : '') + '">' + H.photoSlot(v && v.foto, { noCaption: true, noOpen: true }) +
        lst.map((x, i) => { const p = pos(x); return p ? '<button class="hotspot' + (x.estado === 'verificar' ? ' provisional' : '') + (x.id === comp ? ' active' : '') + '" style="left:' + p.x + '%;top:' + p.y + '%" data-comp="' + x.id + '" aria-label="' + esc(x.nombre) + '" title="' + esc(x.nombre) + '">' + lab(x, i) + '</button>' : ''; }).join('') +
        '</div><p class="small muted" style="margin-top:8px">' + ic('info', 'sm') + ' ' + esc(v && v.nota || 'Imagen oficial © Formlabs. Los puntos indican la ubicación aproximada; los de borde discontinuo corresponden a elementos por verificar.') + '</p>' +
        '<ul class="comp-list">' + lst.map((x, i) => '<li><button data-comp="' + x.id + '" class="' + (x.id === comp ? 'active' : '') + '"><span class="n">' + lab(x, i) + '</span>' + esc(x.nombre) + (pos(x) ? '' : ' <span class="small muted">(no visible en esta imagen)</span>') + '</button></li>').join('') + '</ul></div>' +
        '<div class="card comp-panel" aria-live="polite">' + (c ? panel(c) : '') + '</div></div>';
    }
    function panel(c) {
      return '<div class="eyebrow">' + ic('target', 'sm') + 'Componente' + (c.estado === 'verificar' ? ' · <span class="tg tag-ver">POR VERIFICAR</span>' : '') + '</div><h3>' + esc(c.nombre) + '</h3><p class="small muted" style="margin-top:-4px">Nombre oficial: <b>' + esc(c.en || '—') + '</b></p>' +
        (c.foto && c.foto !== (V.find((x) => x.id === view) || {}).foto ? H.photoSlot(c.foto, { compact: true }) : '') +
        '<dl><dt>Ubicación</dt><dd>' + tb(c.ubicacion || '—') + '</dd><dt>Función</dt><dd>' + tb(c.funcion || '—') + '</dd>' +
        '<dt>Precauciones</dt><dd>' + list(c.precauciones) + '</dd><dt>Mantenimiento</dt><dd>' + list(c.mantenimiento) + '</dd><dt>Fallos frecuentes</dt><dd>' + list(c.fallos) + '</dd></dl>' +
        '<div class="row" style="margin-top:10px">' + guideLinks(c.guias) + (c.cap ? '<a class="btn sm ghost" href="#/cap/' + parseInt(c.cap, 10) + '">' + ic('book', 'sm') + 'Capítulo ' + parseInt(c.cap, 10) + '</a>' : '') + '</div>' +
        (c.fuente ? '<p class="small muted" style="margin-top:10px">Fuente: ' + extLink(c.fuente) + '</p>' : '');
    }
    el.addEventListener('click', (e) => {
      const t = e.target;
      const vb = t.closest('[data-view]'); if (vb) { view = vb.dataset.view; comp = null; draw(); return; }
      const cb = t.closest('[data-comp]'); if (cb) { comp = cb.dataset.comp; draw(); if (window.innerWidth < 900) { const p = el.querySelector('.comp-panel'); if (p) p.scrollIntoView({ block: 'start', behavior: 'smooth' }); } return; }
      if (t.closest('[data-edit]')) { editing = !editing; draw(); return; }
      if (t.closest('[data-export]')) { H.download('coordenadas_componentes_Form4.json', JSON.stringify(saved(), null, 2), 'application/json'); return; }
      if (t.closest('[data-reset]')) { if (confirm('¿Restablecer las coordenadas a los valores del manual?')) { H.store.set('hotspots', {}); draw(); } return; }
      const stage = t.closest('.viewer-stage');
      if (stage && editing && comp) {
        const r = stage.getBoundingClientRect();
        const x = Math.round(((e.clientX - r.left) / r.width) * 1000) / 10, y = Math.round(((e.clientY - r.top) / r.height) * 1000) / 10;
        const s = saved(); s[comp] = { x, y }; H.store.set('hotspots', s); draw();
      }
    });
    draw();
  };

  /* ================= Lavado y curado por material (tabla oficial) ================= */
  H.washCureFor = function (m) {
    const n = H.norm(m.nombre).replace(/\s*resin\s*/g, ' ').replace(/\s+/g, ' ').trim();
    return (H.washCure || []).filter((w) => {
      const k = H.norm(w.material).replace(/\s*resin\s*/g, ' ').replace(/\s+/g, ' ').trim();
      return k === n || (k.length > 3 && (n.indexOf(k) === 0 || k.indexOf(n) === 0));
    });
  };
  const wcTable = (rows, cols) => '<div class="table-wrap"><table class="t small"><thead><tr>' + cols.map((c) => '<th>' + c[0] + '</th>').join('') + '</tr></thead><tbody>' +
    rows.map((r) => '<tr>' + cols.map((c) => '<td>' + esc(r[c[1]] || '—') + '</td>').join('') + '</tr>').join('') + '</tbody></table></div>';
  W.washCureBlock = function (m) {
    const w = H.washCureFor(m);
    if (!w.length) return '<p class="small muted">No hay tiempos oficiales de lavado o curado para este material en las tablas consultadas. <span class="tg tag-ver">POR VERIFICAR</span></p>';
    return w.map((x) => (w.length > 1 ? '<p class="small"><b>' + esc(x.material) + '</b></p>' : '') +
      (x.wash && x.wash.length ? '<p class="small" style="margin:6px 0 4px"><b>' + ic('wash', 'sm') + ' Lavado</b></p>' + wcTable(x.wash, [['Equipo', 'equipo'], ['Solvente', 'solvente'], ['Tiempo', 'tiempo'], ['Nota', 'nota']]) : '') +
      (x.cure && x.cure.length ? '<p class="small" style="margin:10px 0 4px"><b>' + ic('sun', 'sm') + ' Poscurado</b></p>' + wcTable(x.cure, [['Equipo', 'equipo'], ['Tiempo', 'tiempo'], ['Temperatura', 'temp'], ['Nota', 'nota']]) : '') +
      (x.notas ? '<p class="small muted">' + tb(x.notas) + '</p>' : '') + '<p class="small muted">Fuente: ' + (x.fuentes || []).map((u) => extLink(u)).join(' · ') + ' <span class="tg tag-of">OFICIAL FORMLABS</span></p>').join('<hr>');
  };
  W.lavadoCurado = function (el, inicial) {
    let q = inicial || '';
    function draw() {
      const n = H.norm(q);
      const rows = (H.washCure || []).filter((w) => !n || H.norm(w.material).indexOf(n) >= 0);
      el.innerHTML = W.callout({ nivel: 'ADVERTENCIA', txt: 'No existen tiempos universales: use siempre los valores oficiales del material y del equipo que va a utilizar. El sobrelavado y el sobrecurado también dañan las piezas. Consulte la SDS antes de manipular solventes. [oficial]' }) +
        '<div class="row" style="margin:14px 0"><label class="field-inline">' + ic('search', 'sm') + '<input type="search" id="wcq" placeholder="Filtrar por material…" value="' + esc(q) + '" aria-label="Filtrar por material"></label><span class="small muted">' + rows.length + ' materiales</span><button class="btn sm ghost" onclick="window.print()">' + ic('printer', 'sm') + 'Imprimir</button></div>' +
        '<div class="table-wrap"><table class="t small wc"><thead><tr><th>Material</th><th>Lavado (equipo · solvente · tiempo)</th><th>Poscurado (equipo · tiempo · temperatura)</th></tr></thead><tbody>' +
        rows.map((w) => '<tr><td><b>' + esc(w.material) + '</b>' + (w.notas ? '<br><span class="muted">' + tb(w.notas) + '</span>' : '') + '</td><td>' + (w.wash || []).map((x) => esc([x.equipo, x.solvente, x.tiempo].filter(Boolean).join(' · ')) + (x.nota ? ' <span class="muted">(' + esc(x.nota) + ')</span>' : '')).join('<br>') + '</td><td>' +
          (w.cure || []).map((x) => esc([x.equipo, x.tiempo, x.temp].filter(Boolean).join(' · ')) + (x.nota ? ' <span class="muted">(' + esc(x.nota) + ')</span>' : '')).join('<br>') + '</td></tr>').join('') + '</tbody></table></div>' +
        '<p class="small muted" style="margin-top:8px">Fuentes oficiales: ' + Array.from(new Set([].concat.apply([], (H.washCure || []).map((w) => w.fuentes || [])))).map((u) => extLink(u)).join(' · ') + '</p>';
      const i = el.querySelector('#wcq'); i.addEventListener('input', () => { q = i.value; draw(); const j = el.querySelector('#wcq'); j.focus(); j.setSelectionRange(q.length, q.length); });
    }
    draw();
  };

  /* ================= Catálogo y comparador de resinas ================= */
  W.materiales = function (el, sel) {
    const MM = H.materials || [];
    let fam = '', q = '', cur = sel || '', cmp = H.store.get('comparar', []).filter((id) => MM.some((m) => m.id === id));
    const fams = Array.from(new Set(MM.map((m) => m.familia_es || m.familia))).filter(Boolean);
    function card(m) {
      const im = H.thumbImg(m.foto, m.nombre);
      return '<button class="card link mat-card' + (cmp.indexOf(m.id) >= 0 ? ' sel' : '') + (im ? ' has-img' : '') + '" data-mat="' + m.id + '">' + (im ? '<span class="mat-img">' + im + '<span class="mat-swatch" style="background:' + esc(m.color || '#999') + '"></span></span>' : '<span class="mat-swatch big" style="background:' + esc(m.color || '#999') + '"></span>') + '<span class="mc-body"><b>' + esc(m.nombre) + '</b><span class="small muted">' + esc(m.familia_es || m.familia || '') + '</span>' +
        (m.estado === 'verificar' ? '<span class="tg tag-ver">POR VERIFICAR</span>' : '') + '</span></button>';
    }
    function draw() {
      const n = H.norm(q);
      const lst = MM.filter((m) => (!fam || (m.familia_es || m.familia) === fam) && (!n || H.norm([m.nombre, m.familia, m.familia_es, m.descripcion, (m.aplicaciones || []).join(' ')].join(' ')).indexOf(n) >= 0));
      el.innerHTML = '<div class="filters"><div class="chip-row"><button class="chip" data-fam="" aria-pressed="' + !fam + '">Todas (' + MM.length + ')</button>' + fams.map((f) => '<button class="chip" data-fam="' + esc(f) + '" aria-pressed="' + (fam === f) + '">' + esc(f) + '</button>').join('') + '</div>' +
        '<div class="row"><label class="field-inline">' + ic('search', 'sm') + '<input type="search" id="mq" placeholder="Buscar resina o aplicación…" value="' + esc(q) + '" aria-label="Buscar resina"></label>' +
        '<button class="btn sm' + (cmp.length > 1 ? ' primary' : '') + '" data-cmp ' + (cmp.length > 1 ? '' : 'disabled') + '>' + ic('compare', 'sm') + 'Comparar (' + cmp.length + '/4)</button>' + (cmp.length ? '<button class="btn sm ghost" data-clr>Limpiar selección</button>' : '') + '</div></div>' +
        '<p class="small muted">Pulse una resina para ver su ficha. En la ficha puede agregarla al comparador (máximo 4). Compatibilidad según la tienda oficial de Formlabs; propiedades según la TDS de cada material.</p>' +
        '<div class="mat-grid">' + lst.map(card).join('') + '</div>' + (lst.length ? '' : '<div class="empty-state">' + ic('filter') + '<p>Ninguna resina coincide.</p></div>');
      const i = el.querySelector('#mq'); i.addEventListener('input', () => { q = i.value; draw(); const j = el.querySelector('#mq'); j.focus(); j.setSelectionRange(q.length, q.length); });
    }
    function ficha(id) {
      const m = MM.find((x) => x.id === id); if (!m) return;
      const inCmp = cmp.indexOf(m.id) >= 0;
      const md = H.modal({
        title: m.nombre, size: 'lg',
        body: '<div class="grid c2" style="align-items:start"><div>' + (m.foto ? H.photoSlot(m.foto) : '<div class="mat-hero" style="background:' + esc(m.color || '#999') + '"></div>') + '</div><div>' +
          '<div class="row" style="margin-bottom:8px"><span class="badge">' + esc(m.familia_es || m.familia || '') + '</span>' + (m.version ? '<span class="badge outline">' + esc(m.version) + '</span>' : '') + (m.estado === 'verificar' ? '<span class="tg tag-ver">POR VERIFICAR</span>' : '<span class="tg tag-of">OFICIAL FORMLABS</span>') + '</div>' +
          '<p>' + tb(m.descripcion || '') + '</p>' + (m.aplicaciones && m.aplicaciones.length ? '<p class="small"><b>Aplicaciones:</b> ' + m.aplicaciones.map(esc).join(' · ') + '</p>' : '') +
          '<p class="small"><b>Compatibilidad:</b> ' + tb(m.compat || '—') + '</p>' +
          '<div class="row"><button class="btn sm ' + (inCmp ? '' : 'primary') + '" data-addcmp="' + m.id + '">' + ic(inCmp ? 'minus' : 'plus', 'sm') + (inCmp ? 'Quitar del comparador' : 'Agregar al comparador') + '</button>' + (m.tds ? '<a class="btn sm" href="' + esc(m.tds) + '" target="_blank" rel="noopener">' + ic('file', 'sm') + 'TDS (internet)</a>' : '') + (m.sds ? '<a class="btn sm" href="' + esc(m.sds) + '" target="_blank" rel="noopener">' + ic('shield', 'sm') + 'SDS (internet)</a>' : '') + '</div></div></div>' +
          (m.propiedades && m.propiedades.length ? '<h4 style="margin-top:16px">Propiedades (TDS)</h4><div class="table-wrap"><table class="t small"><tbody>' + m.propiedades.map((p) => '<tr><th>' + esc(p[0]) + '</th><td>' + esc(p[1]) + '</td></tr>').join('') + '</tbody></table></div>' : '') +
          (m.condiciones_tds ? '<p class="small muted">' + ic('info', 'sm') + ' Condiciones de ensayo: ' + tb(m.condiciones_tds) + '</p>' : '') +
          '<h4 style="margin-top:16px">Lavado y poscurado oficiales</h4>' + W.washCureBlock(m) +
          (m.precauciones && m.precauciones.length ? '<h4 style="margin-top:16px">Precauciones</h4>' + list(m.precauciones) : '') +
          (m.notas ? W.callout({ nivel: 'NOTA', txt: m.notas }) : '') +
          '<p class="small muted" style="margin-top:12px">Antes de manipular la resina, lea su SDS vigente. Las hojas técnicas y de seguridad se abren en el sitio oficial de Formlabs (requiere internet); copias consultadas en la carpeta 06_Fuentes_y_Referencias.</p>'
      });
      md.el.addEventListener('click', (e) => {
        const b = e.target.closest('[data-addcmp]'); if (!b) return;
        const k = cmp.indexOf(m.id);
        if (k >= 0) cmp.splice(k, 1); else if (cmp.length >= 4) { H.toast('Máximo 4 resinas en el comparador'); return; } else cmp.push(m.id);
        H.store.set('comparar', cmp); md.close(); draw(); H.toast(k >= 0 ? 'Quitada del comparador' : 'Agregada al comparador');
      });
    }
    function comparar() {
      const ms = cmp.map((id) => MM.find((m) => m.id === id)).filter(Boolean);
      const props = []; ms.forEach((m) => (m.propiedades || []).forEach((p) => { if (props.indexOf(p[0]) < 0) props.push(p[0]); }));
      const val = (m, p) => { const r = (m.propiedades || []).find((x) => x[0] === p); return r ? r[1] : '—'; };
      const wc = (m, k) => H.washCureFor(m).map((w) => (w[k] || []).map((x) => [x.equipo, x.solvente, x.tiempo, x.temp].filter(Boolean).join(' · ')).join('<br>')).join('<br>') || '—';
      H.modal({
        title: 'Comparador de resinas', size: 'xl',
        body: '<div class="table-wrap"><table class="t small cmp"><thead><tr><th></th>' + ms.map((m) => '<th><span class="mat-swatch" style="background:' + esc(m.color) + '"></span> ' + esc(m.nombre) + '</th>').join('') + '</tr></thead><tbody>' +
          '<tr><th>Familia</th>' + ms.map((m) => '<td>' + esc(m.familia_es || m.familia) + '</td>').join('') + '</tr>' +
          '<tr><th>Aplicaciones</th>' + ms.map((m) => '<td>' + esc((m.aplicaciones || []).join(', ')) + '</td>').join('') + '</tr>' +
          props.map((p) => '<tr><th>' + esc(p) + '</th>' + ms.map((m) => '<td>' + esc(val(m, p)) + '</td>').join('') + '</tr>').join('') +
          '<tr><th>Lavado oficial</th>' + ms.map((m) => '<td>' + wc(m, 'wash') + '</td>').join('') + '</tr>' +
          '<tr><th>Poscurado oficial</th>' + ms.map((m) => '<td>' + wc(m, 'cure') + '</td>').join('') + '</tr>' +
          '<tr><th>Estado</th>' + ms.map((m) => '<td>' + (m.estado === 'verificar' ? '<span class="tg tag-ver">POR VERIFICAR</span>' : '<span class="tg tag-of">OFICIAL</span>') + '</td>').join('') + '</tr>' +
          '</tbody></table></div><p class="small muted" style="margin-top:8px">Valores tal como figuran en cada TDS; las condiciones de ensayo pueden diferir entre materiales. No compare valores obtenidos con métodos distintos sin revisar la TDS.</p>'
      });
    }
    el.addEventListener('click', (e) => {
      const f = e.target.closest('[data-fam]'); if (f) { fam = f.dataset.fam; draw(); return; }
      const m = e.target.closest('[data-mat]'); if (m) { ficha(m.dataset.mat); return; }
      if (e.target.closest('[data-cmp]')) { comparar(); return; }
      if (e.target.closest('[data-clr]')) { cmp = []; H.store.set('comparar', cmp); draw(); }
    });
    draw(); if (cur) ficha(cur);
  };

  /* ================= Galería de defectos ================= */
  W.defectos = function (el, sel) {
    const DD = H.defects || [];
    let q = '';
    function draw() {
      const n = H.norm(q);
      const lst = DD.filter((d) => !n || H.norm([d.nombre, d.en, d.sintomas, (d.causas || []).join(' ')].join(' ')).indexOf(n) >= 0);
      el.innerHTML = '<div class="row" style="margin-bottom:14px"><label class="field-inline">' + ic('search', 'sm') + '<input type="search" id="dfq" placeholder="Buscar defecto o síntoma…" value="' + esc(q) + '" aria-label="Buscar defecto"></label><span class="small muted">' + lst.length + ' de ' + DD.length + ' defectos</span></div>' +
        '<div class="grid c3">' + lst.map((d) => '<button class="card link defect-card" data-def="' + d.id + '">' + H.photoSlot(d.foto, { noCaption: true, compact: true, noOpen: true }) +
          '<div class="body"><b>' + esc(d.nombre) + '</b>' + (d.en ? '<span class="small muted">' + esc(d.en) + '</span>' : '') + '<p>' + esc(H.stripTags(d.sintomas || '')) + '</p></div></button>').join('') + '</div>' +
        (lst.length ? '' : '<div class="empty-state">' + ic('filter') + '<p>No hay defectos que coincidan.</p></div>');
      const i = el.querySelector('#dfq'); i.addEventListener('input', () => { q = i.value; draw(); const j = el.querySelector('#dfq'); j.focus(); j.setSelectionRange(q.length, q.length); });
    }
    function open(id) {
      const d = DD.find((x) => x.id === id); if (!d) return;
      H.modal({
        title: d.nombre, size: 'lg',
        body: '<div class="grid c2" style="align-items:start">' + H.photoSlot(d.foto, { caption: d.desc_img }) + '<div>' + (d.en ? '<p class="small muted">' + esc(d.en) + '</p>' : '') +
          '<h4>Síntomas</h4><p>' + tb(d.sintomas || '') + '</p><h4>Causas posibles</h4>' + list(d.causas) + '</div></div>' +
          '<h4 style="margin-top:14px">Qué hacer</h4>' + list(d.soluciones) +
          '<div class="row" style="margin-top:12px">' + guideLinks([d.guia]) + '<a class="btn sm ghost" href="#/diagnostico">' + ic('pulse', 'sm') + 'Diagnóstico interactivo</a></div>' +
          (d.fuente ? '<p class="small muted" style="margin-top:10px">Fuente: ' + extLink(d.fuente) + '</p>' : '')
      });
    }
    el.addEventListener('click', (e) => { const d = e.target.closest('[data-def]'); if (d) open(d.dataset.def); });
    draw(); if (sel) open(sel);
  };

  /* ================= Guía paso a paso ================= */
  W.tutorial = function (el, id) {
    const G = H.guide(id); if (!G) { el.innerHTML = '<p>Guía no encontrada.</p>'; return; }
    const N = G.pasos.length, key = 'tut.' + id;
    let st = H.store.get(key, { i: -1, done: {}, fin: {} }); st.done = st.done || {}; st.fin = st.fin || {};
    let i = Math.max(-1, Math.min(st.i == null ? -1 : st.i, N));
    const vids = (H.videos || []).filter((v) => v.yt === G.video || (v.guias || []).indexOf(id) >= 0).concat((H.videos || []).filter((v) => !G.video && (v.caps || []).indexOf(+G.cap) >= 0 && !v.tecnico)).slice(0, 2);
    const cover = H.guideCover(G);
    const fuente = G.oficial ? '<span class="tg tag-of">' + ic('check', 'sm') + 'PROCEDIMIENTO OFICIAL FORMLABS, TRADUCIDO</span>' : '<span class="tg tag-acp">GUÍA COMPUESTA POR LA ACP A PARTIR DE FUENTES OFICIALES</span>';
    const auth = /t[ée]cnico/i.test(G.autorizacion || '') ? 'tag-tec' : /operador/i.test(G.autorizacion || '') ? 'tag-acp' : 'tag-opt';
    function save() { st.i = i; H.store.set(key, st); }
    function dots() {
      const doneN = Object.keys(st.done).length;
      return '<div class="gp-progress"><div class="gp-bar" role="progressbar" aria-valuemin="0" aria-valuemax="' + N + '" aria-valuenow="' + doneN + '" aria-label="Pasos completados"><i style="width:' + (doneN / N * 100) + '%"></i></div>' +
        '<ol class="gp-dots">' + G.pasos.map((p, j) => '<li><button data-step="' + j + '" class="' + (j === i ? 'active ' : '') + (st.done[j] ? 'done' : '') + '" title="' + esc((j + 1) + '. ' + p.t) + '" aria-label="Paso ' + (j + 1) + ': ' + esc(p.t) + '">' + (st.done[j] ? ic('check', 'sm') : j + 1) + '</button></li>').join('') + '</ol>' +
        '<span class="small muted gp-count">' + doneN + ' de ' + N + ' completados</span></div>';
    }
    function head() {
      return '<div class="gp-head"><div class="row"><span class="badge blue">' + esc(G.nivel || 'Básico') + '</span><span class="tg ' + auth + '">' + esc(G.autorizacion || 'Operador capacitado') + '</span><span class="badge">' + ic('clock', 'sm') + esc(G.tiempo || 'No indicado') + '</span><span class="badge">' + N + ' pasos</span>' + fuente + '</div>' +
        '<div class="row"><button class="btn sm ghost" data-taller title="Pantalla completa con letra grande, para usar junto a la impresora">' + ic('expand', 'sm') + 'Modo taller</button><button class="btn sm ghost" data-print>' + ic('printer', 'sm') + 'Imprimir procedimiento</button></div></div>';
    }
    function intro() {
      return '<div class="gp-intro"><div class="gp-intro-media" data-gallery>' + H.photoSlot(cover, { noCaption: true }) + '</div><div class="gp-intro-txt">' +
        '<div class="eyebrow">' + ic('info', 'sm') + 'Antes de empezar</div>' + (G.objetivo ? '<p class="lead">' + tb(G.objetivo) + '</p>' : '') +
        (G.cuando ? '<p><b>Cuándo hacerlo:</b> ' + tb(G.cuando) + '</p>' : '') +
        (G.condiciones ? '<p><b>Condiciones iniciales:</b> ' + tb(G.condiciones) + '</p>' : '') +
        (G.epp && G.epp.length ? '<div class="gp-tools"><b>Protección personal</b><div class="chip-row">' + G.epp.map((h) => '<span class="chip static">' + ic('shield', 'sm') + esc(h) + '</span>').join('') + '</div></div>' : '') +
        (G.herr && G.herr.length ? '<div class="gp-tools"><b>Herramientas y materiales</b><div class="chip-row">' + G.herr.map((h) => '<span class="chip static">' + ic('wrench', 'sm') + esc(h) + '</span>').join('') + '</div></div>' : '') +
        (G.av || []).map(W.callout).join('') +
        '<details class="gp-steplist"><summary>Ver los ' + N + ' pasos</summary><ol>' + G.pasos.map((p, j) => '<li><button data-step="' + j + '">' + esc(p.t) + '</button></li>').join('') + '</ol></details>' +
        '<div class="gp-actions"><button class="btn primary lg" data-start>' + ic('play', 'sm') + (Object.keys(st.done).length ? 'Continuar' : 'Comenzar') + '</button></div>' +
        (vids.length ? '<div class="gp-vids"><b class="small">Video oficial relacionado</b>' + vids.map(W.videoMini).join('') + '</div>' : '') +
        '<p class="small muted gp-src">Fuente: ' + (G.fuente || []).map((u) => extLink(u)).join(' · ') + '. Traducción y adaptación interna para capacitación; imágenes © Formlabs.</p></div></div>';
    }
    function step() {
      const s = G.pasos[i];
      return '<div class="gp-step"><div class="gp-media" data-gallery>' + H.photoSlot(s.foto, { noCaption: true }) +
        (() => { const p = H.P(s.foto), r = p && p.pend && p.ref ? H.P(p.ref) : null;
          if (r) return '<p class="gp-desc">' + ic('image', 'sm') + '<span><b>' + (p.refGen ? 'Imagen general de la guía (no muestra este paso):' : 'Imagen oficial de referencia:') + '</b> ' + esc(r.t) + (s.desc ? '<br><span class="muted">Fotografía institucional pendiente (' + p.c + '): ' + esc(s.desc) + '</span>' : '') + '</span></p>';
          return s.desc ? '<p class="gp-desc">' + ic('image', 'sm') + '<span><b>' + (p && p.pend ? 'Fotografía pendiente:' : 'En la imagen:') + '</b> ' + esc(s.desc) + '</span></p>' : ''; })() + '</div>' +
        '<div class="gp-text step-body"><div class="big-n">Paso ' + (i + 1) + ' de ' + N + '</div><h2>' + esc(s.t) + '</h2>' +
        '<p class="gp-txt">' + tb(s.txt) + '</p>' + (s.av || []).map(W.callout).join('') +
        '<div class="gp-actions"><button class="btn" data-prev>' + ic('chevL', 'sm') + 'Anterior</button>' +
        (H.canSpeak ? '<button class="btn ghost" data-speak title="Leer este paso en voz alta">' + ic('speaker', 'sm') + 'Escuchar</button>' : '') +
        '<button class="btn primary lg" data-next>' + ic('check', 'sm') + (i === N - 1 ? 'Listo, terminar' : 'Listo, siguiente') + '</button></div>' +
        '<label class="check small"><input type="checkbox" data-done ' + (st.done[i] ? 'checked' : '') + '> Marcar este paso como completado</label>' +
        '<p class="small muted gp-help">' + ic('help', 'sm') + '¿Algo no sale como se describe? Deténgase, <a href="#/asistente?q=' + encodeURIComponent(s.t) + '">consulte al asistente</a> o abra el <a href="#/diagnostico">diagnóstico</a>.</p></div></div>';
    }
    function final() {
      const F = G.final || [];
      return '<div class="gp-final"><div class="gp-ok">' + ic('check', 'xl') + '</div><h2>Guía completada</h2><p>Completó ' + Object.keys(st.done).length + ' de ' + N + ' pasos de «' + esc(G.t) + '».</p>' +
        (F.length ? '<div class="card flat" style="text-align:left;max-width:640px;margin:14px auto"><b>Lista de comprobación final</b><div style="display:grid;gap:6px;margin-top:8px">' + F.map((it, j) => '<label class="check"><input type="checkbox" data-fin="' + j + '" ' + (st.fin[j] ? 'checked' : '') + '> ' + tb(it) + '</label>').join('') + '</div></div>' : '') +
        '<div class="gp-actions center"><a class="btn primary" href="#/cap/' + G.cap + '">' + ic('book', 'sm') + 'Volver al capítulo ' + G.cap + '</a>' +
        '<a class="btn" href="#/bitacora?nuevo=mant&guia=' + id + '">' + ic('clipboard', 'sm') + 'Registrar en la bitácora</a>' +
        '<button class="btn ghost" data-restart>' + ic('refresh', 'sm') + 'Repetir desde el inicio</button></div>' +
        (vids.length ? '<div class="gp-vids">' + vids.map(W.videoMini).join('') + '</div>' : '') + '</div>';
    }
    function printable() {
      const w = window.open('', '_blank'); if (!w) { H.toast('Permita ventanas emergentes para imprimir'); return; }
      const img = (c) => { const p = H.P(c); return p && !p.pend ? '<img src="' + location.href.split('#')[0].replace(/[^/]*$/, '') + H.photoThumb(p) + '" alt="">' : '<div class="pend">Fotografía pendiente' + (p ? ': ' + esc(p.t) : '') + '</div>'; };
      w.document.write('<!doctype html><html lang="es"><head><meta charset="utf-8"><title>' + esc(G.t) + '</title><style>body{font:11pt/1.45 "Segoe UI",Arial,sans-serif;color:#141414;margin:16mm}h1{font-size:18pt;margin:0 0 4px}.m{color:#555;font-size:9.5pt}.st{display:grid;grid-template-columns:62mm 1fr;gap:12px;border-top:1px solid #ddd;padding:10px 0;break-inside:avoid}.st img{width:62mm;border-radius:6px}.pend{width:62mm;height:40mm;border:1px dashed #b96808;display:grid;place-items:center;color:#b96808;font-size:9pt;text-align:center}.n{font-weight:700;color:#b96808}.av{border-left:4px solid #e66a00;padding:4px 8px;background:#fff4e0;margin:6px 0;font-size:10pt}footer{margin-top:14px;font-size:8.5pt;color:#666}</style></head><body>' +
        '<h1>' + esc(G.t) + '</h1><p class="m">Formlabs Form 4 · Nivel: ' + esc(G.nivel) + ' · Autorización: ' + esc(G.autorizacion || '') + ' · Duración: ' + esc(G.tiempo || 'No indicado') + '</p>' +
        (G.objetivo ? '<p>' + esc(H.stripTags(G.objetivo)) + '</p>' : '') + (G.epp && G.epp.length ? '<p><b>EPP:</b> ' + G.epp.map(esc).join(', ') + '</p>' : '') + (G.herr && G.herr.length ? '<p><b>Herramientas:</b> ' + G.herr.map(esc).join(', ') + '</p>' : '') +
        (G.av || []).map((a) => '<div class="av"><b>' + esc(a.nivel) + ':</b> ' + esc(H.stripTags(a.txt)) + '</div>').join('') +
        G.pasos.map((s, j) => '<div class="st">' + img(s.foto) + '<div><div class="n">Paso ' + (j + 1) + '</div><b>' + esc(s.t) + '</b><p>' + esc(H.stripTags(s.txt)) + '</p>' + (s.av || []).map((a) => '<div class="av"><b>' + esc(a.nivel) + ':</b> ' + esc(H.stripTags(a.txt)) + '</div>').join('') + '</div></div>').join('') +
        ((G.final || []).length ? '<h3>Comprobación final</h3><ul>' + G.final.map((x) => '<li>☐ ' + esc(H.stripTags(x)) + '</li>').join('') + '</ul>' : '') +
        '<footer>Fuente: ' + (G.fuente || []).map(esc).join(' · ') + '. Material de consulta interna · División de Ingeniería, ACP. Imágenes © Formlabs.</footer><script>window.onload=function(){setTimeout(function(){window.print()},400)}<\/script></body></html>');
      w.document.close();
    }
    function draw() { el.innerHTML = '<div class="gp' + (el.classList.contains('taller') ? ' taller' : '') + '">' + head() + dots() + '<div class="gp-body">' + (i < 0 ? intro() : i >= N ? final() : step()) + '</div></div>'; }
    function go(n) { i = Math.max(-1, Math.min(n, N)); save(); draw(); const t = el.querySelector('.gp-body'); if (t && t.getBoundingClientRect().top < 0) el.scrollIntoView({ block: 'start' }); }
    function next() { if (i >= 0 && i < N) st.done[i] = true; if (i === N - 1) H.toast('Guía completada'); go(i + 1); }
    el.addEventListener('click', (e) => {
      const b = e.target.closest('[data-step]'); if (b) { go(+b.dataset.step); return; }
      if (e.target.closest('[data-start]')) { const d = Object.keys(st.done).length; go(d && d < N ? Math.min(N - 1, d) : 0); return; }
      if (e.target.closest('[data-prev]')) { go(i - 1); return; }
      if (e.target.closest('[data-next]')) { next(); return; }
      if (e.target.closest('[data-restart]')) { st = { i: 0, done: {}, fin: {} }; go(0); return; }
      if (e.target.closest('[data-print]')) { printable(); return; }
      const sp = e.target.closest('[data-speak]'); if (sp) { const s = G.pasos[i]; H.speak('Paso ' + (i + 1) + '. ' + s.t + '. ' + s.txt + ' ' + (s.av || []).map((a) => a.nivel + ': ' + a.txt).join('. '), sp); return; }
      if (e.target.closest('[data-taller]')) {
        const on = !el.classList.contains('taller'); el.classList.toggle('taller', on);
        try { if (on && el.requestFullscreen) el.requestFullscreen(); else if (!on && document.fullscreenElement) document.exitFullscreen(); } catch (err) { /* sin pantalla completa */ }
        draw();
      }
    });
    el.addEventListener('change', (e) => {
      if (e.target.matches('[data-done]')) { if (e.target.checked) st.done[i] = true; else delete st.done[i]; save(); draw(); }
      if (e.target.matches('[data-fin]')) { if (e.target.checked) st.fin[e.target.dataset.fin] = 1; else delete st.fin[e.target.dataset.fin]; save(); }
    });
    document.addEventListener('fullscreenchange', () => { if (!document.fullscreenElement && el.classList.contains('taller')) { el.classList.remove('taller'); draw(); } });
    let x0 = null;
    el.addEventListener('touchstart', (e) => { if (e.target.closest('.gp-media')) x0 = e.touches[0].clientX; }, { passive: true });
    el.addEventListener('touchend', (e) => { if (x0 == null) return; const dx = e.changedTouches[0].clientX - x0; x0 = null; if (Math.abs(dx) > 60) { if (dx < 0) next(); else go(i - 1); } });
    keyHandler = (e) => {
      if (!document.body.contains(el)) { keyHandler = null; return; }
      if (/INPUT|TEXTAREA|SELECT/.test(e.target.tagName || '') || document.querySelector('.modal-backdrop, .lightbox')) return;
      if (e.key === 'ArrowRight') { e.preventDefault(); if (i < 0) go(0); else next(); } else if (e.key === 'ArrowLeft') { e.preventDefault(); go(i - 1); }
    };
    draw();
  };

  /* ================= Diagnóstico interactivo ================= */
  H.diagCats = [
    { id: 'energia', t: 'Energía, pantalla y firmware', icon: 'power' }, { id: 'red', t: 'Red, PreForm y cámara', icon: 'wifi' },
    { id: 'consumibles', t: 'Cartucho, tanque, mezclador y plataforma', icon: 'cartridge' }, { id: 'impresion', t: 'Fallos de impresión', icon: 'layers' },
    { id: 'calidad', t: 'Calidad y dimensiones', icon: 'ruler' }, { id: 'mecanico', t: 'Óptica, temperatura y mecánica', icon: 'wrench' }, { id: 'postproceso', t: 'Form Wash, Form Cure y piezas', icon: 'wash' }
  ];
  const SEGURIDAD = { q: 'Antes de continuar: ¿hay humo, olor a quemado, chispas, cables dañados, resina o líquido sobre componentes eléctricos, la LPU o el interior de la impresora, o alguna persona con resina en los ojos o la piel?', ayuda: 'Observe sin tocar. Ante la duda, responda «Sí».', op: [{ t: 'Sí, o no estoy seguro', go: '__stop' }, { t: 'No', go: 'inicio' }] };
  const STOP = { tipo: 'stop', txt: 'Detenga el uso inmediatamente. Si es seguro hacerlo, detenga la impresión y apague el equipo; si hay riesgo eléctrico, humo o llama, no lo toque, aléjese y siga el plan de emergencia del edificio. Si hubo contacto con resina, siga los primeros auxilios del capítulo 2 (agua y jabón para la piel; enjuague prolongado con agua para los ojos) y busque atención médica si la SDS lo indica. No intente reparar el equipo: informe al responsable y al técnico autorizado, y contacte al soporte oficial de Formlabs. Registre el incidente.', ref: '#/cap/2' };
  W.diagnosticoHome = function (el, q) {
    const TT = H.diagTrees || [];
    function draw(qs) {
      const n = H.norm(qs || '');
      const trees = TT.filter((t) => !n || H.norm(t.titulo + ' ' + (t.sintomas || []).join(' ')).indexOf(n) >= 0);
      el.innerHTML =
        '<div class="grid c3" style="margin-bottom:22px">' +
        '<div class="card"><h3>' + ic('search', 'sm') + ' Por síntoma</h3><input class="input" id="dq" type="search" placeholder="Ej.: no hay pieza, mezclador, Wi-Fi…" value="' + esc(qs || '') + '" aria-label="Buscar por síntoma"><p class="small muted" style="margin-top:8px">' + trees.length + ' de ' + TT.length + ' casos.</p></div>' +
        '<div class="card"><h3>' + ic('alert', 'sm') + ' Por mensaje de error</h3><p class="small">Busque el texto que aparece en la pantalla de la Form 4.</p><a class="btn sm" href="#/errores">' + ic('alert', 'sm') + 'Biblioteca de mensajes</a></div>' +
        '<div class="card"><h3>' + ic('image', 'sm') + ' Por imagen</h3><p class="small">Compare la pieza con la galería de defectos documentados.</p><a class="btn sm" href="#/defectos">' + ic('grid', 'sm') + 'Galería de defectos</a></div></div>' +
        '<div class="diag-cats">' + H.diagCats.map((c) => {
          const ts = trees.filter((t) => t.cat === c.id); if (!ts.length) return '';
          const cim = H.thumbImg((ts.find((t) => H.refPhoto(t.foto)) || {}).foto, '');
          return '<div class="card diag-cat">' + (cim ? '<div class="diag-cat-img">' + cim + '</div>' : '') + '<h3>' + ic(c.icon) + esc(c.t) + '</h3><ul>' + ts.map((t) => { const ti = H.thumbImg(t.foto, ''); return '<li><button data-tree="' + t.id + '">' + (ti ? '<span class="dt-thumb">' + ti + '</span>' : ic('chevR', 'sm')) + esc(t.titulo) + '</button></li>'; }).join('') + '</ul></div>';
        }).join('') + '</div>' + (trees.length ? '' : '<div class="empty-state">' + ic('search') + '<p>Ningún caso coincide. <a href="#/asistente?q=' + encodeURIComponent(qs) + '">Preguntar al asistente</a></p></div>');
      const inp = el.querySelector('#dq'); inp.addEventListener('input', () => { const v = inp.value; draw(v); const n2 = el.querySelector('#dq'); n2.focus(); n2.setSelectionRange(v.length, v.length); });
    }
    el.addEventListener('click', (e) => { const t = e.target.closest('[data-tree]'); if (t) location.hash = '#/diagnostico/' + t.dataset.tree; });
    draw(q);
  };
  W.diagnostico = function (el, id) {
    const T = (H.diagTrees || []).find((t) => t.id === id); if (!T) { el.innerHTML = '<p>Caso no encontrado. <a href="#/diagnostico">Volver</a></p>'; return; }
    const nodes = Object.assign({ __seg: SEGURIDAD, __stop: STOP }, T.nodos);
    let hist = [{ n: '__seg', a: null }];
    function draw() {
      const cur = hist[hist.length - 1], node = nodes[cur.n] || { tipo: 'escalar', txt: 'Rama no definida. Consulte al técnico autorizado.' };
      const trail = hist.filter((h) => h.a).map((h) => '<span>' + esc(h.a) + '</span>').join('');
      let body;
      if (node.q) {
        body = '<p class="wiz-q">' + tb(node.q) + '</p>' + (node.ayuda ? '<p class="small muted">' + ic('info', 'sm') + ' ' + tb(node.ayuda) + '</p>' : '') + '<div class="wiz-opts">' + node.op.map((o, j) => '<button class="wiz-opt" data-op="' + j + '">' + esc(o.t) + ic('chevR', 'sm') + '</button>').join('') + '</div>';
      } else {
        const map = { stop: ['stop', 'danger', 'PELIGRO', 'alert', 'Detenga el uso'], escalar: ['escalate', 'warning', 'ESCALAR', 'user', 'Requiere técnico autorizado o soporte oficial'], ok: ['ok', 'tip', 'RESULTADO', 'check', 'Posible solución'], accion: ['', 'notice', 'ACCIÓN', 'wrench', 'Acción recomendada'] }[node.tipo] || ['', 'notice', 'ACCIÓN', 'wrench', 'Acción recomendada'];
        body = '<div class="wiz-result ' + map[0] + '"><div class="callout ' + map[1] + '" style="background:transparent;border:0;padding:0;margin:0"><div class="ico">' + ic(map[3], 'sm') + '</div><div><b class="sig">' + map[2] + '</b><h3 style="margin:4px 0">' + map[4] + '</h3><p>' + tb(node.txt) + '</p>' +
          (node.causas && node.causas.length ? '<p class="small"><b>Causas posibles:</b></p>' + list(node.causas) : '') + '</div></div></div>' +
          '<div class="row" style="margin-top:12px">' + guideLinks([node.guia]) + (node.ref ? (node.ref.indexOf('#') === 0 ? '<a class="btn sm ghost" href="' + esc(node.ref) + '">' + ic('book', 'sm') + 'Ver capítulo</a>' : '<span class="small muted">Fuente: ' + extLink(node.ref) + '</span>') : '') + '</div>' +
          (node.go ? '<div class="wiz-opts"><button class="wiz-opt" data-go="' + node.go + '">Hecho, continuar' + ic('chevR', 'sm') + '</button></div>' : '');
      }
      el.innerHTML = '<div class="wizard' + (H.refPhoto(T.foto) ? ' has-img' : '') + '">' + (H.refPhoto(T.foto) ? '<div class="wiz-img" data-gallery>' + H.photoSlot(T.foto, { compact: true }) + '</div>' : '') + '<div class="row" style="justify-content:space-between;margin-bottom:10px"><span class="small muted">' + ic('pulse', 'sm') + ' ' + esc(T.titulo) + '</span><span class="small muted">Paso ' + hist.length + '</span></div>' +
        (trail ? '<div class="wiz-trail" aria-label="Respuestas anteriores">' + trail + '</div>' : '') + body +
        '<div class="row" style="margin-top:22px"><button class="btn sm" data-back ' + (hist.length < 2 ? 'disabled' : '') + '>' + ic('arrowL', 'sm') + 'Paso anterior</button><button class="btn sm ghost" data-restart>' + ic('refresh', 'sm') + 'Reiniciar</button><a class="btn sm ghost" href="#/diagnostico">Otros problemas</a></div>' +
        (T.fuentes && T.fuentes.length ? '<p class="small muted" style="margin-top:14px">Fuentes: ' + T.fuentes.map((u) => extLink(u)).join(' · ') + '</p>' : '') + '</div>';
    }
    el.addEventListener('click', (e) => {
      const cur = hist[hist.length - 1], node = nodes[cur.n];
      const o = e.target.closest('[data-op]'); if (o) { const op = node.op[+o.dataset.op]; hist.push({ n: op.go, a: op.t }); draw(); return; }
      const g = e.target.closest('[data-go]'); if (g) { hist.push({ n: g.dataset.go, a: 'Acción realizada' }); draw(); return; }
      if (e.target.closest('[data-back]') && hist.length > 1) { hist.pop(); draw(); return; }
      if (e.target.closest('[data-restart]')) { hist = [{ n: '__seg', a: null }]; draw(); }
    });
    draw();
  };

  /* ================= Biblioteca de mensajes de error ================= */
  W.errores = function (el, sel) {
    const EE = H.errors || [];
    let q = '', cat = '';
    const cats = Array.from(new Set(EE.map((e) => e.cat).filter(Boolean)));
    function draw() {
      const n = H.norm(q);
      const lst = EE.filter((e) => (!cat || e.cat === cat) && (!n || H.norm([e.codigo, e.en, e.es, e.comp, e.cat, e.sint, e.significado].join(' ')).indexOf(n) >= 0));
      el.innerHTML = '<div class="filters"><div class="chip-row"><button class="chip" data-cat="" aria-pressed="' + !cat + '">Todas (' + EE.length + ')</button>' + cats.map((c) => '<button class="chip" data-cat="' + esc(c) + '" aria-pressed="' + (cat === c) + '">' + esc(c) + '</button>').join('') + '</div>' +
        '<label class="field-inline">' + ic('search', 'sm') + '<input type="search" id="eq" placeholder="Código, texto en inglés o español, componente…" value="' + esc(q) + '" aria-label="Buscar mensaje de error"></label></div>' +
        '<div class="err-list">' + lst.map((e) => '<button class="card link err-card' + (H.refPhoto(e.foto) ? ' has-img' : '') + '" data-err="' + e.id + '">' + (H.refPhoto(e.foto) ? '<span class="err-thumb">' + H.thumbImg(e.foto, '') + '</span>' : '') + '<div class="row" style="justify-content:space-between"><span class="badge">' + esc(e.comp || '') + '</span>' + (e.codigo ? '<span class="badge outline mono">' + esc(e.codigo) + '</span>' : '') + '</div><b class="mono err-en">«' + esc(e.en) + '»</b><span>' + esc(e.es) + '</span></button>').join('') + '</div>' +
        (lst.length ? '' : '<div class="empty-state">' + ic('search') + '<p>Ningún mensaje coincide. Si el mensaje no figura aquí, anótelo literalmente y consulte la página oficial de mensajes de error de la Form 4 o al soporte.</p></div>');
      const i = el.querySelector('#eq'); i.addEventListener('input', () => { q = i.value; draw(); const j = el.querySelector('#eq'); j.focus(); j.setSelectionRange(q.length, q.length); });
    }
    function open(id) {
      const e = EE.find((x) => x.id === id); if (!e) return;
      H.modal({
        title: e.es, size: 'lg',
        body: '<p class="mono err-en big">«' + esc(e.en) + '»</p><div class="row" style="margin-bottom:10px">' + (e.codigo ? '<span class="badge outline mono">' + esc(e.codigo) + '</span>' : '') + '<span class="badge">' + esc(e.comp || '') + '</span><span class="badge">' + esc(e.cat || '') + '</span><span class="tg tag-of">OFICIAL FORMLABS</span></div>' +
          (e.foto ? H.photoSlot(e.foto, { compact: true }) : '') +
          '<dl class="kv"><div><dt>Significado</dt><dd>' + tb(e.significado || '—') + '</dd></div><div><dt>Síntoma</dt><dd>' + tb(e.sint || '—') + '</dd></div></dl>' +
          '<h4>Posibles causas</h4>' + list(e.causas) + '<h4>Comprobaciones iniciales</h4>' + list(e.comprobaciones) + '<h4>Procedimiento oficial</h4>' + list(e.procedimiento) +
          W.callout({ nivel: 'ADVERTENCIA', txt: 'Cuándo contactar al soporte: ' + (e.soporte || 'si el mensaje persiste después de las comprobaciones iniciales.') }) +
          '<p class="small muted">Referencia: ' + extLink(e.ref) + '</p>'
      });
    }
    el.addEventListener('click', (e) => {
      const c = e.target.closest('[data-cat]'); if (c) { cat = c.dataset.cat; draw(); return; }
      const x = e.target.closest('[data-err]'); if (x) open(x.dataset.err);
    });
    draw(); if (sel) open(sel);
  };

  /* ================= Herramientas, consumibles y repuestos ================= */
  W.herramientas = function (el, sel) {
    const TT = H.tools || [];
    let cat = '';
    const cats = Array.from(new Set(TT.map((t) => t.cat).filter(Boolean)));
    function draw() {
      const lst = TT.filter((t) => !cat || t.cat === cat);
      el.innerHTML = '<div class="chip-row" style="margin-bottom:14px"><button class="chip" data-cat="" aria-pressed="' + !cat + '">Todos (' + TT.length + ')</button>' + cats.map((c) => '<button class="chip" data-cat="' + esc(c) + '" aria-pressed="' + (cat === c) + '">' + esc(c) + ' (' + TT.filter((t) => t.cat === c).length + ')</button>').join('') + '</div>' +
        '<div class="icards">' + lst.map((t) => '<button class="icard" data-tool="' + t.id + '"><span class="icard-img">' + (H.refPhoto(t.foto) ? H.thumbImg(t.foto, '') : '<span class="icard-ico">' + ic(t.cat === 'EPP' ? 'shield' : t.cat === 'Repuesto' ? 'package' : 'wrench', 'lg') + '</span>') +
          '<span class="icard-tag' + (/t[ée]cnico/i.test(t.autorizacion || '') ? ' red' : '') + '">' + esc(t.cat) + '</span></span><span class="icard-body"><b>' + esc(t.nombre) + '</b><span>' + esc(H.stripTags(t.funcion || '')).slice(0, 110) + '</span></span></button>').join('') + '</div>' +
        W.callout({ nivel: 'NOTA', txt: 'La galería describe herramientas y repuestos documentados por Formlabs. No implica que estén disponibles en la institución: verifique el inventario real en «Datos por verificar». [verificar]' });
    }
    function open(id) {
      const t = TT.find((x) => x.id === id); if (!t) return;
      H.modal({
        title: t.nombre, size: 'lg',
        body: '<div class="grid c2" style="align-items:start">' + H.photoSlot(t.foto) + '<div><p class="small muted">' + esc(t.en || '') + '</p><div class="row" style="margin-bottom:8px"><span class="badge">' + esc(t.cat) + '</span><span class="tg ' + (/t[ée]cnico/i.test(t.autorizacion || '') ? 'tag-tec' : 'tag-acp') + '">' + esc(t.autorizacion || '') + '</span></div>' +
          '<dl><dt>Función</dt><dd>' + tb(t.funcion || '—') + '</dd><dt>Compatibilidad</dt><dd>' + tb(t.compat || '—') + '</dd><dt>Cuándo utilizarla</dt><dd>' + tb(t.cuando || '—') + '</dd><dt>Precauciones</dt><dd>' + tb(t.precauciones || '—') + '</dd></dl>' +
          '<p class="small muted">Fuente: ' + extLink(t.fuente) + '</p></div></div>'
      });
    }
    el.addEventListener('click', (e) => {
      const c = e.target.closest('[data-cat]'); if (c) { cat = c.dataset.cat; draw(); return; }
      const t = e.target.closest('[data-tool]'); if (t) open(t.dataset.tool);
    });
    draw(); if (sel) open(sel);
  };

  /* ================= Datos por verificar ================= */
  W.verificar = function (el) {
    const VV = H.verify || [];
    const TAGC = { 'POR VERIFICAR': 'tag-ver', 'TÉCNICO AUTORIZADO': 'tag-tec', 'RECOMENDACIÓN ACP PROPUESTA': 'tag-acp', 'OPCIONAL': 'tag-opt', 'OFICIAL FORMLABS': 'tag-of', 'DOCUMENTACIÓN SDS': 'tag-sds', 'DOCUMENTACIÓN TDS': 'tag-tds' };
    function draw() {
      const st = H.store.get('verif', {}); const n = VV.filter((v) => st[v.id] && st[v.id].ok).length;
      const cats = Array.from(new Set(VV.map((v) => v.cat)));
      el.innerHTML = '<div class="card flat" style="margin-bottom:14px"><div class="row" style="justify-content:space-between"><div class="stat"><b>' + n + ' / ' + VV.length + '</b><span>datos verificados en este navegador</span></div><div class="row"><button class="btn sm" data-csv>' + ic('download', 'sm') + 'Exportar CSV</button><button class="btn sm ghost" onclick="window.print()">' + ic('printer', 'sm') + 'Imprimir</button></div></div><div class="meter" style="margin-top:10px"><i style="width:' + (VV.length ? n / VV.length * 100 : 0) + '%"></i></div></div>' +
        W.callout({ nivel: 'AVISO', txt: 'No anote aquí contraseñas, direcciones IP, nombres de redes internas ni números de serie: este registro se guarda sin cifrar en el navegador. Para el número de serie indique solo «registrado en el inventario institucional».' }) +
        cats.map((c) => '<h2 style="margin-top:24px">' + esc(c) + '</h2><div class="table-wrap"><table class="t"><thead><tr><th>✓</th><th>ID</th><th>Dato</th><th>Referencia de las fuentes</th><th>Cómo verificar</th><th style="min-width:200px">Valor observado / observaciones</th></tr></thead><tbody>' +
          VV.filter((v) => v.cat === c).map((v) => { const s = st[v.id] || {}; return '<tr class="' + (s.ok ? 'is-done' : '') + '"><td><input type="checkbox" data-ok="' + v.id + '" ' + (s.ok ? 'checked' : '') + ' aria-label="Verificado ' + v.id + '"></td><td class="mono">' + v.id + '</td><td><b>' + esc(v.dato) + '</b><br><span class="tg ' + (TAGC[v.tag] || 'tag-ver') + '">' + esc(v.tag || 'POR VERIFICAR') + '</span> <span class="small muted">Cap. ' + esc(v.caps) + '</span></td><td class="small">' + tb(v.ref) + '</td><td class="small">' + tb(v.como) + '</td><td><textarea class="input" rows="2" data-val="' + v.id + '" placeholder="Anotar valor u observación">' + esc(s.v || '') + '</textarea>' + (s.ok && s.fecha ? '<span class="small muted">Verificado el ' + esc(s.fecha) + '</span>' : '') + '</td></tr>'; }).join('') + '</tbody></table></div>').join('');
    }
    el.addEventListener('change', (e) => {
      const st = H.store.get('verif', {});
      const id = e.target.dataset.ok || e.target.dataset.val; if (!id) return;
      st[id] = st[id] || {};
      if (e.target.dataset.ok) { st[id].ok = e.target.checked; st[id].fecha = H.today(); } else st[id].v = e.target.value;
      H.store.set('verif', st); if (e.target.dataset.ok) draw();
    });
    el.addEventListener('click', (e) => {
      if (e.target.closest('[data-csv]')) { const st = H.store.get('verif', {}); H.download('datos_verificados_Form4_' + H.today() + '.csv', H.toCSV([['ID', 'Categoría', 'Dato', 'Etiqueta', 'Referencia', 'Valor observado', 'Verificado', 'Fecha']].concat(VV.map((v) => { const s = st[v.id] || {}; return [v.id, v.cat, v.dato, v.tag, H.stripTags(v.ref), s.v || '', s.ok ? 'Sí' : 'No', s.fecha || '']; }))), 'text/csv'); }
    });
    draw();
  };

  /* ================= Fotografías del manual ================= */
  W.fotos = function (el, init) {
    const PP = H.photos || [];
    const f = Object.assign({ d: '', st: '', q: '' }, init || {});
    const folders = Array.from(new Set(PP.filter((p) => !p.pend).map((p) => p.d.split('/')[0]))).sort();
    function draw() {
      const rev = H.store.get('fotosTomadas', {});
      const of = PP.filter((p) => !p.pend), pe = PP.filter((p) => p.pend);
      const lst = PP.filter((p) => (!f.d || (f.d === '__pend' ? p.pend : !p.pend && p.d.split('/')[0] === f.d)) && (!f.st || (f.st === 'rev' ? !!rev[p.c] : !rev[p.c])) &&
        (!f.q || H.norm(p.c + ' ' + p.t + ' ' + (p.comp || '') + ' ' + (p.f || '')).indexOf(H.norm(f.q)) >= 0));
      const shown = lst.slice(0, 300);
      el.innerHTML =
        '<div class="grid c4" style="margin-bottom:14px">' +
        '<div class="card flat"><div class="stat"><b>' + PP.length + '</b><span>entradas en la lista maestra</span></div></div>' +
        '<div class="card flat"><div class="stat"><b>' + of.length + '</b><span>imágenes oficiales de Formlabs</span></div></div>' +
        '<div class="card flat"><div class="stat"><b>' + pe.length + '</b><span>fotografías pendientes del equipo institucional</span></div></div>' +
        '<div class="card flat"><div class="stat"><b>' + PP.filter((p) => rev[p.c]).length + '</b><span>revisadas o tomadas</span></div></div></div>' +
        '<div class="card flat no-print" style="margin-bottom:12px"><div class="form-grid">' +
        '<label class="field">Buscar<input class="input" data-f="q" type="search" value="' + esc(f.q) + '" placeholder="Código, título o contenido"></label>' +
        '<label class="field">Carpeta<select class="input" data-f="d"><option value="">Todas</option><option value="__pend"' + (f.d === '__pend' ? ' selected' : '') + '>Fotografías pendientes</option>' + folders.map((c) => '<option value="' + c + '"' + (f.d === c ? ' selected' : '') + '>' + c + '</option>').join('') + '</select></label>' +
        '<label class="field">Estado<select class="input" data-f="st"><option value="">Todas</option><option value="norev"' + (f.st === 'norev' ? ' selected' : '') + '>Sin revisar</option><option value="rev"' + (f.st === 'rev' ? ' selected' : '') + '>Revisadas</option></select></label></div>' +
        '<div class="row" style="margin-top:12px"><button class="btn sm" data-csv>' + ic('download', 'sm') + 'Exportar lista CSV</button><span class="small muted">Mostrando ' + shown.length + ' de ' + lst.length + '</span></div></div>' +
        '<div class="table-wrap"><table class="t"><thead><tr><th>✓</th><th>Imagen</th><th>Código</th><th>Contenido</th><th>Origen</th></tr></thead><tbody>' +
        shown.map((p) => '<tr class="' + (rev[p.c] ? 'is-done' : '') + '"><td><input type="checkbox" data-take="' + p.c + '" ' + (rev[p.c] ? 'checked' : '') + ' aria-label="Marcar ' + p.c + '"></td>' +
          '<td>' + (p.pend ? '<span class="badge amber">Pendiente</span>' : '<img class="thumb" src="' + esc(H.photoThumb(p)) + '" alt="" loading="lazy" data-photo="' + p.c + '">') + '</td>' +
          '<td><button class="linkish mono" data-photo="' + p.c + '">' + p.c + '</button>' + (p.pend ? '' : '<br><span class="mono fname small">' + esc(p.d) + '/' + esc(p.f) + '</span>') + '</td><td>' + esc(p.t) + (p.comp && p.comp !== p.t ? '<br><span class="small muted">' + esc(p.comp) + '</span>' : '') + '</td>' +
          '<td class="small">' + (p.pend ? 'Equipo institucional' : esc(p.origen || 'Formlabs')) + '</td></tr>').join('') + '</tbody></table></div>';
    }
    el.addEventListener('input', (e) => { const k = e.target.dataset.f; if (k === 'q') { f.q = e.target.value; draw(); const i = el.querySelector('[data-f=q]'); i.focus(); i.setSelectionRange(f.q.length, f.q.length); } });
    el.addEventListener('change', (e) => { const k = e.target.dataset.f; if (k && k !== 'q') { f[k] = e.target.value; draw(); } if (e.target.dataset.take) { H.setTaken(e.target.dataset.take, e.target.checked); draw(); } });
    el.addEventListener('click', (e) => {
      if (e.target.closest('[data-csv]')) { const t = H.store.get('fotosTomadas', {}); H.download('lista_imagenes_Form4_' + H.today() + '.csv', H.toCSV([['Código', 'Tipo', 'Carpeta', 'Archivo', 'Título', 'Origen', 'Página de origen', 'Pendiente', 'Revisada', 'Fecha']].concat(PP.map((p) => [p.c, H.TIPOS[p.tipo] || '', p.d || '', p.f || '', p.t, p.pend ? 'Equipo institucional' : p.origen || '', p.pag || '', p.pend ? 'Sí' : 'No', t[p.c] ? 'Sí' : 'No', t[p.c] || '']))), 'text/csv'); }
    });
    draw();
  };

  /* ================= Flujo de trabajo completo ================= */
  H.FLUJO = [
    { t: 'Diseño 3D', d: 'Modelo CAD exportado (STL, OBJ, 3MF o STEP) con espesores y detalles adecuados para impresión en resina.', cap: 14, sec: '14', icon: 'target' },
    { t: 'PreForm', d: 'Material, altura de capa, orientación, soportes, revisión y envío del trabajo.', cap: 14, icon: 'monitor' },
    { t: 'Form 4', d: 'Cartucho, tanque, mezclador y plataforma listos; impresión supervisada.', cap: 15, icon: 'printer3d' },
    { t: 'Lavado', d: 'Form Wash o lavado manual con el solvente y el tiempo oficiales del material.', cap: 17, icon: 'wash' },
    { t: 'Secado', d: 'Secado completo al aire antes del poscurado, sin fuentes de calor domésticas.', cap: 18, icon: 'wind' },
    { t: 'Curado', d: 'Form Cure con el tiempo y la temperatura oficiales del material.', cap: 19, icon: 'sun' },
    { t: 'Acabado final', d: 'Retiro de soportes, lijado, inspección y registro en la bitácora.', cap: 20, icon: 'tool' }
  ];
  W.flujo = function (el, compact) {
    el.innerHTML = '<ol class="flow' + (compact ? ' compact' : '') + '">' + H.FLUJO.map((s, k) => '<li><a href="#/cap/' + s.cap + '" class="flow-step"><span class="flow-n">' + (k + 1) + '</span><span class="flow-ico">' + ic(s.icon) + '</span><b>' + esc(s.t) + '</b>' + (compact ? '' : '<span class="small">' + esc(s.d) + '</span>') + '<span class="flow-cap">Cap. ' + s.cap + '</span></a></li>').join('') + '</ol>';
  };

  /* ================= Diagramas educativos de la tecnología LFD (ilustraciones propias) ================= */
  W.lfd = function (el) {
    const svg1 = '<svg viewBox="0 0 640 380" class="diagram" role="img" aria-labelledby="lfd1t"><title id="lfd1t">Corte esquemático del motor de impresión Low Force Display</title>' +
      '<defs><linearGradient id="g1" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#FFB42A" stop-opacity=".55"/><stop offset="1" stop-color="#FFB42A" stop-opacity="0"/></linearGradient></defs>' +
      '<rect x="0" y="0" width="640" height="380" rx="14" class="d-bg"/>' +
      '<rect x="200" y="30" width="240" height="26" rx="4" class="d-plat"/><rect x="306" y="10" width="28" height="22" class="d-plat"/><text x="452" y="48" class="d-l">Plataforma de impresión</text>' +
      '<path d="M262 56h116v54l-14 22h-88l-14-22Z" class="d-part"/><text x="452" y="96" class="d-l">Pieza (crece hacia abajo, capa a capa)</text>' +
      '<path d="M120 132h400v86H120Z" class="d-resin"/><text x="530" y="170" class="d-l">Resina líquida en el tanque</text>' +
      '<path d="M120 218h400" class="d-film"/><text x="530" y="214" class="d-l">Película flexible del tanque</text>' +
      '<rect x="120" y="232" width="400" height="10" class="d-rt"/><text x="530" y="242" class="d-l">Release Texture</text>' +
      '<rect x="120" y="252" width="400" height="18" rx="2" class="d-lpu"/><text x="530" y="266" class="d-l">LPU (pantalla LCD)</text>' +
      '<rect x="120" y="296" width="400" height="34" rx="4" class="d-blu"/><text x="530" y="318" class="d-l">Unidad de retroiluminación</text>' +
      '<path d="M150 296 L176 242 M230 296 L256 242 M310 296 L320 242 M390 296 L384 242 M470 296 L464 242" class="d-ray"/>' +
      '<rect x="270" y="216" width="100" height="16" fill="url(#g1)"/><text x="16" y="364" class="d-s">Ilustración educativa propia basada en la documentación oficial de Formlabs. No está a escala.</text></svg>';
    const steps = [['1', 'Exposición', 'La retroiluminación emite luz y la LPU deja pasar solo la forma de la capa: toda la capa se cura de una vez.'], ['2', 'Despegue de baja fuerza', 'La plataforma sube; la película flexible se separa gradualmente de la capa recién curada (por eso «Low Force»). El Release Texture facilita esa separación.'], ['3', 'Mezcla y recarga', 'El mezclador recorre el tanque para homogeneizar la resina y retirar restos; el cartucho repone resina según la necesidad.'], ['4', 'Siguiente capa', 'La plataforma baja a la altura de la siguiente capa y el ciclo se repite hasta terminar la pieza.']];
    el.innerHTML = '<div class="grid c2" style="align-items:center">' + svg1 + '<ol class="lfd-steps">' + steps.map((s) => '<li><span class="flow-n">' + s[0] + '</span><div><b>' + s[1] + '</b><p class="small">' + s[2] + '</p></div></li>').join('') + '</ol></div>' +
      '<p class="small muted" style="margin-top:8px">' + ic('info', 'sm') + ' Diagrama simplificado. Para la descripción oficial completa, vea los videos «Cómo funcionan la Form 4 y la Form 4L» y «Dentro de la Form 4» en la videoteca. <span class="tg tag-of">BASADO EN DOCUMENTACIÓN OFICIAL</span></p>';
  };
})();
