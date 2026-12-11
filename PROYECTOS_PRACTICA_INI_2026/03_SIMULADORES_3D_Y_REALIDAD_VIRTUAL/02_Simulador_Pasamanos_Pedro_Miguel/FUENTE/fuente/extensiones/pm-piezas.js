/* Piezas y líneas: catálogo del plano 5184-0002 enlazado a los objetos 3D, selección, modos de líneas,
   visibilidad por pieza, etiquetas con líneas de identificación y separación del desarme. */
(function () {
  'use strict';
  const PM = window.PM;
  const Z = (PM.piezas = {
    listo: false,
    sel: [],                 // [{tipo:'nodo'|'inst', id}]
    etiquetas: true,
    separacion: 1,
    ocultas: new Set(),       // partes (objetos 3D) ocultas
    expandidos: new Set(),
  });
  const MODOS = { none: 'Sin líneas', all: 'Todas las líneas', selected: 'Líneas de la selección', assembly: 'Líneas del conjunto' };
  Z.MODOS = MODOS;
  window.__pmOcultas = Z.ocultas;

  // ------------------------------------------------------------------ índice del catálogo
  const nodos = new Map(), insts = new Map(), raices = [];
  let parteObj = new Map();       // inventorKey -> objeto 3D (pieza)
  const parteAInst = new Map();   // objeto 3D -> instancia más específica
  function indexar() {
    const cat = PM.catalogo; if (!cat) return;
    const recorrer = (n, padre, conjunto, prof) => {
      n.padre = padre; n.conjunto = conjunto || n; n.prof = prof; nodos.set(n.id, n);
      for (const i of n.instancias) { i.nodo = n; insts.set(i.id, i); }
      for (const h of n.hijos) recorrer(h, n, conjunto || n, prof + 1);
    };
    for (const n of cat.nodos) { recorrer(n, null, null, 0); raices.push(n); }
  }
  indexar();
  Z.raices = raices; Z.nodos = nodos; Z.insts = insts;

  function enlazar() {
    const S = PM.sim();
    parteObj = new Map(S.machine.parts.map(p => [p.userData.inventorKey, p]));
    for (const i of insts.values()) i.partes = i.keys.map(k => parteObj.get(k)).filter(Boolean);
    for (const n of nodos.values()) {
      const set = new Set(); const rec = x => { x.instancias.forEach(i => i.partes.forEach(p => set.add(p))); x.hijos.forEach(rec); }; rec(n);
      n.partes = [...set];
    }
    // la instancia más específica (más profunda) gana; ante igualdad, la del conjunto que la contiene físicamente
    for (const i of insts.values()) for (const p of i.partes) {
      const prev = parteAInst.get(p);
      if (!prev || i.nodo.prof > prev.nodo.prof || (i.nodo.prof === prev.nodo.prof && i.partes.length < prev.partes.length)) parteAInst.set(p, i);
    }
    Z.sinEnlace = [...insts.values()].reduce((a, i) => a + (i.keys.length - i.partes.length), 0);
    Z.listo = true;
    PM.emit('piezasListas');
  }
  Z.nodo = id => nodos.get(id);
  Z.inst = id => insts.get(id);
  Z.instDeParte = p => parteAInst.get(p);
  Z.etiquetaNodo = n => (n.code ? n.code + '. ' : (n.tipo === 'modelo' && n.conjunto && n.conjunto.code ? n.conjunto.code + ' › ' : '')) + n.name;
  Z.rutaNodo = n => { const r = []; for (let x = n; x; x = x.padre) r.unshift(x); return r; };

  // ------------------------------------------------------------------ selección
  function partesDe(item) {
    if (item.tipo === 'inst') { const i = insts.get(item.id); return i ? i.partes : []; }
    const n = nodos.get(item.id); return n ? n.partes : [];
  }
  Z.partesSeleccion = () => { const s = new Set(); Z.sel.forEach(it => partesDe(it).forEach(p => s.add(p))); return s; };
  Z.esta = (tipo, id) => Z.sel.some(x => x.tipo === tipo && x.id === id);
  function conjuntoDeItem(item) {
    // instancia del conjunto (o conjunto completo) al que pertenece el elemento seleccionado
    if (item.tipo === 'nodo') { const n = nodos.get(item.id); return n ? n.conjunto.partes : []; }
    const i = insts.get(item.id); if (!i) return [];
    const c = i.nodo.conjunto; if (c === i.nodo) return i.partes;
    const p0 = i.partes[0]; const ci = c.instancias.find(x => x.partes.includes(p0));
    return ci ? ci.partes : c.partes;
  }
  Z.partesConjunto = () => { const s = new Set(); Z.sel.forEach(it => conjuntoDeItem(it).forEach(p => s.add(p))); return s; };

  let pickIgnorar = -1;
  function aplicarSeleccion(origen) {
    const S = PM.sim();
    const partes = [...Z.partesSeleccion()].filter(p => !Z.ocultas.has(p));
    // sincroniza la selección de la aplicación (ficha original, INSPECCIONAR) cuando es una sola pieza
    if (origen !== 'modelo') {
      if (partes.length === 1 && S.machine.selectedPart !== partes[0]) { pickIgnorar = (S.machine.pickSeq || 0) + 1; PM.run('selectPart', partes[0]); }
      else if (partes.length !== 1 && S.machine.selectedPart) PM.run('clearSelection');
    }
    PM.run('highlightParts', partes.length ? partes : null);
    Z.resaltadas = partes.length;
    PM.emit('seleccion', { origen });
  }
  Z.seleccionar = function (tipo, id, { agregar = false, origen = 'menu' } = {}) {
    const ya = Z.esta(tipo, id);
    if (agregar) Z.sel = ya ? Z.sel.filter(x => !(x.tipo === tipo && x.id === id)) : Z.sel.concat({ tipo, id });
    else Z.sel = [{ tipo, id }];
    const n = tipo === 'inst' ? insts.get(id).nodo : nodos.get(id);
    for (let x = n && n.padre; x; x = x.padre) Z.expandidos.add(x.id);
    if (tipo === 'inst' && n) Z.expandidos.add(n.id);
    aplicarSeleccion(origen);
  };
  Z.limpiar = function () { Z.sel = []; aplicarSeleccion('menu'); };
  Z.seleccionarTodo = function () { Z.sel = raices.filter(n => n.partes && n.partes.length).map(n => ({ tipo: 'nodo', id: n.id })); aplicarSeleccion('menu'); };
  Z.ampliarAConjunto = function () {
    const ids = new Set(); Z.sel.forEach(it => { const n = it.tipo === 'inst' ? insts.get(it.id).nodo : nodos.get(it.id); if (n) ids.add(n.conjunto.id); });
    Z.sel = [...ids].map(id => ({ tipo: 'nodo', id })); aplicarSeleccion('menu');
  };

  // clic en el modelo (o gatillo en VR) → selecciona la instancia de la pieza
  let mods = { t: 0, sumar: false };
  window.addEventListener('pointerdown', e => { mods = { t: performance.now(), sumar: e.ctrlKey || e.shiftKey || e.metaKey }; }, true);
  let ultimoPick = 0, ultimaParte = null;
  function vigilarModelo() {
    const m = PM.sim().machine;
    const seq = m.pickSeq || 0;
    if (seq !== ultimoPick) {
      ultimoPick = seq;
      if (seq === pickIgnorar) return;
      const parte = m.selectedPart; ultimaParte = parte;
      const inst = parte && parteAInst.get(parte);
      if (inst) {
        const sumar = (mods.sumar && performance.now() - mods.t < 1500) || (PM.enVR() && !!Z.vrSumar);
        // si la pieza es la única instancia de su entrada, se selecciona la entrada (fila visible en el árbol)
        if (inst.nodo.instancias.length === 1) Z.seleccionar('nodo', inst.nodo.id, { agregar: sumar, origen: 'modelo' });
        else Z.seleccionar('inst', inst.id, { agregar: sumar, origen: 'modelo' });
        if (sumar) aplicarSeleccion('modelo');
        PM.emit('clicModelo', inst);
      }
      return;
    }
    // clic en el vacío: la aplicación quita su selección → se limpia también la del menú
    if (ultimaParte && !m.selectedPart && Z.sel.length && !m.hasHighlight) { ultimaParte = null; Z.sel = []; aplicarSeleccion('modelo'); }
  }

  // ------------------------------------------------------------------ modos de líneas (filtro sobre los grupos del desarme)
  Z.modo = () => { const g = PM.st().guideLines; return MODOS[g] ? g : 'all'; };
  Z.ponerModo = function (m) {
    if (!MODOS[m]) return;
    PM.set({ guideLines: m });
    PM.emit('modoLineas', m);
  };
  let avisoAnfitrion = 0;
  window.__pmLineas = {
    grupos(l) {
      const modo = Z.modo();
      if (modo === 'all') return null;          // comportamiento original: todas
      if (modo === 'none' || !l.groups) return [];
      const S = modo === 'assembly' ? Z.partesConjunto() : Z.partesSeleccion();
      if (!S.size) return [];
      const pzs = PM.sim().pm.lineas.pieces;
      const propios = [], recibe = [];
      l.groups.forEach((g, gi) => {
        let p = false, r = false;
        for (const i of g) { const pc = pzs[i]; if (!pc) continue; if (S.has(pc.part)) { p = true; break; } if (pc.host && S.has(pc.host.part)) r = true; }
        if (p) propios.push(gi); else if (r) recibe.push(gi);
      });
      if (propios.length) return propios;
      if (recibe.length && performance.now() - avisoAnfitrion > 8000) { avisoAnfitrion = performance.now(); PM.aviso('La pieza seleccionada no se desplaza: se muestran las piezas que encajan en ella', 3200); }
      return recibe;
    },
  };
  function estiloLineas() {
    const l = PM.sim().three.scene.getObjectByName('LINEAS_GUIA_DESARME');
    if (!l || !l.material) return;
    const todas = Z.modo() === 'all';
    const op = todas ? 0.55 : 0.95, lw = todas ? 1.6 : 2.6;
    if (l.material.opacity !== op) { l.material.opacity = op; l.material.linewidth = lw; }
    const pts = PM.sim().three.scene.getObjectByName('PUNTOS_DE_MONTAJE');
    if (pts && pts.material && pts.material.size !== (todas ? 5 : 8)) pts.material.size = todas ? 5 : 8;
  }

  // ------------------------------------------------------------------ visibilidad de piezas (no cambia posiciones ni el mecanismo)
  const bump = () => { window.__pmVisVer = (window.__pmVisVer || 0) + 1; PM.emit('visibilidad'); };
  Z.partesItem = partesDe;
  Z.estaOculto = (tipo, id) => { const ps = partesDe({ tipo, id }); return ps.length > 0 && ps.every(p => Z.ocultas.has(p)); };
  Z.alternarOculto = function (tipo, id) {
    const ps = partesDe({ tipo, id }); const ocultar = !ps.every(p => Z.ocultas.has(p));
    ps.forEach(p => (ocultar ? Z.ocultas.add(p) : Z.ocultas.delete(p))); bump(); aplicarSeleccion('menu');
  };
  Z.ocultarSeleccion = function () { Z.partesSeleccion().forEach(p => Z.ocultas.add(p)); bump(); aplicarSeleccion('menu'); };
  Z.mostrarTodas = function () { Z.ocultas.clear(); bump(); aplicarSeleccion('menu'); };

  // ------------------------------------------------------------------ separación del desarme
  Z.ponerSeparacion = function (v) { Z.separacion = Math.max(0.4, Math.min(2.5, v)); window.__pmSep = Z.separacion; PM.emit('separacion', Z.separacion); };

  // ------------------------------------------------------------------ enfocar la selección
  Z.enfocar = function () {
    const T = PM.T(), S = PM.sim();
    const partes = [...Z.partesSeleccion()].filter(p => !Z.ocultas.has(p));
    if (!partes.length) { PM.aviso('Selecciona primero una pieza o un conjunto', 2400); return false; }
    if (PM.enVR()) { PM.aviso('En las gafas, acércate caminando o usa el teletransporte hacia la pieza resaltada', 3000); return false; }
    if (!PM.herramientas() && window.__pmUI) window.__pmUI.abrir();
    const caja = new T.Box3(); partes.forEach(p => caja.expandByObject(p));
    const c = caja.getCenter(new T.Vector3()), r = Math.max(0.25, caja.getSize(new T.Vector3()).length() / 2);
    const cam = S.three.camera, dir = cam.getWorldPosition(new T.Vector3()).sub(c);
    if (dir.lengthSq() < 1e-6) dir.set(1, 0.6, 1);
    dir.normalize(); if (dir.y < 0.25) { dir.y = 0.25; dir.normalize(); }
    const dist = r / Math.tan((cam.fov || 55) * Math.PI / 360) * 1.25 + 0.4;
    setTimeout(() => PM.run('viewTo', c.clone().addScaledVector(dir, dist), c, 1.0), PM.herramientas() ? 0 : 350);
    Z.ultimoEnfoque = performance.now();
    PM.emit('enfoque');
    return true;
  };

  // ------------------------------------------------------------------ búsqueda
  Z.buscar = function (q) {
    const t = PM.norm(q).trim(); if (!t) return [];
    const out = [];
    for (const n of nodos.values()) {
      if (n.tipo === 'grupo') continue;
      const txt = PM.norm((n.code || '') + ' ' + n.name);
      const cod = PM.norm(n.code || '');
      let score = 0;
      if (cod && (cod === t || cod === t.replace(/\.$/, ''))) score = 100;
      else if (cod && cod.startsWith(t)) score = 80;
      else if (txt.includes(t)) score = 60 - n.prof * 5;
      else if (n.instancias.some(i => PM.norm(i.model || '').includes(t))) score = 30;
      if (score) out.push({ n, score });
    }
    return out.sort((a, b) => b.score - a.score || a.n.prof - b.n.prof).slice(0, 40).map(x => x.n);
  };

  // ------------------------------------------------------------------ ficha de la selección
  const CRITERIO = { descripcion: 'por la descripción registrada en el modelo', nombre: 'por el nombre de la pieza en el modelo', especificacion: 'por la especificación normalizada', seccion: 'por la sección del tubo', composicion: 'por composición y cantidad' };
  Z.ficha = function () {
    if (!Z.sel.length) return null;
    if (Z.sel.length > 1) return { multiple: true, n: Z.sel.length, partes: Z.partesSeleccion().size, items: Z.sel.map(it => it.tipo === 'inst' ? { titulo: Z.etiquetaNodo(insts.get(it.id).nodo), sub: insts.get(it.id).label } : { titulo: Z.etiquetaNodo(nodos.get(it.id)), sub: 'todas las instancias' }) };
    const it = Z.sel[0];
    const inst = it.tipo === 'inst' ? insts.get(it.id) : null, n = inst ? inst.nodo : nodos.get(it.id);
    const c = n.conjunto;
    const idx = inst ? n.instancias.indexOf(inst) + 1 : null;
    const cant = n.tipo === 'conjunto' ? { plano: n.q2, plano1: n.q1, modelo: n.qModelo } : { plano: n.q, total: n.qTotal, modelo: n.qModelo };
    return {
      codigo: n.code || '—', nombre: n.name, tipo: n.tipo,
      conjunto: c !== n ? Z.etiquetaNodo(c) : null,
      instancia: inst ? `${idx} de ${n.instancias.length}` : `${n.instancias.length} instancia${n.instancias.length === 1 ? '' : 's'}`,
      modelo: inst ? inst.model : null,
      cant, hoja: n.hoja || (c && c.hoja) || null, desc: n.desc || null,
      criterio: n.criterio ? 'Correspondencia ' + CRITERIO[n.criterio] : (n.tipo === 'modelo' ? 'Pieza del modelo sin código propio en el plano' : null),
      nota: n.nota || null, oculta: Z.estaOculto(it.tipo, it.id), partes: partesDe(it).length,
    };
  };

  // ------------------------------------------------------------------ etiquetas (PC: HTML; VR: paneles en 3D)
  let capa = null, svg = null; const etiq = new Map();
  function capaEtiquetas() {
    if (capa) return;
    capa = PM.h('div', { class: 'pm-etiquetas', 'aria-hidden': 'true' });
    svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg'); svg.setAttribute('class', 'pm-etiquetas-svg');
    capa.append(svg); document.body.append(capa);
  }
  function anclas() {
    // una etiqueta por elemento seleccionado; si un tipo tiene muchas instancias se etiquetan hasta 8
    const out = [];
    for (const it of Z.sel) {
      if (it.tipo === 'inst') { const i = insts.get(it.id); out.push({ clave: it.id, texto: Z.etiquetaNodo(i.nodo), sub: i.nodo.instancias.length > 1 ? i.label : '', partes: i.partes }); }
      else {
        const n = nodos.get(it.id); const lista = n.tipo === 'conjunto' ? n.instancias : n.instancias;
        if (lista.length > 0 && lista.length <= 8) lista.forEach(i => out.push({ clave: i.id, texto: Z.etiquetaNodo(n), sub: lista.length > 1 ? i.label : '', partes: i.partes }));
        else out.push({ clave: n.id, texto: Z.etiquetaNodo(n), sub: `${lista.length} instancias`, partes: n.partes });
      }
    }
    return out.slice(0, 14);
  }
  const vTmp = {};
  function actualizarEtiquetas() {
    const S = PM.sim(), T = PM.T();
    const activas = Z.etiquetas && Z.sel.length && !PM.enVR() && S.machine.root && S.machine.root.visible;
    if (!activas) { if (capa) capa.style.display = 'none'; return; }
    capaEtiquetas(); capa.style.display = '';
    const cam = S.three.camera, el = S.three.gl.domElement, rect = el.getBoundingClientRect();
    const lista = anclas(), vivas = new Set();
    const cajas = [];
    vTmp.v = vTmp.v || new T.Vector3(); vTmp.b = vTmp.b || new T.Box3();
    for (const a of lista) {
      const vis = a.partes.filter(p => !Z.ocultas.has(p)); if (!vis.length) continue;
      vTmp.b.makeEmpty(); vis.forEach(p => vTmp.b.expandByObject(p));
      const c = vTmp.b.getCenter(vTmp.v).clone();
      const p = c.clone().project(cam);
      if (p.z > 1 || p.z < -1) continue;
      const x = rect.left + (p.x + 1) / 2 * rect.width, y = rect.top + (1 - p.y) / 2 * rect.height;
      let e = etiq.get(a.clave);
      if (!e) { e = { div: PM.h('div', { class: 'pm-etiqueta' }), linea: document.createElementNS('http://www.w3.org/2000/svg', 'line'), punto: document.createElementNS('http://www.w3.org/2000/svg', 'circle') }; e.punto.setAttribute('r', '3.5'); capa.append(e.div); svg.append(e.linea, e.punto); etiq.set(a.clave, e); }
      const html = `<b>${PM.esc(a.texto)}</b>${a.sub ? `<span>${PM.esc(a.sub)}</span>` : ''}`;
      if (e.html !== html) { e.div.innerHTML = html; e.html = html; e.w = 0; }
      if (!e.w) { e.w = e.div.offsetWidth || 160; e.h = e.div.offsetHeight || 34; }
      cajas.push({ e, x, y, w: e.w, h: e.h });
      vivas.add(a.clave);
    }
    // colocación sin solapes: las etiquetas se desplazan hacia arriba-derecha del punto y se apilan
    cajas.sort((a, b) => a.y - b.y);
    const puestas = [];
    // zona libre: a la izquierda del panel abierto (no se tapan controles)
    const panel = document.querySelector('.pm-panel:not([hidden])');
    const limDer = panel ? panel.getBoundingClientRect().left - 8 : window.innerWidth - 8;
    for (const c of cajas) {
      let lx = c.x + 36, ly = c.y - 46 - c.h;
      if (lx + c.w > limDer) lx = c.x - 36 - c.w;
      if (lx + c.w > limDer) lx = limDer - c.w;
      if (lx < 8) lx = 8;
      for (let k = 0; k < 30; k++) { const choca = puestas.find(o => lx < o.x + o.w + 6 && lx + c.w + 6 > o.x && ly < o.y + o.h + 4 && ly + c.h + 4 > o.y); if (!choca) break; ly = choca.y + choca.h + 6; }
      ly = Math.max(6, Math.min(window.innerHeight - c.h - 6, ly));
      puestas.push({ x: lx, y: ly, w: c.w, h: c.h });
      c.e.div.style.transform = `translate(${Math.round(lx)}px,${Math.round(ly)}px)`;
      const ax = lx < c.x ? lx + c.w : lx, ay = ly + c.h / 2;
      c.e.linea.setAttribute('x1', ax); c.e.linea.setAttribute('y1', ay); c.e.linea.setAttribute('x2', c.x); c.e.linea.setAttribute('y2', c.y);
      c.e.punto.setAttribute('cx', c.x); c.e.punto.setAttribute('cy', c.y);
      c.e.div.style.display = c.e.linea.style.display = c.e.punto.style.display = '';
    }
    for (const [k, e] of etiq) if (!vivas.has(k)) { e.div.remove(); e.linea.remove(); e.punto.remove(); etiq.delete(k); }
  }
  // etiquetas en VR: un panel por elemento (máx. 6) sobre la pieza
  const vrEtiq = new Map();
  function etiquetasVR() {
    const T = PM.T(), S = PM.sim(), escena = S.three.scene;
    const activas = Z.etiquetas && Z.sel.length && PM.enVR();
    const vivas = new Set();
    if (activas) for (const a of anclas().slice(0, 6)) {
      const vis = a.partes.filter(p => !Z.ocultas.has(p)); if (!vis.length) continue;
      let e = vrEtiq.get(a.clave);
      if (!e) {
        const cv = document.createElement('canvas'); cv.width = 512; cv.height = 128; const g = cv.getContext('2d');
        g.fillStyle = 'rgba(13,23,30,0.92)'; g.fillRect(0, 0, 512, 128); g.strokeStyle = '#e4b26b'; g.lineWidth = 4; g.strokeRect(2, 2, 508, 124);
        g.fillStyle = '#f0f6f8'; g.font = '600 38px Segoe UI, sans-serif'; g.fillText(a.texto.slice(0, 26), 18, 56); g.fillStyle = '#afc0c9'; g.font = '30px Segoe UI, sans-serif'; g.fillText(a.sub || '', 18, 102);
        const tex = new T.CanvasTexture(cv); tex.colorSpace = T.SRGBColorSpace;
        const sp = new T.Sprite(new T.SpriteMaterial({ map: tex, depthTest: false, transparent: true })); sp.renderOrder = 950; sp.scale.set(0.6, 0.15, 1);
        const lg = new T.BufferGeometry().setFromPoints([new T.Vector3(), new T.Vector3()]);
        const ln = new T.Line(lg, new T.LineBasicMaterial({ color: '#f0f6f8', depthTest: false, transparent: true, opacity: 0.85 })); ln.renderOrder = 949; ln.frustumCulled = false;
        sp.raycast = ln.raycast = () => {};
        escena.add(sp, ln); e = { sp, ln }; vrEtiq.set(a.clave, e);
      }
      const b = new T.Box3(); vis.forEach(p => b.expandByObject(p)); const c = b.getCenter(new T.Vector3());
      const arriba = c.clone().add(new T.Vector3(0, Math.max(0.35, b.getSize(new T.Vector3()).y / 2 + 0.3), 0));
      e.sp.position.copy(arriba); const pa = e.ln.geometry.attributes.position; pa.setXYZ(0, c.x, c.y, c.z); pa.setXYZ(1, arriba.x, arriba.y - 0.07, arriba.z); pa.needsUpdate = true;
      vivas.add(a.clave);
    }
    for (const [k, e] of vrEtiq) if (!vivas.has(k)) { e.sp.parent && e.sp.parent.remove(e.sp); e.ln.parent && e.ln.parent.remove(e.ln); e.sp.material.map.dispose(); e.sp.material.dispose(); e.ln.geometry.dispose(); vrEtiq.delete(k); }
  }
  Z.ponerEtiquetas = v => { Z.etiquetas = !!v; PM.emit('etiquetas', Z.etiquetas); };

  // ------------------------------------------------------------------ desarme: vista limpia al entrar
  let nivelPrevio = 0;
  function vigilarDesarme() {
    const st = PM.st(), m = PM.sim().machine;
    const desarmado = st.explodeLevel > 0 || !!m.exploded || st.removedCount > 0;
    if (desarmado && !nivelPrevio) {
      if (Z.modo() !== 'selected') Z.ponerModo('selected');
      PM.aviso(PM.enVR() ? (Z.sel.length ? 'Desarme: se ven las líneas de tu selección. Menú → INSPECCIÓN → TODAS para verlas todas.' : 'Desarme con vista limpia: apunta a una pieza y pulsa el gatillo para ver sus líneas.') : (Z.sel.length ? 'Desarme: se muestran las líneas de tu selección. «Todas las líneas» está en Piezas y líneas.' : 'Desarme con vista limpia: selecciona una pieza para ver sus líneas, o activa «Todas las líneas».'), 4200);
      PM.emit('desarme', true);
    }
    if (!desarmado && nivelPrevio) PM.emit('desarme', false);
    nivelPrevio = desarmado ? 1 : 0;
  }
  Z.desarmado = () => { const st = PM.st(), m = PM.sim().machine; return st.explodeLevel > 0 || !!m.exploded || st.removedCount > 0; };

  // ------------------------------------------------------------------ panel de líneas dentro de "Desarmado por niveles" (PC, React)
  window.__pmLineasUI = function (C, Ot, actual) {
    const m = MODOS[actual] ? actual : 'all';
    const boton = (id, txt, titulo) => C.jsx(Ot, { active: m === id, onClick: () => Z.ponerModo(id), title: titulo, children: txt });
    return C.jsxs('div', {
      className: 'pm-lineas-react', children: [
        C.jsxs('div', { className: 'grid2', children: [
          boton('none', '⊘ SIN LÍNEAS', 'Ocultar todas las líneas sin cambiar el desarme'),
          boton('all', '◎ TODAS LAS LÍNEAS', 'Todas las líneas del desarme actual'),
          boton('selected', '◉ SELECCIÓN', 'Solo las líneas de las piezas seleccionadas'),
          boton('assembly', '▣ CONJUNTO', 'Líneas del conjunto de la selección y sus subpiezas'),
        ] }),
        C.jsx(Ot, { kind: 'wide2', onClick: () => PM.ui && PM.ui.abrirPanel('piezas'), children: '☰ ABRIR «PIEZAS Y LÍNEAS» (buscar, seleccionar, ocultar)' }),
        C.jsx('div', { className: 'hint', children: 'Líneas rojas discontinuas: dónde encaja cada pieza (terminan en el punto de unión, marcado con un punto). Líneas blancas continuas: identifican las etiquetas.' }),
      ],
    });
  };

  // ------------------------------------------------------------------ integración
  PM.on('listo', () => { try { enlazar(); } catch (e) { console.error('[PM] piezas', e); } PM.set({ guideLines: 'selected' }); window.__pmSep = Z.separacion; });
  PM.alTick(() => {
    if (!Z.listo) return;
    vigilarModelo(); vigilarDesarme(); estiloLineas(); actualizarEtiquetas(); etiquetasVR();
  });
})();
