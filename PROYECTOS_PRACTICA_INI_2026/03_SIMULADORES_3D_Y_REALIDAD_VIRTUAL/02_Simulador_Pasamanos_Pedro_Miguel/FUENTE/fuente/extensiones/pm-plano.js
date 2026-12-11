/* Visor del plano 5184-0002-M-(0001-0014) dentro de la aplicación.
   - El PDF original, pdf.js y su worker van incrustados en el HTML (base64): funciona sin Internet ni servidor.
   - «Ver en plano» abre la hoja correcta, centra y amplía la llamada de la pieza (globo, línea guía y punto señalado),
     el rótulo de su vista de detalle o su fila de la lista de partes.
   - Los vínculos (plano/vinculos_plano.json) se extraen del texto vectorial del PDF; las coordenadas están
     normalizadas respecto a la página, por eso el resaltado sigue en su sitio con cualquier zoom o tamaño.
   - Cerrar el visor no cambia la selección, la cámara ni el estado de inspección. */
(function () {
  'use strict';
  const PM = window.PM, h = PM.h;
  const PL = (PM.plano = { abierto: false, listo: false, error: null });
  let V = null;                       // vínculos
  try { V = JSON.parse(document.getElementById('pm-plano-vinculos').textContent); } catch (e) { V = null; }
  PL.vinculos = V;

  // ------------------------------------------------------------------ carga perezosa de pdf.js y del PDF
  const b64ABytes = b64 => { const s = atob(b64); const u = new Uint8Array(s.length); for (let i = 0; i < s.length; i++) u[i] = s.charCodeAt(i); return u; };
  const recurso = id => { const el = document.getElementById(id); return el ? el.textContent.trim() : ''; };
  let cargando = null;
  // Worker de pdf.js. Abierto con doble clic (file://), Edge y Chrome no dejan que un worker cargue módulos: el de tipo
  // módulo falla sin aviso y pdf.js, que da por bueno el puerto que se le pasa, se quedaba esperando. El worker de
  // pdf.js no importa nada: quitando su «export» final y su import.meta.url (solo calcula una ruta base, dentro de un
  // try) funciona como script clásico y se inicia solo al cargarse, avisando con «ready». Se espera ese aviso; si no
  // llega, pdf.js trabaja en la página (worker «falso»).
  const workerClasico = wkTxt => new Promise(res => {
    const txt = wkTxt.replace(/export\s*\{\s*WorkerMessageHandler\s*\};?\s*$/, '').replace(/import\.meta\.url/g, 'self.location.href');
    if (/\bexport\s*\{/.test(txt.slice(-400))) return res(null);
    let w;
    try { w = new Worker(URL.createObjectURL(new Blob([txt], { type: 'text/javascript' }))); } catch (e) { return res(null); }
    const fin = ok => { clearTimeout(t); w.removeEventListener('message', alMensaje); if (!ok) w.terminate(); res(ok ? w : null); };
    const alMensaje = e => { if (e.data && e.data.action === 'ready') fin(true); };
    const t = setTimeout(() => fin(false), 20000);
    w.addEventListener('message', alMensaje);
    w.addEventListener('error', () => fin(false), { once: true });
  });
  PL.cargar = function () {
    if (cargando) return cargando;
    cargando = (async () => {
      const libTxt = new TextDecoder().decode(b64ABytes(recurso('pm-pdfjs-lib')));
      const wkTxt = new TextDecoder().decode(b64ABytes(recurso('pm-pdfjs-worker')));
      const urlLib = URL.createObjectURL(new Blob([libTxt], { type: 'text/javascript' }));
      const urlWk = URL.createObjectURL(new Blob([wkTxt], { type: 'text/javascript' }));
      const lib = await import(urlLib);
      const port = await workerClasico(wkTxt);
      PL.modoWorker = port ? 'worker' : 'página';
      if (port) lib.GlobalWorkerOptions.workerPort = port;
      else { globalThis.pdfjsWorker = await import(urlWk); lib.GlobalWorkerOptions.workerSrc = urlWk; }
      const datos = b64ABytes(recurso('pm-plano-pdf'));
      const tarea = lib.getDocument({ data: datos, isEvalSupported: false, enableXfa: false, disableFontFace: false });
      let reloj;
      const doc = await Promise.race([tarea.promise, new Promise((_, no) => { reloj = setTimeout(() => no(new Error('el lector de PDF no respondió en 120 s')), 120000); })]).finally(() => clearTimeout(reloj));
      PL.lib = lib; PL.doc = doc; PL.paginas = doc.numPages; PL.listo = true;
      PM.emit('planoListo');
      return doc;
    })().catch(e => { PL.error = e; console.error('[PM] plano', e); cargando = null; throw e; });
    return cargando;
  };

  // Precarga: unos segundos después de abrir la aplicación se carga el PDF y se prepara la lista de operaciones de dibujo
  // de cada hoja en el worker de pdf.js (lo más lento: de 3 a 5 s por hoja la primera vez). Así «Ver en plano» dibuja
  // la hoja en una fracción de segundo.
  PL.precargar = async function () {
    if (PL.precargado || PL.precargando) return PL.precargando;
    PL.precargando = (async () => {
      const doc = await PL.cargar();
      const orden = [2, 1, ...Array.from({ length: doc.numPages }, (_, i) => i + 1).filter(n => n > 2)];
      for (const n of orden) { try { const pg = await doc.getPage(n); await pg.getOperatorList(); PL.hojasPreparadas = (PL.hojasPreparadas || 0) + 1; } catch (e) { /* se preparará al dibujarla */ } }
      PL.precargado = true; PL.precargando = null;
    })().catch(e => { PL.precargando = null; console.warn('[PM] plano: precarga', e); });
    return PL.precargando;
  };
  // (en el visor Meta Quest no se precarga: allí el plano se abre poco y la memoria es más escasa)
  if (!/OculusBrowser|Quest/i.test(navigator.userAgent))
    PM.on('listo', () => setTimeout(() => { const ir = () => PL.precargar(); if (window.requestIdleCallback) requestIdleCallback(ir, { timeout: 15000 }); else ir(); }, 9000));

  // ------------------------------------------------------------------ vínculos de un nodo del catálogo
  // Si la pieza no tiene número propio en el plano se usa el del conjunto que la contiene (y se explica).
  PL.vinculoDe = function (nodoId) {
    if (!V) return null;
    const Z = PM.piezas;
    let n = Z && Z.nodo ? Z.nodo(nodoId) : null;
    const propio = V.vinculos[nodoId];
    if (propio && propio.sitios.length) return { v: propio, propio: true, nodo: n };
    for (let x = n && n.padre; x; x = x.padre) {
      const w = V.vinculos[x.id];
      if (w && w.sitios.length) return { v: w, propio: false, nodo: n, ancestro: x };
    }
    return null;
  };
  PL.tieneVinculo = id => !!PL.vinculoDe(id);
  PL.nodoSeleccionado = function () {
    const Z = PM.piezas; if (!Z || !Z.sel || Z.sel.length !== 1) return null;
    const it = Z.sel[0];
    return it.tipo === 'inst' ? Z.inst(it.id).nodo.id : it.id;
  };

  // ------------------------------------------------------------------ interfaz
  let el, lienzo, capa, svg, info, lista, titulo, selPag, estado, zoomTxt;
  const vista = { pag: 2, esc: 0.3, ox: 0, oy: 0 };       // esc: px CSS por punto PDF; ox, oy: posición de la página en px CSS
  let actual = null;                                       // {vinculo, idx}
  let tamPag = {};                                         // {n: [ancho, alto] en puntos}
  function crear() {
    if (el) return;
    lienzo = h('canvas', { class: 'pm-plano-lienzo', 'aria-hidden': 'true' });
    svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg'); svg.setAttribute('class', 'pm-plano-svg'); svg.setAttribute('aria-hidden', 'true');
    capa = h('div', { class: 'pm-plano-area', tabindex: '0', 'aria-label': 'Hoja del plano. Arrastra para desplazar y usa la rueda para ampliar.' }, lienzo, svg);
    estado = h('div', { class: 'pm-plano-estado', role: 'status' }, 'Cargando el plano…');
    capa.append(estado);
    titulo = h('div', { class: 'pm-plano-titulo' });
    selPag = h('select', { 'aria-label': 'Hoja del plano', class: 'pm-plano-sel' });
    zoomTxt = h('span', { class: 'pm-plano-zoom' }, '');
    const b = (txt, accion, fn, extra) => h('button', { type: 'button', class: 'pm-btn' + (extra ? ' ' + extra : ''), 'data-pm-plano': accion, title: txt, onclick: fn }, txt);
    const barra = h('div', { class: 'pm-plano-barra' },
      h('button', { type: 'button', class: 'pm-btn pm-primario', 'data-pm-plano': 'volver', onclick: () => PL.cerrar(), html: '‹ Volver al modelo' }),
      titulo,
      h('div', { class: 'pm-plano-ctrl' },
        b('‹', 'anterior', () => irPagina(vista.pag - 1)), selPag, b('›', 'siguiente', () => irPagina(vista.pag + 1)),
        b('−', 'alejar', () => zoomCentro(1 / 1.4)), zoomTxt, b('+', 'acercar', () => zoomCentro(1.4)),
        b('Ajustar hoja', 'ajustar', () => ajustar()), b('Ir a la pieza', 'centrar', () => actual && enfocar(actual.vinculo.sitios[actual.idx]), 'pm-plano-centrar')));
    info = h('div', { class: 'pm-plano-info' });
    lista = h('div', { class: 'pm-plano-lista', role: 'list' });
    const lado = h('aside', { class: 'pm-plano-lado' }, info, lista,
      h('p', { class: 'pm-nota pm-sutil', text: 'Plano 5184-0002-M-(0001-0014), incluido en la aplicación. Las ubicaciones se obtienen del texto del propio PDF (globos con su línea guía, rótulos de las vistas y listas de partes).' }));
    el = h('section', { class: 'pm-plano', role: 'dialog', 'aria-label': 'Plano de piezas', hidden: true }, barra, h('div', { class: 'pm-plano-cuerpo' }, lado, capa));
    el.addEventListener('keydown', e => { e.stopPropagation(); if (e.key === 'Escape') PL.cerrar(); else if (e.key === '+' || e.key === '=') zoomCentro(1.25); else if (e.key === '-') zoomCentro(0.8); });
    el.addEventListener('keyup', e => e.stopPropagation());
    document.body.append(el);
    selPag.addEventListener('change', () => irPagina(+selPag.value));
    // desplazar y ampliar
    let arr = null;
    capa.addEventListener('pointerdown', e => { if (e.button !== 0) return; arr = { x: e.clientX, y: e.clientY, ox: vista.ox, oy: vista.oy, id: e.pointerId }; capa.setPointerCapture(e.pointerId); capa.classList.add('arrastrando'); });
    capa.addEventListener('pointermove', e => { if (!arr || e.pointerId !== arr.id) return; vista.ox = arr.ox + e.clientX - arr.x; vista.oy = arr.oy + e.clientY - arr.y; vistaPrevia(); });
    const fin = () => { if (arr) { arr = null; capa.classList.remove('arrastrando'); programarRender(); } };
    capa.addEventListener('pointerup', fin); capa.addEventListener('pointercancel', fin);
    capa.addEventListener('wheel', e => { e.preventDefault(); const r = capa.getBoundingClientRect(); zoomEn(Math.exp(-e.deltaY * 0.0015), e.clientX - r.left, e.clientY - r.top); }, { passive: false });
    new ResizeObserver(() => { if (PL.abierto) { vistaPrevia(); programarRender(); } }).observe(capa);
  }

  // ------------------------------------------------------------------ transformaciones
  const tam = () => { const r = capa.getBoundingClientRect(); return { w: Math.max(50, r.width), h: Math.max(50, r.height) }; };
  const pt = (n) => tamPag[n] || [2592, 1728];
  function ajustar() {
    const { w, h: hh } = tam(), [pw, ph] = pt(vista.pag);
    vista.esc = Math.min(w / pw, hh / ph) * 0.96; vista.ox = (w - pw * vista.esc) / 2; vista.oy = (hh - ph * vista.esc) / 2;
    vistaPrevia(); programarRender();
  }
  const ESC_MIN = 0.05, ESC_MAX = 6;
  function zoomEn(f, cx, cy) {
    const e2 = PM.clamp(vista.esc * f, ESC_MIN, ESC_MAX); f = e2 / vista.esc;
    vista.ox = cx - (cx - vista.ox) * f; vista.oy = cy - (cy - vista.oy) * f; vista.esc = e2;
    vistaPrevia(); programarRender();
  }
  function zoomCentro(f) { const { w, h: hh } = tam(); zoomEn(f, w / 2, hh / 2); }
  // centra y amplía un sitio: la caja del globo y el punto señalado (o el rótulo / fila) ocupan buena parte del visor
  function enfocar(s) {
    if (!s) return;
    if (s.pagina !== vista.pag) { vista.pag = s.pagina; selPag.value = String(s.pagina); }
    const [pw, ph] = pt(s.pagina), { w, h: hh } = tam();
    const xs = [s.rect[0], s.rect[2]], ys = [s.rect[1], s.rect[3]];
    if (s.destino) { xs.push(s.destino[0]); ys.push(s.destino[1]); }
    let x0 = Math.min(...xs) * pw, x1 = Math.max(...xs) * pw, y0 = Math.min(...ys) * ph, y1 = Math.max(...ys) * ph;
    const marg = s.tipo === 'lista' ? 40 : 70;
    const bw = Math.max(x1 - x0 + 2 * marg, s.tipo === 'lista' ? 380 : 260), bh = Math.max(y1 - y0 + 2 * marg, 170);
    vista.esc = PM.clamp(Math.min(w / bw, hh / bh), ESC_MIN, ESC_MAX * 0.6);
    const cx = (x0 + x1) / 2, cy = (y0 + y1) / 2;
    vista.ox = w / 2 - cx * vista.esc; vista.oy = hh / 2 - cy * vista.esc;
    vistaPrevia(); programarRender(true);
  }
  function irPagina(n) {
    if (!PL.paginas) return;
    n = PM.clamp(n | 0, 1, PL.paginas); if (n === vista.pag) return;
    vista.pag = n; selPag.value = String(n);
    ajustar(); dibujarResaltado(); actualizarTitulo();
  }

  // ------------------------------------------------------------------ dibujo
  // Cada hoja se dibuja en un lienzo aparte con pdf.js. Un dibujo en curso no se cancela: si la vista cambia mientras
  // tanto, al terminar se muestra (transformado) y se encarga otro con la vista nueva. La última imagen de cada hoja se
  // guarda para mostrarla al instante al volver a ella.
  let ultimoRender = null, ocupado = false, pendiente = false, temporizador = 0;
  const imagenes = new Map();                         // pagina → { lienzo, esc, ox, oy, w, h }
  function mostrarImagen(pag) {
    const im = imagenes.get(pag);
    if (!im) { ultimoRender = null; lienzo.getContext('2d').clearRect(0, 0, lienzo.width, lienzo.height); return false; }
    lienzo.width = im.lienzo.width; lienzo.height = im.lienzo.height; lienzo.style.width = im.w + 'px'; lienzo.style.height = im.h + 'px';
    lienzo.getContext('2d').drawImage(im.lienzo, 0, 0);
    ultimoRender = { pag, esc: im.esc, ox: im.ox, oy: im.oy };
    return true;
  }
  function vistaPrevia() {
    // mientras se arrastra o amplía: transforma el último mapa de bits para responder al instante
    if (ultimoRender && ultimoRender.pag !== vista.pag) mostrarImagen(vista.pag);
    if (ultimoRender && ultimoRender.pag === vista.pag) {
      const f = vista.esc / ultimoRender.esc;
      lienzo.style.transform = `translate(${vista.ox - ultimoRender.ox * f}px, ${vista.oy - ultimoRender.oy * f}px) scale(${f})`;
    } else { lienzo.style.transform = ''; if (!imagenes.has(vista.pag)) mostrarImagen(vista.pag); }
    dibujarResaltado();
    const { w, h: hh } = tam(), [pw, ph] = pt(vista.pag), ajuste = Math.min(w / pw, hh / ph) * 0.96;
    zoomTxt.textContent = Math.round(vista.esc / ajuste * 100) + ' %'; zoomTxt.title = 'Ampliación respecto a la hoja completa';
  }
  function programarRender(inmediato) { clearTimeout(temporizador); temporizador = setTimeout(renderizar, inmediato ? 0 : 220); }
  async function renderizar() {
    if (!PL.doc || !PL.abierto) return;
    if (ocupado) { pendiente = true; return; }
    ocupado = true; pendiente = false;
    const foto = { pag: vista.pag, esc: vista.esc, ox: vista.ox, oy: vista.oy };
    if (!imagenes.has(foto.pag)) { estado.hidden = false; estado.textContent = 'Dibujando la hoja ' + foto.pag + '…'; }
    try {
      const page = await PL.doc.getPage(foto.pag);
      const { w, h: hh } = tam(), dpr = Math.min(window.devicePixelRatio || 1, 2);
      const fuera = document.createElement('canvas');
      fuera.width = Math.round(w * dpr); fuera.height = Math.round(hh * dpr);
      const ctx = fuera.getContext('2d'); ctx.fillStyle = '#ffffff'; ctx.fillRect(0, 0, fuera.width, fuera.height);
      const vp = page.getViewport({ scale: foto.esc * dpr, offsetX: foto.ox * dpr, offsetY: foto.oy * dpr });
      await page.render({ canvasContext: ctx, viewport: vp, background: 'rgba(0,0,0,0)' }).promise;
      imagenes.delete(foto.pag); imagenes.set(foto.pag, { lienzo: fuera, esc: foto.esc, ox: foto.ox, oy: foto.oy, w, h: hh });
      while (imagenes.size > 5) imagenes.delete(imagenes.keys().next().value);   // las más antiguas primero
      if (PL.abierto && vista.pag === foto.pag) { mostrarImagen(foto.pag); vistaPrevia(); estado.hidden = true; }
      PL.dibujadas = (PL.dibujadas || 0) + 1;
      PM.emit('planoRender', foto.pag);
    } catch (e) {
      console.error('[PM] plano: dibujo', e);
      estado.hidden = false; estado.textContent = 'No se pudo dibujar la hoja ' + foto.pag + '. Pulsa «Ajustar hoja» para reintentar.';
    } finally {
      ocupado = false;
      const cambio = vista.pag !== foto.pag || Math.abs(vista.esc - foto.esc) > 1e-6 || Math.abs(vista.ox - foto.ox) > 0.5 || Math.abs(vista.oy - foto.oy) > 0.5;
      if (PL.abierto && (pendiente || cambio)) programarRender(true);
    }
  }
  const NS = 'http://www.w3.org/2000/svg';
  const sv = (tag, attrs) => { const e = document.createElementNS(NS, tag); for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v); return e; };
  function dibujarResaltado() {
    if (!svg) return;
    const { w, h: hh } = tam(); svg.setAttribute('width', w); svg.setAttribute('height', hh); svg.setAttribute('viewBox', `0 0 ${w} ${hh}`);
    svg.replaceChildren();
    if (!actual) return;
    const [pw, ph] = pt(vista.pag);
    const X = nx => vista.ox + nx * pw * vista.esc, Y = ny => vista.oy + ny * ph * vista.esc;
    actual.vinculo.sitios.forEach((s, i) => {
      if (s.pagina !== vista.pag) return;
      const activo = i === actual.idx, cls = activo ? 'pm-pl-activo' : 'pm-pl-otro';
      if (s.tipo === 'llamada') {
        const [gx, gy, gr] = s.globo, r = Math.max(gr * pw * vista.esc, 6);
        if (s.guia && activo) svg.append(sv('polyline', { points: s.guia.map(([a, b]) => X(a) + ',' + Y(b)).join(' '), class: 'pm-pl-guia' }));
        svg.append(sv('circle', { cx: X(gx), cy: Y(gy), r: r + 4, class: cls + ' pm-pl-globo' }));
        if (s.destino && activo) {
          svg.append(sv('circle', { cx: X(s.destino[0]), cy: Y(s.destino[1]), r: 11, class: 'pm-pl-punto' }));
          svg.append(sv('circle', { cx: X(s.destino[0]), cy: Y(s.destino[1]), r: 11, class: 'pm-pl-pulso' }));
        }
      } else {
        const [a, b, c, d] = s.rect;
        svg.append(sv('rect', { x: X(a) - 3, y: Y(b) - 3, width: (c - a) * pw * vista.esc + 6, height: (d - b) * ph * vista.esc + 6, rx: 4, class: cls + ' pm-pl-caja' }));
      }
    });
  }
  function actualizarTitulo() {
    const p = V && V.paginas[vista.pag - 1];
    titulo.textContent = `Plano 5184-0002 · hoja ${p && p.hoja ? p.hoja : vista.pag} (${vista.pag} de ${PL.paginas || 14})`;
  }

  // ------------------------------------------------------------------ ficha lateral
  const NOM_TIPO = { llamada: 'Llamada', titulo: 'Vista de detalle', lista: 'Lista de partes' };
  function textoSitio(s) {
    if (s.tipo === 'llamada') return `Llamada «${s.texto}» en ${s.hoja}${s.destino ? ' con su línea guía' : ''}`;
    if (s.tipo === 'titulo') return `Vista «${s.texto.replace(/\s+ESCALA.*$/, '')}» en ${s.hoja}`;
    return `Fila de la lista de partes de ${s.hoja}`;
  }
  function pintarFicha(res) {
    const Z = PM.piezas, n = res.nodo, v = res.v;
    const cab = h('div', { class: 'pm-ficha-cab' }, h('span', { class: 'pm-codigo grande', text: v.codigo }), h('b', { class: 'pm-ficha-tit', text: v.nombre }));
    const notas = [];
    if (!res.propio && n) notas.push(h('p', { class: 'pm-aviso', text: `«${Z.etiquetaNodo(n)}» no tiene número propio en el plano. Se señala el conjunto que la contiene: ${v.codigo}. ${v.nombre}.` }));
    const nodoPlano = res.propio ? n : res.ancestro;
    const q = nodoPlano ? (nodoPlano.q2 != null ? nodoPlano.q2 : nodoPlano.q) : null;
    if (q > 1) notas.push(h('p', { class: 'pm-nota', text: `El ítem ${v.codigo} agrupa ${q} piezas iguales${nodoPlano.q2 != null ? ' en el arreglo M-0002' : ' por conjunto'}${nodoPlano.qTotal ? ` (${nodoPlano.qTotal} en total)` : ''}. La llamada señala una de ellas.` }));
    info.replaceChildren(cab, ...notas);
    lista.replaceChildren(...v.sitios.map((s, i) => {
      const b = h('button', { type: 'button', role: 'listitem', class: 'pm-plano-sitio' + (i === actual.idx ? ' activo' : ''), 'data-pm-sitio': i, onclick: () => { actual.idx = i; pintarFicha(res); enfocar(s); dibujarResaltado(); actualizarTitulo(); } },
        h('span', { class: 'pm-plano-tipo', text: NOM_TIPO[s.tipo] }), h('span', { text: textoSitio(s) }), h('span', { class: 'pm-sutil', text: `Hoja ${s.hoja} · página ${s.pagina}` }));
      return b;
    }));
  }

  // ------------------------------------------------------------------ API
  let visorPreparado = false;                          // lista de hojas y tamaños (también si el PDF ya se precargó)
  async function abrirVisor() {
    crear();
    el.hidden = false; PL.abierto = true; document.body.classList.add('pm-con-plano');
    if (document.pointerLockElement) document.exitPointerLock();
    PM.emit('plano', true);
    if (!visorPreparado) {
      estado.hidden = false; estado.textContent = 'Cargando el plano…';
      try { await PL.cargar(); } catch (e) { estado.textContent = 'No se pudo abrir el plano: ' + (e && e.message ? e.message : e); return false; }
      visorPreparado = true;
      selPag.replaceChildren(...Array.from({ length: PL.paginas }, (_, i) => { const p = V && V.paginas[i]; return h('option', { value: i + 1, text: (p && p.hoja ? p.hoja : 'Hoja ' + (i + 1)) }); }));
      for (let i = 1; i <= PL.paginas; i++) { const pg = await PL.doc.getPage(i); const vp = pg.getViewport({ scale: 1 }); tamPag[i] = [vp.width, vp.height]; }
    }
    return true;
  }
  PL.verNodo = async function (nodoId, idx = 0) {
    const res = PL.vinculoDe(nodoId);
    if (!res) { PM.aviso('Esta pieza no tiene referencia en el plano', 3000); return false; }
    if (!(await abrirVisor())) return false;
    actual = { vinculo: res.v, idx: Math.min(idx, res.v.sitios.length - 1), res };
    el.classList.add('con-ficha');
    pintarFicha(res);
    const s = res.v.sitios[actual.idx];
    selPag.value = String(s.pagina); vista.pag = s.pagina; actualizarTitulo();
    enfocar(s);
    PM.emit('planoPieza', { nodo: nodoId, sitio: s });
    return true;
  };
  PL.verHoja = async function (pagina = 2) {
    if (!(await abrirVisor())) return false;
    actual = null; el.classList.remove('con-ficha');
    info.replaceChildren(h('p', { class: 'pm-nota', text: 'Selecciona una pieza en el modelo y pulsa «Ver en plano» para ir directamente a su llamada.' }));
    lista.replaceChildren();
    vista.pag = pagina; selPag.value = String(pagina); actualizarTitulo(); ajustar(); dibujarResaltado();
    return true;
  };
  PL.verSeleccion = function () { const id = PL.nodoSeleccionado(); return id ? PL.verNodo(id) : PL.verHoja(2); };
  PL.cerrar = function () { if (!el || el.hidden) return; el.hidden = true; PL.abierto = false; document.body.classList.remove('pm-con-plano'); PM.emit('plano', false); };
  // datos para las pruebas: transformación actual (página → pantalla) y posición del resaltado activo
  PL.estado = function () {
    if (!PL.abierto) return { abierto: false };
    const s = actual ? actual.vinculo.sitios[actual.idx] : null, [pw, ph] = pt(vista.pag), r = capa.getBoundingClientRect();
    const X = nx => r.left + vista.ox + nx * pw * vista.esc, Y = ny => r.top + vista.oy + ny * ph * vista.esc;
    return { abierto: true, pagina: vista.pag, esc: vista.esc, ox: vista.ox, oy: vista.oy, area: [r.left, r.top, r.width, r.height], ancho: pw, alto: ph,
      sitio: s ? { tipo: s.tipo, texto: s.texto, rect: s.rect, destino: s.destino || null, pantalla: [X(s.rect[0]), Y(s.rect[1]), X(s.rect[2]), Y(s.rect[3])], destinoPantalla: s.destino ? [X(s.destino[0]), Y(s.destino[1])] : null } : null,
      renderizado: !!(ultimoRender && ultimoRender.pag === vista.pag), preparadas: PL.hojasPreparadas || 0, dibujando: ocupado, codigo: actual ? actual.vinculo.codigo : null };
  };
  // texto de la página según pdf.js (para comprobar que el resaltado cae sobre el código correcto)
  PL.textoEn = async function (pagina, rectNorm) {
    await PL.cargar();
    const pg = await PL.doc.getPage(pagina), vp = pg.getViewport({ scale: 1 }), tc = await pg.getTextContent();
    const [a, b, c, d] = rectNorm, out = [];
    for (const it of tc.items) {
      if (!it.str || !it.str.trim()) continue;
      const [x, y] = vp.convertToViewportPoint(it.transform[4], it.transform[5]);
      const hgt = Math.hypot(it.transform[2], it.transform[3]);
      const cx = (x + it.width / 2) / vp.width, cy = (y - hgt / 2) / vp.height;
      if (cx >= a && cx <= c && cy >= b && cy <= d) out.push(it.str.trim());
    }
    return out;
  };
})();
