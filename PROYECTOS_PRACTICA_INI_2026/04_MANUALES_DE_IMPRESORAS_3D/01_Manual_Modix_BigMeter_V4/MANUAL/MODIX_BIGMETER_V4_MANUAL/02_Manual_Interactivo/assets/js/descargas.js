/* Manual Modix BIG-Meter V4 · Descargas: macros oficiales de Modix (datos en data/descargas.js).
   Los archivos solo se descargan o se muestran; el manual no los envía a la impresora. */
(function () {
  'use strict';
  var M = window.MDX, esc = M.esc, I = M.icon;
  if (!M.descargas) return;
  var meta = M.descargasMeta || {};
  var NIVEL = { OPERADOR: ['Operador', 'green'], TECNICO: ['Técnico autorizado', 'orange'] };
  var RIESGO = { bajo: 'Bajo', medio: 'Medio', alto: 'Alto' };
  var kb = function (b) { return b < 1024 ? b + ' B' : (b / 1024).toFixed(1).replace('.', ',') + ' KB'; };
  var href = function (f) { return f.split('/').map(encodeURIComponent).join('/'); };

  function ver(d) {
    M.modal({ title: d.n, size: 'lg', body:
      '<p class="muted" style="margin-top:0">' + esc(d.g) + ' · ' + kb(d.b) + (d.ver ? ' · Modix ' + esc(d.ver) : '') + ' · SHA-256 <code style="word-break:break-all">' + d.sha + '</code></p>' +
      M.callout('nota', 'Contenido de solo lectura. El manual no envía este archivo a la impresora: la instalación la hace el técnico desde Duet Web Control.') +
      '<pre class="code-view" style="max-height:55vh;overflow:auto;white-space:pre;font-size:.8rem;background:var(--surface-2);border:1px solid var(--line);border-radius:8px;padding:12px">' + esc(d.txt) + '</pre>' +
      '<div class="btn-row"><a class="btn primary" href="' + href(d.f) + '" download="' + esc(d.n) + '">' + I('download', 'sm') + ' Descargar</a><button class="btn" data-copy-txt>' + I('copy', 'sm') + ' Copiar texto</button></div>' });
    var b = document.querySelector('.modal [data-copy-txt]'); if (b) b.addEventListener('click', function () { M.copy(d.txt, b); });
  }

  M.route(/^\/descargas$/, function (main) {
    var grupos = []; M.descargas.forEach(function (d) { if (grupos.indexOf(d.g) < 0) grupos.push(d.g); });
    var f = { g: '', q: '' };
    main.innerHTML = '<div class="page wide">' + M.crumbs([['Descargas de Modix']]) +
      '<div class="page-head"><div class="kicker">' + I('download', 'sm') + ' Archivos oficiales</div><h1>Descargas de Modix: macros V3-V4 IDEX</h1>' +
      '<p class="lead">Paquete oficial «V3-V4 IDEX Macros» de Modix: ' + M.descargas.length + ' macros de RepRapFirmware, copiadas sin cambios, para consultar, comparar o reponer las de la impresora. ' + M.tag('MODIX') + '</p>' +
      '<div class="head-actions"><a class="btn primary" href="' + href(meta.zip) + '" download>' + I('download', 'sm') + ' Descargar todo (ZIP, ' + kb(meta.zipBytes) + ')</a></div></div>' +
      M.callout('advertencia', 'Instalar o reemplazar macros es tarea del **técnico autorizado** {TEC}. Antes: respalde la carpeta `/macros` (DWC › Files › Macros › Download as ZIP) y compare con las macros instaladas. Varias macros usan variables globales (`global.idex`, `global.printheads`, `global.networking`) que definen los archivos de configuración de Modix de la misma versión; si no coinciden, la macro falla o se comporta distinto. Que este paquete corresponda a la configuración instalada en la BIG-Meter V4 de la ACP está {VERIFICAR}.', 'Antes de instalar') +
      M.callout('peligro', 'Las macros marcadas con riesgo **alto** quitan protecciones (extrusión en frío, movimientos sin referencia), ajustan calentadores (PID) o mueven la máquina en la puesta en marcha. Ejecútelas solo con la máquina supervisada y siguiendo el capítulo correspondiente.') +
      M.callout('nota', 'No se incluyen ' + (meta.excluidos || []).length + ' archivos del paquete original: ' + (meta.excluidos || []).map(function (x) { return '«' + x.n.split('/').pop() + '» (' + x.motivo.replace(/\.$/, '') + ')'; }).join('; ') + '. El manual no publica credenciales ni direcciones de red y no promueve crear redes inalámbricas no autorizadas {ACP}.') +
      '<div class="toolbar"><div class="search-box">' + I('search', 'sm') + '<input class="input" id="dq" type="search" placeholder="Buscar macro" aria-label="Buscar macro"></div></div>' +
      '<div class="chips" id="dc"><button class="chip active" data-v="">Todas (' + M.descargas.length + ')</button>' + grupos.map(function (g) { return '<button class="chip" data-v="' + esc(g) + '">' + esc(g) + '</button>'; }).join('') + '</div>' +
      '<div id="dl"></div>' +
      '<p class="muted" style="font-size:.8rem;margin-top:18px">© Modix Modular Technologies Ltd. Uso interno de capacitación y mantenimiento; no redistribuir públicamente sin autorización de Modix. SHA-256 del ZIP: <code style="word-break:break-all">' + esc(meta.zipSha || '') + '</code>. ' +
      'Ver también: <a href="#/cap/archivos/macros">Macros de Modix</a> y <a href="#/cap/idex">calibración IDEX</a>.</p></div>';
    function draw() {
      var q = M.norm(f.q), html = '';
      grupos.forEach(function (g) {
        var L = M.descargas.filter(function (d) { return (!f.g || d.g === f.g) && d.g === g && (!q || M.norm(d.n + ' ' + d.d).indexOf(q) >= 0); });
        if (!L.length) return;
        html += '<h2 class="dl-g" style="margin-top:22px">' + esc(g) + ' <span class="muted" style="font-size:.85rem;font-weight:500">· ' + L.length + '</span></h2><div class="tbl-wrap"><table class="tbl"><thead><tr><th>Macro</th><th>Para qué sirve</th><th>Quién</th><th>Riesgo</th><th>Tamaño</th><th></th></tr></thead><tbody>' +
          L.map(function (d) {
            var nv = NIVEL[d.aut] || NIVEL.TECNICO;
            return '<tr><td><b>' + esc(d.n) + '</b>' + (d.ver ? '<span class="act-s">Modix ' + esc(d.ver) + '</span>' : '') + '</td><td>' + esc(d.d) + '</td><td><span class="badge ' + nv[1] + '">' + nv[0] + '</span></td>' +
              '<td><span class="risk-lbl ' + d.r + '">' + RIESGO[d.r] + '</span></td><td style="white-space:nowrap">' + kb(d.b) + '</td>' +
              '<td style="white-space:nowrap"><button class="btn sm" data-ver="' + d.id + '">' + I('eye', 'sm') + ' Ver</button> <a class="btn sm" href="' + href(d.f) + '" download="' + esc(d.n) + '" aria-label="Descargar ' + esc(d.n) + '">' + I('download', 'sm') + '</a></td></tr>';
          }).join('') + '</tbody></table></div>';
      });
      M.$('#dl', main).innerHTML = html || '<div class="empty-state">Sin resultados.</div>';
    }
    M.$('#dq', main).addEventListener('input', function (e) { f.q = e.target.value; draw(); });
    M.$('#dc', main).addEventListener('click', function (e) { var b = e.target.closest('.chip'); if (!b) return; f.g = b.dataset.v; M.$$('.chip', M.$('#dc', main)).forEach(function (c) { c.classList.toggle('active', c === b); }); draw(); });
    main.addEventListener('click', function (e) { var b = e.target.closest('[data-ver]'); if (!b) return; var d = M.descargas.find(function (x) { return x.id === b.dataset.ver; }); if (d) ver(d); });
    draw();
    var p = M.params(); if (p.m) { var d = M.descargas.find(function (x) { return x.id === p.m; }); if (d) setTimeout(function () { ver(d); }, 40); }
  });
})();
