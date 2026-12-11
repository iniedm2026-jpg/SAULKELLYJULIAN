/* Versión impresa (PDF) de los módulos interactivos del manual. */
'use strict';

function render(b, ctx, D, R) {
  const { inl } = R;
  const esc = (s) => String(s == null ? '' : s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const img = (k) => (D.photos[k] ? '../../02_Prototipo_Navegable/' + D.photos[k].src : '');
  const T = (head, rows, w, o) => {
    o = o || {};
    const tot = (w || []).reduce((a, x) => a + x, 0);
    return '<div class="tbl ' + (o.cls || 'xs') + '">' + (o.title ? '<div class="tcap">' + inl(o.title) + '</div>' : '') + '<table>' +
      (w ? '<colgroup>' + w.map((x) => '<col style="width:' + (x / tot * 100).toFixed(1) + '%">').join('') + '</colgroup>' : '') +
      '<thead><tr>' + head.map((h) => '<th>' + esc(h) + '</th>').join('') + '</tr></thead><tbody>' +
      rows.map((r) => (r.grp ? '<tr class="grp"><td colspan="' + head.length + '">' + inl(r.grp) + '</td></tr>' : '<tr>' + r.map((c, i) => '<td' + (i === 0 && o.k ? ' class="k"' : '') + '>' + (c == null ? '' : c) + '</td>').join('') + '</tr>')).join('') + '</tbody></table></div>';
  };
  const I = (s) => inl(s);
  const lnk = (u, t) => (u ? '<a href="' + esc(u) + '">' + esc(t || 'enlace') + '</a>' : '—');
  const nota = (t) => '<p class="small muted modnota">' + inl(t) + '</p>';

  switch (b.m) {
    case 'componentes': {
      let n = 0; const num = {}; D.componentes.forEach((c) => { num[c.id] = ++n; });
      const figs = D.vistas.map((v) => {
        const cs = D.componentes.filter((c) => c.v === v.id && c.x != null);
        return '<figure class="hsfig"><div class="hswrap"><img src="' + img(v.foto) + '" alt="' + esc(v.t) + '">' +
          cs.map((c) => '<span class="hs" style="left:' + c.x + '%;top:' + c.y + '%">' + num[c.id] + '</span>').join('') + '</div><figcaption><b>' + esc(v.t) + '.</b> ' + esc(D.photos[v.foto] ? D.photos[v.foto].credito : '') + '</figcaption></figure>';
      }).join('');
      return '<div class="g2 hsg">' + figs + '</div>' + T(['N.º', 'Componente', 'Ubicación', 'Función', 'Apartado'],
        D.componentes.map((c) => [num[c.id], '<b>' + esc(c.nombre) + '</b>', I(c.ubicacion), I(c.funcion), I('{{ref:' + c.cap + '}}')]), [5, 22, 28, 35, 10], { title: 'Componentes de la UltiMaker S5' }) +
        nota('En el manual interactivo, cada número es un punto activo sobre la foto que abre la ficha del componente. Los componentes sin número sobre la foto están dentro del cabezal o de la electrónica.');
    }
    case 'fichas-componentes':
      return '<div class="fichas">' + D.componentes.map((c, i) => '<div class="ficha"><div class="ficha-h"><span class="fn">' + (i + 1) + '</span><b>' + esc(c.nombre) + '</b></div>' +
        (c.foto && D.photos[c.foto] ? '<img class="ficha-img" src="' + img(c.foto) + '" alt="">' : '') +
        '<dl>' + [['Ubicación', c.ubicacion], ['Función', c.funcion], ['Importancia', c.importancia], ['Problemas frecuentes', c.problemas], ['Mantenimiento', c.mantenimiento]].map((x) => '<dt>' + x[0] + '</dt><dd>' + I(x[1]) + '</dd>').join('') +
        '<dt>Más información</dt><dd>' + I('Apartado {{ref:' + c.cap + '}}') + '</dd></dl></div>').join('') + '</div>';
    case 'fichas-printcores':
      return '<div class="fichas">' + D.printcores.map((p) => '<div class="ficha"><div class="ficha-h"><span class="fn pc">' + esc(p.tipo) + '</span><b>Print core ' + esc(p.id) + '</b><span class="muted"> · tobera ' + esc(p.d) + '</span></div><dl>' +
        [['Función', p.funcion], ['Materiales', p.materiales], ['Altura de capa', p.capa], ['Aplicaciones', p.aplicaciones], ['Ventajas', p.ventajas], ['Limitaciones', p.limitaciones], ['Cuándo usarlo', p.usar], ['Cuándo sustituirlo', p.reemplazar]]
          .filter((x) => x[1]).map((x) => '<dt>' + x[0] + '</dt><dd>' + I(x[1]) + '</dd>').join('') + '</dl></div>').join('') + '</div>';
    case 'fichas-materiales':
      return '<div class="fichas">' + D.materiales.map((m) => '<div class="ficha"><div class="ficha-h"><b>' + esc(m.n) + '</b>' + (m.cc ? ' <span class="tg vf">Requiere CC</span>' : '') + '</div><dl>' +
        [['Descripción', m.desc], ['Usos', m.usos], ['Print core', m.core], ['Adherencia', m.adh], ['Soporte PVA / Breakaway', 'PVA: ' + m.pva + ' · Breakaway: ' + m.ba], ['Secado', m.secado], ['Almacenamiento', m.alm], ['Ventilación', m.vent]]
          .map((x) => '<dt>' + x[0] + '</dt><dd>' + I(x[1]) + '</dd>').join('') + '</dl></div>').join('') + '</div>' +
        nota('Fuentes: ' + D.fuentesMateriales.map((f) => '[' + f[0] + '](' + f[1] + ')').join(' · ') + '.');
    case 'matriz-materiales': {
      const ap = D.aplicaciones.filter((a) => a[0] !== 'soporte');
      return T(['Material'].concat(ap.map((a) => a[1])), D.materiales.map((m) => ['<b>' + esc(m.n) + '</b>'].concat(ap.map((a) => (m.apl.includes(a[0]) ? '<span class="dot-ok">●</span>' : '')))), null, { title: 'Matriz comparativa: aplicaciones indicadas para cada material', cls: 'xs matriz' }) +
        T(['Material', 'Print core', 'Adherencia', 'PVA', 'Breakaway', 'Secado'], D.materiales.map((m) => ['<b>' + esc(m.n) + '</b>', I(m.core), I(m.adh), I(m.pva), I(m.ba), I(m.secado)]), [14, 16, 22, 8, 10, 30], { title: 'Matriz comparativa: preparación de cada material' }) +
        nota('● = aplicación indicada en la documentación de UltiMaker del material. Una celda vacía no significa que el material no pueda usarse, sino que no es su aplicación principal.');
    }
    case 'selector-materiales': {
      const rows = D.aplicaciones.map((a) => [I('**' + a[1] + '**'), D.materiales.filter((m) => m.apl.includes(a[0])).map((m) => esc(m.n)).join(', ') || '—']);
      return T(['Necesidad', 'Materiales indicados'], rows, [35, 65], { title: 'Selector de materiales (versión impresa)', k: true }) +
        nota('En el manual interactivo, el selector filtra los materiales por aplicación, por compatibilidad con soporte PVA y por print core disponible.');
    }
    case 'plan-mantenimiento': {
      const rows = [];
      D.frecuencias.forEach((f) => {
        const acts = D.actividades.filter((a) => a.f === f.id); if (!acts.length) return;
        rows.push({ grp: f.t });
        acts.forEach((a) => rows.push(['<b>' + esc(a.id) + '</b>', I(a.act), esc(a.comp), esc(a.herr), esc(a.tiempo), esc(a.dif), esc(a.resp), I('{{ref:' + a.proc + '}}'), '<span class="tg ' + ({ oficial: 'of', manual: 'of', lab: 'acp' }[a.origen] || 'acp') + '">' + ({ oficial: 'Oficial', manual: 'Manual 2018', lab: 'Laboratorio' }[a.origen] || a.origen) + '</span>' + (a.nota ? '<div class="small muted">' + I(a.nota) + '</div>' : '')]));
      });
      return T(['Código', 'Actividad', 'Componente', 'Herramientas', 'Tiempo', 'Dificultad', 'Responsable', 'Procedimiento', 'Origen'], rows, [6, 20, 10, 15, 6, 7, 8, 8, 20], { title: 'Plan de mantenimiento preventivo' }) +
        nota('**Oficial**: calendario de mantenimiento de UltiMaker (basado en unas 1.500 h de impresión al año). **Manual 2018**: manual de instalación y uso. **Laboratorio**: recomendación propia del laboratorio, no de UltiMaker.');
    }
    case 'calendario':
      return nota('El calendario interactivo (estados al día, próximo, vencido y pendiente; fechas guardadas en el navegador; exportación e importación) está en el manual interactivo. Para el control en papel, use el registro del capítulo 25.');
    case 'registro':
      return nota('El registro interactivo está en el manual interactivo (sección «Registro»). Para el control en papel, use los formularios de este capítulo.');
    case 'correctivo':
      return D.correctivo.map((p, i) => '<div class="ficha averia"><div class="ficha-h"><span class="fn">' + (i + 1) + '</span><b>' + esc(p.t) + '</b><span class="tg ' + (p.nivel === 'Operador' ? 'of' : p.nivel === 'Técnico' ? 'acp' : 'vf') + '">' + esc(p.nivel) + '</span><span class="muted small"> · ' + esc(p.cat) + ' · dificultad ' + esc(p.dif.toLowerCase()) + '</span></div>' +
        '<table class="kvt">' + [['Síntoma', p.sintoma], ['Causas posibles', p.causas.join(' · ')], ['Herramientas', p.herr], ['Comprobaciones', p.comprob.join(' · ')], ['Procedimiento', p.proc], ['Prueba final', p.prueba], ['Prevención', p.prev],
          ['Más información', 'Apartado {{ref:' + p.ref + '}}' + (p.kb ? ' · [artículo oficial](https://support.ultimaker.com/s/article/' + p.kb + ')' : '')]].map((x) => '<tr><th>' + x[0] + '</th><td>' + I(x[1]) + '</td></tr>').join('') + '</table></div>').join('');
    case 'defectos': {
      const cats = [...new Set(D.defectos.map((d) => d.cat))];
      return cats.map((cat) => '<h4 class="dcat">' + esc(cat) + '</h4>' + D.defectos.filter((d) => d.cat === cat).map((d) => '<div class="ficha defecto"><div class="ficha-h"><b>' + esc(d.n) + '</b><span class="tg ' + (d.origen === 'oficial' ? 'of' : 'acp') + '">' + (d.origen === 'oficial' ? 'UltiMaker' : 'Práctica general') + '</span></div>' +
        (d.foto && D.photos[d.foto] ? '<div class="dfg">' : '') +
        '<table class="kvt">' + [['Síntoma', d.sintoma], ['Causas', d.causas.join(' · ')], ['Solución', d.solucion.join(' · ')], ['Prevención', d.prevencion], ['Ver', 'Apartado {{ref:' + d.ref + '}}' + (d.fuente ? ' · [' + d.fuente[0] + '](' + d.fuente[1] + ')' : '')]]
          .map((x) => '<tr><th>' + x[0] + '</th><td>' + I(x[1]) + '</td></tr>').join('') + '</table>' +
        (d.foto && D.photos[d.foto] ? '<img class="ficha-img" src="' + img(d.foto) + '" alt=""></div>' : '') + '</div>').join('')).join('') +
        nota('**UltiMaker**: defecto descrito en el manual o en un artículo de soporte oficial (se cita la fuente). **Práctica general**: recomendación habitual de impresión FDM adoptada por el laboratorio; compruébela con una pieza de prueba.');
    }
    case 'diagnostico': {
      const tree = (a) => {
        const seen = new Set();
        const node = (id) => {
          const n = a.nodes[id]; if (!n || seen.has(id)) return ''; seen.add(id);
          if (n.fin) return '<div class="dg-fin"><b>' + esc(n.fin) + '.</b> ' + I(n.accion) + ' <span class="muted">→ ' + I('{{ref:' + n.ref + '}}') + ' · ' + esc(n.nivel) + '</span></div>';
          return '<div class="dg-q"><b>' + I(n.q) + '</b><ul>' + n.opts.map((o) => '<li><i>' + esc(o.t) + '</i> ' + node(o.go) + (seen.has(o.go) && !a.nodes[o.go].fin && a.nodes[o.go] ? '' : '') + '</li>').join('') + '</ul></div>';
        };
        return '<div class="dg"><h4>' + esc(a.t) + '</h4>' + node(a.start) + '</div>';
      };
      return D.arboles.map(tree).join('') + nota('En el manual interactivo, el asistente hace las preguntas de una en una y muestra el resultado con el enlace al procedimiento. No se conecta con la impresora.');
    }
    case 'errores':
      return T(['Código', 'Mensaje (traducción)', 'Causa probable', 'Qué hacer', 'Gravedad', 'Artículo'],
        D.errores.map((e) => ['<b>' + esc(e.c) + '</b>' + (e.retirado ? '<div class="small muted">ya no activo</div>' : '') + (e.ms ? '<div class="small muted">Material Station</div>' : '') + (e.am ? '<div class="small muted">Air Manager</div>' : ''),
          I(e.msg) + '<div class="small muted">' + esc(e.en) + '</div>', I(e.causa), I(e.check + ' ' + e.sol) + (e.soporte ? '<div class="small muted">' + I(e.soporte) + '</div>' : ''), esc(e.g) + '<div class="small muted">Parar: ' + I(e.parar) + '</div>', lnk(e.url, 'abrir')]),
        [9, 22, 19, 32, 10, 8], { title: 'Códigos de error oficiales de la UltiMaker S5' }) +
        nota('La gravedad es una clasificación del laboratorio para decidir cuándo parar y escalar. El texto oficial y los pasos completos están en el artículo enlazado de UltiMaker (en inglés).');
    case 'accesorios': {
      const price = (p) => (p ? (p.currency === 'USD' ? 'USD ' : p.currency + ' ') + Number(p.amount).toLocaleString('es-PA', { minimumFractionDigits: p.amount % 1 ? 2 : 0, maximumFractionDigits: 2 }) + '<div class="small muted">' + lnk(p.source_url, 'fuente') + ', ' + esc(p.checked) + '</div>' : 'Precio no publicado');
      const rows = [];
      [...new Set(D.accesorios.map((a) => a.catT))].forEach((cat) => {
        rows.push({ grp: cat });
        D.accesorios.filter((a) => a.catT === cat).forEach((a) => rows.push(['<b>' + esc(a.n) + '</b><div class="small muted">' + esc(a.fab) + (a.original ? ' · original' : ' · tercero') + (a.pn ? ' · ref. ' + esc(a.pn) : '') + '</div>',
          I(a.funcion), I(a.compat), esc(a.prioT) + '<div class="small muted">Instalación: ' + esc(a.dif || '—') + '</div>', price(a.precio)]));
      });
      return T(['Producto', 'Función', 'Compatibilidad', 'Prioridad', 'Precio de referencia'], rows, [20, 30, 25, 12, 13], { title: 'Catálogo de accesorios, repuestos y consumibles' }) +
        nota('Precios consultados el 3 de diciembre de 2026 en la tienda indicada, sin impuestos ni envío. No incluyen la importación a Panamá.');
    }
    case 'videos':
      return T(['Título', 'Canal', 'Idioma', 'Duración', 'Tema', 'Enlace'],
        D.videos.map((v) => [esc(v.t) + '<div class="small muted">' + esc(v.nota || '') + '</div>', esc(v.canal) + (v.oficial ? ' <span class="tg of">Oficial</span>' : ''), esc(v.lang), esc(v.dur || '—'), esc(v.tema), lnk(v.url, 'ver')]),
        [34, 13, 8, 7, 28, 10], { title: 'Biblioteca de vídeos verificados' });
    case 'glosario':
      return T(['Término', 'En inglés', 'Definición'], D.glosario.map((g) => ['<b>' + esc(g.t) + '</b>', '<i>' + esc(g.en) + '</i>', I(g.d)]), [22, 20, 58], { title: 'Glosario', k: false });
    case 'referencias': {
      const cats = [...new Set(D.referencias.map((r) => r.cat))];
      return nota('Fecha de consulta de todos los enlaces: ' + D.fechaRef + '. Los artículos de soporte de UltiMaker están en inglés.') + cats.map((cat) =>
        T(['Título', 'Autor', 'Descripción', 'Enlace'], D.referencias.filter((r) => r.cat === cat).map((r) => [esc(r.t), esc(r.autor), I(r.desc), lnk(r.url, 'abrir')]), [44, 14, 32, 10], { title: cat })).join('');
    }
    case 'creditos': {
      const ps = Object.values(D.photos).sort((a, b) => a.k.localeCompare(b.k));
      return T(['Imagen', 'Tipo', 'Uso en el manual', 'Crédito', 'Origen'], ps.map((p) => [I(p.cap), esc({ oficial: 'Oficial UltiMaker', foto: 'Licencia libre', captura: 'Captura de Cura', esquema: 'Esquema propio' }[p.tipo] || p.tipo), esc(p.figs.join(', ') || 'Portada / módulo'), esc(p.credito), lnk(p.url, 'origen')]),
        [30, 11, 17, 32, 10], { title: 'Créditos de las imágenes' }) +
        nota('Las imágenes oficiales © UltiMaker se reproducen con fines de formación interna. Antes de distribuir el manual fuera de la institución, solicite autorización a UltiMaker (ver apartado {{ref:1.5}}).');
    }
    default:
      return nota('Módulo «' + b.m + '» disponible en el manual interactivo.');
  }
}

module.exports = { render };
