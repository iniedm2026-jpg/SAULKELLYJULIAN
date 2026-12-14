/* =====================================================================
   Biblioteca: vídeos, glosario, referencias técnicas, catálogo de
   accesorios y repuestos, y kit de mantenimiento del laboratorio.
   ===================================================================== */
(function () {
  'use strict';
  const H = window.F3P;
  const { esc, $, $$, norm } = H;
  const ic = H.icon;
  const online = /^https?:$/.test(location.protocol);

  /* ---------- Vídeos ---------- */
  H.videoCard = function (v) {
    const thumb = v.thumb ? H.IMG_ROOT + v.thumb.replace(/^03_Recursos_Visuales\//, '') : '';
    return '<article class="vcard" id="v-' + esc(v.id) + '"><a class="vthumb" href="' + esc(v.url) + '" target="_blank" rel="noopener" title="Abrir en YouTube (requiere internet)">' +
      (thumb ? '<img src="' + esc(thumb) + '" alt="" loading="lazy">' : '') + '<span class="play">' + ic('play') + '</span>' + (v.dur ? '<span class="dur">' + esc(v.dur) + '</span>' : '') + '</a>' +
      '<div class="vc-body"><b>' + esc(v.t) + '</b><span class="small muted">' + esc(v.canal || '') + (v.modelo ? ' · ' + esc(v.modelo) : '') + '</span><p class="small">' + esc(v.tema || '') + '</p>' +
      '<div class="vc-caps">' + (v.caps || []).map((n) => '<a class="badge blue" href="#/cap/' + n + '">Cap. ' + n + '</a>').join('') + '</div>' +
      '<div class="row">' + (online && v.yt ? '<button class="btn sm" data-embed="' + esc(v.yt) + '">' + ic('play', 'sm') + ' Ver aquí</button>' : '') +
      '<a class="btn sm" href="' + esc(v.url) + '" target="_blank" rel="noopener">' + ic('link', 'sm') + ' YouTube</a><button class="btn sm ghost" data-qr="' + esc(v.url) + '" data-qrt="' + esc(v.t) + '" aria-label="Código QR">' + ic('qr', 'sm') + '</button></div></div></article>';
  };
  document.addEventListener('click', (e) => {
    const q = e.target.closest('[data-qr]'); if (q) { H.qrModal(q.dataset.qr, q.dataset.qrt); return; }
    const em = e.target.closest('[data-embed]');
    if (em) H.modal({ title: 'Vídeo', size: 'lg', body: '<div class="video-frame"><iframe src="https://www.youtube-nocookie.com/embed/' + esc(em.dataset.embed) + '?rel=0" title="Vídeo de YouTube" allow="accelerometer; encrypted-media; picture-in-picture" allowfullscreen></iframe></div><p class="small muted">Reproducción desde YouTube; requiere conexión a internet.</p>' });
  });
  H.registerModule('biblioteca-videos', {
    t: 'Biblioteca de vídeos', icon: 'video', href: '#/videos',
    render(el, o) {
      const vids = H.videos || [];
      const caps = Array.from(new Set(vids.reduce((a, v) => a.concat(v.caps || []), []))).sort((a, b) => a - b);
      el.innerHTML = '<div class="row filters"><input class="input" type="search" placeholder="Buscar vídeo…" aria-label="Buscar vídeo" style="max-width:320px"><select class="input" style="max-width:280px" aria-label="Filtrar por capítulo"><option value="">Todos los capítulos</option>' +
        caps.map((n) => '<option value="' + n + '">Capítulo ' + n + (H.chapterByNum[n] ? ' · ' + esc(H.chapterByNum[n].titulo) : '') + '</option>').join('') + '</select><span class="muted small cnt"></span></div><div class="vgrid"></div>' +
        '<p class="small muted">Los vídeos se reproducen desde YouTube y requieren internet. Las miniaturas están guardadas en el manual. ' + (online ? '' : 'Abierto como archivo local: use «YouTube» o el código QR para verlos.') + '</p>';
      const [inp, sel] = [$('input', el), $('select', el)];
      const draw = () => {
        const q = norm(inp.value.trim()), c = +sel.value;
        const list = vids.filter((v) => (!c || (v.caps || []).indexOf(c) >= 0) && (!q || norm(v.t + ' ' + v.tema + ' ' + v.orig).indexOf(q) >= 0));
        $('.vgrid', el).innerHTML = list.map(H.videoCard).join('') || '<p class="muted">Sin vídeos para ese filtro.</p>';
        $('.cnt', el).textContent = list.length + ' vídeos';
      };
      inp.addEventListener('input', draw); sel.addEventListener('change', draw); draw();
      if (o.v) setTimeout(() => { const x = document.getElementById('v-' + o.v); if (x) { x.scrollIntoView({ block: 'center' }); x.classList.add('flash'); } }, 80);
    }
  });
  H.toolPage(/^\/videos$/, 'biblioteca-videos', 'video', 'Capítulo 39', 'Biblioteca de vídeos', 'Vídeos oficiales de Formlabs y de distribuidores reconocidos, verificados el ' + H.fmtDate((H.videos && H.videos[0] && H.videos[0].verificado) || '') + ', con el capítulo relacionado.');

  /* ---------- Glosario ---------- */
  H.registerModule('glosario', {
    t: 'Glosario técnico', icon: 'book-open', href: '#/glosario',
    render(el, o) {
      const g = (H.glossary || []).slice().sort((a, b) => a.t.localeCompare(b.t, 'es'));
      el.innerHTML = '<input class="input" type="search" placeholder="Buscar término…" aria-label="Buscar término" style="max-width:360px;margin-bottom:12px" value="' + esc(o.t || '') + '"><dl class="gloss"></dl>';
      const inp = $('input', el);
      const draw = () => { const q = norm(inp.value.trim()); $('.gloss', el).innerHTML = g.filter((x) => !q || norm(x.t + ' ' + x.en + ' ' + x.def).indexOf(q) >= 0).map((x) => '<div class="gl-item"><dt>' + esc(x.t) + (x.en && x.en !== x.t ? ' <span class="muted small">(' + esc(x.en) + ')</span>' : '') + '</dt><dd>' + esc(x.def) + (x.cap ? ' <a class="small" href="#/cap/' + parseInt(x.cap, 10) + '">Cap. ' + parseInt(x.cap, 10) + '</a>' : '') + '</dd></div>').join('') || '<p class="muted">Sin coincidencias.</p>'; };
      inp.addEventListener('input', draw); draw();
    }
  });
  H.toolPage(/^\/glosario$/, 'glosario', 'book-open', 'Capítulo 40', 'Glosario técnico', 'Términos de impresión 3D por resina, de la Form 3+ y de PreForm explicados con palabras sencillas.', false);

  /* ---------- Referencias ---------- */
  const TIPOS_REF = { manual: 'Manuales', soporte: 'Artículos de soporte', producto: 'Páginas de producto', sds: 'Fichas de datos de seguridad (SDS/FDS)', tds: 'Fichas técnicas (TDS)', video: 'Vídeos', tienda: 'Tienda y precios', otro: 'Otras fuentes' };
  H.registerModule('referencias', {
    t: 'Referencias técnicas', icon: 'link', href: '#/referencias',
    render(el, o) {
      const r = H.refs || [];
      el.innerHTML = '<div class="row filters"><input class="input" type="search" placeholder="Buscar referencia…" aria-label="Buscar referencia" style="max-width:340px">' + H.chips([['', 'Todas']].concat(Object.keys(TIPOS_REF).filter((k) => r.some((x) => x.tipo === k)).map((k) => [k, TIPOS_REF[k]])), '', 'data-rt') + '</div><div class="refs"></div>';
      let tipo = '';
      const draw = () => {
        const q = norm($('input', el).value.trim());
        const list = r.filter((x) => (!tipo || x.tipo === tipo) && (!q || norm(x.titulo + ' ' + x.autor + ' ' + x.descripcion + ' ' + x.url).indexOf(q) >= 0));
        const groups = {}; list.forEach((x) => { (groups[x.tipo || 'otro'] = groups[x.tipo || 'otro'] || []).push(x); });
        $('.refs', el).innerHTML = Object.keys(TIPOS_REF).filter((k) => groups[k]).map((k) => '<h3>' + esc(TIPOS_REF[k]) + ' <span class="badge">' + groups[k].length + '</span></h3><ol class="ref-list">' +
          groups[k].map((x) => '<li id="ref-' + esc(x.id) + '"><b>' + esc(x.titulo) + '</b> — ' + esc(x.autor || '') + '. ' + esc(x.descripcion || '') + '<br><a class="ext mono small" href="' + esc(x.url) + '" target="_blank" rel="noopener">' + esc(x.url) + '</a> <span class="small muted">· Consultado: ' + H.fmtDate(x.fecha) + (x.caps && x.caps.length ? ' · Cap. ' + x.caps.join(', ') : '') + '</span></li>').join('') + '</ol>').join('') || '<p class="muted">Sin coincidencias.</p>';
      };
      el.addEventListener('click', (e) => { const b = e.target.closest('[data-rt]'); if (b) { tipo = b.dataset.rt; $$('[data-rt]', el).forEach((x) => x.setAttribute('aria-pressed', x === b)); draw(); } });
      $('input', el).addEventListener('input', draw); draw();
      if (o.r) setTimeout(() => { const x = document.getElementById('ref-' + o.r); if (x) { x.scrollIntoView({ block: 'center' }); x.classList.add('flash'); } }, 80);
    }
  });
  H.toolPage(/^\/referencias$/, 'referencias', 'link', 'Capítulo 41', 'Referencias técnicas', 'Fuentes consultadas para elaborar el manual: título, autor o fabricante, descripción, dirección y fecha de consulta.', false);

  /* ---------- Catálogo de accesorios y repuestos ---------- */
  const CLASES = { esencial: 'Esenciales', recomendado: 'Recomendados', consumible: 'Consumibles', repuesto: 'Repuestos de emergencia', mejora: 'Mejoras opcionales', especializado: 'Accesorios especializados' };
  H.CLASES_ACC = CLASES;
  H.priceHTML = (p) => p && p.valor != null ? '<b>' + esc(p.moneda === 'USD' ? 'US$ ' : (p.moneda || '') + ' ') + esc(Number(p.valor).toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })) + '</b> <span class="small muted">consultado ' + H.fmtDate(p.fecha) + (p.url ? ' · ' + H.srcLink(p.url, 'fuente') : '') + '</span>' : '<span class="muted">Precio no publicado; solicitar cotización</span>';
  function accDetail(a) {
    const img = a.img && H.P(a.img) ? H.figure(a.img, { noCaption: true }) : '';
    H.modal({
      title: a.nombre, size: 'lg', body: '<div class="grid c2" style="align-items:start">' + (img || '<div class="card flat center">' + ic('box', 'xl') + '</div>') + '<div>' +
        '<div class="row">' + (a.clase ? '<span class="badge blue">' + esc(CLASES[a.clase] || a.clase) + '</span>' : '') + (a.original === false ? '<span class="badge amber">Terceros</span>' : '<span class="badge green">Original Formlabs</span>') + (a.descontinuado ? '<span class="badge red">Descontinuado</span>' : '') + '</div>' +
        '<p style="margin-top:10px">' + H.priceHTML(a.precio) + '</p><dl class="comp-panel-dl">' +
        [['Fabricante', a.fabricante], ['Número de parte', a.pn], ['Grupo', a.grupo], ['Disponibilidad', a.disponibilidad], ['Dificultad de instalación', a.dificultad]].filter((x) => x[1]).map((x) => '<dt>' + esc(x[0]) + '</dt><dd>' + esc(x[1]) + '</dd>').join('') + '</dl></div></div>' +
        '<dl class="kv" style="margin-top:14px">' + [['Función', a.funcion], ['Beneficios', a.beneficios], ['Compatibilidad', a.compatibilidad], ['Características', a.caracteristicas], ['Instalación', a.instalacion], ['Recomendación para el laboratorio', a.recomendacion]]
          .filter((x) => x[1]).map((x) => '<div><dt>' + esc(x[0]) + '</dt><dd>' + esc(x[1]) + '</dd></div>').join('') + '</dl>' +
        '<div class="row" style="margin-top:14px">' + (a.compra_url ? '<a class="btn primary" href="' + esc(a.compra_url) + '" target="_blank" rel="noopener">' + ic('cart', 'sm') + ' Enlace de compra</a>' : '') + (a.docs_url ? '<a class="btn" href="' + esc(a.docs_url) + '" target="_blank" rel="noopener">' + ic('file', 'sm') + ' Documentación</a>' : '') + '</div>'
    });
  }
  H.registerModule('catalogo-accesorios', {
    t: 'Catálogo de accesorios y repuestos', icon: 'cart', href: '#/accesorios',
    render(el, o) {
      const acc = H.accessories || [];
      const grupos = Array.from(new Set(acc.map((a) => a.grupo).filter(Boolean)));
      el.innerHTML = '<div class="row filters"><input class="input" type="search" placeholder="Buscar producto, número de parte…" aria-label="Buscar accesorio" style="max-width:320px"><select class="input" data-f="grupo" style="max-width:240px" aria-label="Grupo"><option value="">Todos los grupos</option>' + grupos.map((g) => '<option>' + esc(g) + '</option>').join('') + '</select>' +
        '<select class="input" data-f="clase" style="max-width:240px" aria-label="Clasificación"><option value="">Todas las clasificaciones</option>' + Object.keys(CLASES).map((k) => '<option value="' + k + '">' + esc(CLASES[k]) + '</option>').join('') + '</select><span class="muted small cnt"></span></div><div class="icards acc-grid"></div>' +
        '<p class="small muted">Precios en la moneda publicada por la fuente, con fecha de consulta. Pueden variar; confirme con el distribuidor antes de comprar.</p>';
      const draw = () => {
        const q = norm($('input', el).value.trim()), g = $('[data-f=grupo]', el).value, c = $('[data-f=clase]', el).value;
        const list = acc.filter((a) => (!g || a.grupo === g) && (!c || a.clase === c) && (!q || norm([a.nombre, a.pn, a.funcion, a.compatibilidad, a.fabricante].join(' ')).indexOf(q) >= 0));
        $('.acc-grid', el).innerHTML = list.map((a) => '<button type="button" class="icard" data-acc="' + esc(a.id) + '"><span class="icard-img">' + (a.img && H.P(a.img) ? '<img src="' + esc(H.photoSrc(H.P(a.img))) + '" alt="" loading="lazy">' : '<span class="icard-ico">' + ic('box', 'lg') + '</span>') +
          (a.clase ? '<span class="icard-tag ' + (a.clase === 'esencial' ? 'green' : '') + '">' + esc(CLASES[a.clase] || a.clase) + '</span>' : '') + '</span><span class="icard-body"><b>' + esc(a.nombre) + '</b><span>' + esc(a.pn ? 'N.º de parte ' + a.pn : (a.fabricante || '')) + '</span><span>' + (a.precio && a.precio.valor != null ? H.priceHTML(a.precio).replace(/<span class="small muted">[\s\S]*<\/span>$/, '') : 'Precio no publicado') + (a.descontinuado ? ' · <b style="color:var(--red)">Descontinuado</b>' : '') + '</span></span></button>').join('') || '<p class="muted">Sin productos para ese filtro.</p>';
        $('.cnt', el).textContent = list.length + ' productos';
      };
      el.addEventListener('input', draw); el.addEventListener('change', draw);
      el.addEventListener('click', (e) => { const b = e.target.closest('[data-acc]'); if (b) accDetail(acc.find((a) => a.id === b.dataset.acc)); });
      draw();
      if (o.a) { const a = acc.find((x) => x.id === o.a); if (a) accDetail(a); }
    }
  });
  H.toolPage(/^\/accesorios$/, 'catalogo-accesorios', 'cart', 'Capítulo 33', 'Catálogo de accesorios y repuestos', 'Productos compatibles con la Form 3+, con número de parte, precio verificado (cuando se publica), disponibilidad y recomendación para el laboratorio.');

  /* ---------- Kit de mantenimiento del laboratorio ---------- */
  const GRUPOS_KIT = { seguridad: 'Seguridad', operacion: 'Operación', limpieza: 'Limpieza', repuestos: 'Repuestos' };
  H.registerModule('kit-laboratorio', {
    t: 'Kit de mantenimiento del laboratorio', icon: 'tool', href: '#/kit',
    render(el) {
      const kit = H.kit || []; const st = H.store.get('kitInv', {});
      el.innerHTML = '<div class="row filters"><button class="btn sm" data-kprint>' + ic('print', 'sm') + ' Imprimir lista de inventario</button><button class="btn sm" data-kcsv>' + ic('download', 'sm') + ' Exportar CSV</button><span class="small muted">Marque lo que el laboratorio ya tiene y anote la cantidad (se guarda en este navegador).</span></div><div class="kit-table">' +
        Object.keys(GRUPOS_KIT).map((g) => { const items = kit.filter((k) => k.grupo === g); if (!items.length) return ''; return '<h3>' + esc(GRUPOS_KIT[g]) + '</h3><div class="table-wrap"><table class="t"><thead><tr><th>Disponible</th><th>Elemento</th><th>Función y uso</th><th>Prioridad</th><th>Cantidad</th></tr></thead><tbody>' +
          items.map((k) => { const s = st[k.id] || {}; return '<tr><td><input type="checkbox" data-kid="' + esc(k.id) + '" data-kf="ok" ' + (s.ok ? 'checked' : '') + ' aria-label="Disponible"></td><td><b>' + esc(k.nombre) + '</b>' + (k.accesorio ? '<br><a class="small" href="#/accesorios?a=' + esc(k.accesorio) + '">Ver en catálogo</a>' : '') + '</td><td class="small">' + esc(k.funcion || '') + (k.frecuencia ? '<br><span class="muted">Frecuencia: ' + esc(k.frecuencia) + '</span>' : '') + (k.almacenamiento ? '<br><span class="muted">Almacenamiento: ' + esc(k.almacenamiento) + '</span>' : '') + (k.precauciones ? '<br><span class="muted">Precauciones: ' + esc(k.precauciones) + '</span>' : '') + (k.proc ? '<br><a href="' + esc(H.routeFor(k.proc) || k.proc) + '">Procedimiento relacionado</a>' : '') + '</td><td><span class="badge ' + ({ alta: 'red', media: 'amber', baja: 'gray' }[k.prioridad] || '') + '">' + esc(k.prioridad || '') + '</span></td><td><input class="input qty" data-kid="' + esc(k.id) + '" data-kf="n" value="' + esc(s.n || '') + '" aria-label="Cantidad"></td></tr>'; }).join('') + '</tbody></table></div>'; }).join('') + '</div>';
      el.addEventListener('change', (e) => { const id = e.target.dataset.kid; if (!id) return; const s = H.store.get('kitInv', {}); s[id] = s[id] || {}; s[id][e.target.dataset.kf] = e.target.type === 'checkbox' ? e.target.checked : e.target.value; H.store.set('kitInv', s); });
      el.addEventListener('click', (e) => {
        if (e.target.closest('[data-kprint]')) H.printElement($('.kit-table', el), 'Inventario del kit de mantenimiento');
        if (e.target.closest('[data-kcsv]')) { const s = H.store.get('kitInv', {}); H.download('kit_mantenimiento_form3plus.csv', H.toCSV([['Grupo', 'Elemento', 'Prioridad', 'Disponible', 'Cantidad', 'Función']].concat(kit.map((k) => [GRUPOS_KIT[k.grupo] || k.grupo, k.nombre, k.prioridad, (s[k.id] || {}).ok ? 'Sí' : 'No', (s[k.id] || {}).n || '', k.funcion]))), 'text/csv'); }
      });
    }
  });
  H.toolPage(/^\/kit$/, 'kit-laboratorio', 'tool', 'Capítulo 34', 'Kit de mantenimiento del laboratorio', 'Herramientas y consumibles que conviene tener disponibles, con su función, procedimiento relacionado y prioridad de compra.');
})();
