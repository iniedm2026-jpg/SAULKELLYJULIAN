/* Plantilla del documento impreso (PDF, tamaño carta). Identidad visual del PDF de referencia de la H2S. */
'use strict';
const path = require('path');
const fs = require('fs');

const MESES = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre'];
const fechaLarga = (iso) => { const [y, m, d] = iso.split('-').map(Number); return d + ' de ' + MESES[m - 1] + ' de ' + y; };

function qrSvg(url) {
  if (!url) return '';
  const qrcode = require(path.join(__dirname, '..', '..', '02_Prototipo_Navegable', 'js', 'vendor', 'qrcode.js'));
  const q = qrcode(0, 'Q'); q.addData(url); q.make();
  return q.createSvgTag({ cellSize: 4, margin: 0, scalable: true });
}

const CSS = `
:root{--azul:#0B4F8C;--azul-osc:#0E2A47;--azul-cl:#E8F1FA;--tinta:#1B2430;--gris:#5B6672;--linea:#D5DBE2;--fondo:#F5F7FA;
--rojo:#B3261E;--rojo-cl:#FDECEA;--nar:#B85400;--nar-cl:#FFF1E5;--amb:#8A6100;--amb-cl:#FFF7DD;--verde:#1E7B45;--verde-cl:#E7F5EC;--mor:#6B3FA0;--mor-cl:#F1EAFA}
@page{size:letter;margin:17mm 14mm 18mm 14mm;
 @top-left{content:"ULTIMAKER S5 · Manual de Operación, Mantenimiento Preventivo, Correctivo y Diagnóstico";font:600 7.3pt "Segoe UI",sans-serif;color:#5B6672;vertical-align:bottom;padding-bottom:3mm}
 @top-right{content:"Versión __VER__ · __FECHA__";font:7.3pt "Segoe UI",sans-serif;color:#5B6672;vertical-align:bottom;padding-bottom:3mm}
 @bottom-left{content:"Autoridad del Canal de Panamá · División de Ingeniería · Laboratorio de impresión 3D";font:7.6pt "Segoe UI",sans-serif;color:#5B6672;vertical-align:top;padding-top:4mm}
 @bottom-right{content:"Página " counter(page) " de " counter(pages);font:600 8pt "Segoe UI",sans-serif;color:#0B4F8C;vertical-align:top;padding-top:4mm}}
@page :first{margin:14mm 13mm 14mm 13mm;@top-left{content:none}@top-right{content:none}@bottom-left{content:none}@bottom-right{content:none}}
@page back{margin:14mm 13mm 14mm 13mm;@top-left{content:none}@top-right{content:none}@bottom-left{content:none}@bottom-right{content:none}}
*{box-sizing:border-box}
html{-webkit-print-color-adjust:exact;print-color-adjust:exact}
body{margin:0;font:9pt/1.4 "Segoe UI",system-ui,sans-serif;color:var(--tinta)}
a{color:var(--azul);text-decoration:none}
a.xref{font-weight:600}
p{margin:0 0 5pt}
ul,ol{margin:0 0 5pt;padding-left:15pt}
li{margin:0 0 1.8pt}
b,strong{font-weight:650}
h1,h2,h3,h4{font-family:"Segoe UI Variable Display","Segoe UI",sans-serif;color:var(--azul-osc);break-after:avoid;line-height:1.2}
h2{font-size:14pt;font-weight:700;margin:16pt 0 7pt;padding:0 0 4pt;border-bottom:2pt solid var(--azul);display:flex;gap:8pt;align-items:baseline}
h2 .num{color:var(--azul)}
h3,.h3{font-size:11pt;font-weight:700;margin:11pt 0 4pt;color:var(--azul)}
h4{font-size:9.6pt;font-weight:700;margin:7pt 0 3pt}
.small{font-size:8.1pt}.muted{color:var(--gris)}.lead{font-size:10.4pt;color:#33404D}
.pb{break-after:page}
.tg{display:inline-block;font:700 6.4pt/1 "Segoe UI",sans-serif;letter-spacing:.02em;text-transform:uppercase;padding:1.6pt 3.6pt 1.4pt;border-radius:3pt;vertical-align:1pt;white-space:nowrap;margin-left:4pt}
.tg.of{background:var(--verde-cl);color:var(--verde)}.tg.acp{background:var(--azul-cl);color:var(--azul)}.tg.vf{background:var(--amb-cl);color:var(--amb);border:.6pt solid #E9C66A}.tg.op{background:var(--mor-cl);color:var(--mor)}
/* avisos */
.av{border-left:3.2pt solid;border-radius:0 5pt 5pt 0;padding:5pt 8pt;margin:5pt 0 7pt;break-inside:avoid}
.av .s{display:inline-block;font:800 7.4pt "Segoe UI",sans-serif;letter-spacing:.05em;margin-right:6pt}
.av > b{font-weight:700}
.av p{margin:2pt 0 0}
.av.peligro{border-color:var(--rojo);background:var(--rojo-cl)}.av.peligro .s{color:var(--rojo)}
.av.adv{border-color:var(--nar);background:var(--nar-cl)}.av.adv .s{color:var(--nar)}
.av.prec{border-color:#C99A00;background:var(--amb-cl)}.av.prec .s{color:var(--amb)}
.av.nota{border-color:var(--azul);background:var(--azul-cl)}.av.nota .s{color:var(--azul)}
.av.tip{border-color:var(--verde);background:var(--verde-cl)}.av.tip .s{color:var(--verde)}
/* tablas */
.tbl{margin:4pt 0 8pt}
.tcap{font:600 8.2pt "Segoe UI",sans-serif;color:var(--azul-osc);margin:0 0 2.5pt;break-after:avoid}
table{width:100%;border-collapse:collapse;font-size:8pt;line-height:1.3}
thead{display:table-header-group}
th{background:var(--azul-osc);color:#fff;text-align:left;font-weight:650;padding:3.4pt 5pt;vertical-align:bottom}
td{padding:3pt 5pt;border-bottom:.6pt solid var(--linea);vertical-align:top}
tbody tr:nth-child(even) td{background:var(--fondo)}
tr{break-inside:avoid}
td.k{font-weight:650;color:var(--azul-osc)}
tr.grp td{background:var(--azul-cl)!important;font-weight:700;color:var(--azul);padding-top:3.6pt}
.tbl.sm table{font-size:7.6pt}.tbl.xs table{font-size:7.2pt}.tbl.xs td,.tbl.xs th{padding:2.4pt 4pt}
.tbl.form td{height:17pt;background:#fff!important}
.tbl.form td .blank,.blank{min-height:12pt}
.matriz th{font-size:6.4pt;writing-mode:horizontal-tb}
.dot-ok{color:var(--verde);font-size:9pt}
td p{margin:0}
.kvt{margin:2pt 0 4pt}
.kvt th{background:var(--azul-cl);color:var(--azul-osc);width:24%;font-weight:650;vertical-align:top;border-bottom:.6pt solid #fff;padding:2.6pt 5pt}
.kvt td{padding:2.6pt 5pt}
/* listas y pasos */
ol.pasos{counter-reset:p;list-style:none;padding-left:0;margin:3pt 0 6pt}
ol.pasos > li{counter-increment:p;position:relative;padding-left:18pt;margin-bottom:3pt;break-inside:avoid}
ol.pasos > li::before{content:counter(p);position:absolute;left:0;top:.4pt;width:12.5pt;height:12.5pt;border-radius:50%;background:var(--azul);color:#fff;font:700 7pt/12.5pt "Segoe UI",sans-serif;text-align:center}
ol.pasos > li.nostep{counter-increment:none;padding-left:18pt}
ol.pasos > li.nostep::before{content:none}
ol.pasos ul{margin:2pt 0 0}
.proc{border:.8pt solid var(--linea);border-radius:6pt;padding:7pt 9pt 4pt;margin:4pt 0 9pt;background:#fff}
.proc > h4{margin:0 0 4pt;font-size:10pt;color:var(--azul-osc);display:flex;gap:6pt;align-items:baseline;flex-wrap:wrap}
.proc .pn{font:700 7.4pt "Segoe UI",sans-serif;color:#fff;background:var(--azul);border-radius:3pt;padding:1.5pt 4pt}
.proc .code{font:700 7.4pt "Segoe UI",sans-serif;color:var(--verde);background:var(--verde-cl);border-radius:3pt;padding:1.5pt 4pt}
.proc table.meta{margin:0 0 4pt;font-size:7.8pt}
.proc table.meta th{background:var(--fondo);color:var(--azul-osc);width:22%;padding:2.2pt 5pt;font-weight:650;border-bottom:.6pt solid #fff}
.proc table.meta td{padding:2.2pt 5pt;background:#fff!important}
.res{border-radius:4pt;padding:4pt 7pt;margin:3pt 0;font-size:8.4pt;break-inside:avoid}
.res.ok{background:var(--verde-cl)}.res.no{background:var(--amb-cl)}
.srcs{font-size:7.4pt;color:var(--gris);margin-top:3pt}
ul.chk{list-style:none;padding-left:0;columns:2;column-gap:16pt}
ul.chk li{position:relative;padding-left:14pt;break-inside:avoid}
ul.chk li::before{content:"";position:absolute;left:0;top:2.2pt;width:8pt;height:8pt;border:1pt solid var(--azul);border-radius:2pt;background:#fff}
.chkbox{border:1pt solid #C4D8EC;background:var(--azul-cl);border-radius:6pt;padding:6pt 9pt 3pt;margin:6pt 0 9pt;break-inside:avoid}
.chkbox h4{margin:0 0 4pt;color:var(--azul)}
/* figuras */
figure{margin:0 0 7pt;break-inside:avoid}
figure img{display:block;width:100%;height:auto;border-radius:4pt;border:.6pt solid var(--linea)}
figure.fig{margin:4pt auto 8pt}
figcaption{font-size:7.5pt;color:var(--gris);margin-top:2.5pt;line-height:1.3}
figcaption .src{font-size:6.8pt;color:#7A848F}
.gal{display:grid;gap:7pt;margin:4pt 0 8pt}
.gal.g1{grid-template-columns:1fr;max-width:62%}.gal.g2{grid-template-columns:1fr 1fr}.gal.g3{grid-template-columns:repeat(3,1fr)}.gal.g4{grid-template-columns:repeat(4,1fr)}
.gal figure img{max-height:200pt;object-fit:contain;background:#fff}
.pend{display:flex;gap:9pt;align-items:center;border:1pt dashed #A9B5C2;background:#FAFBFC;border-radius:6pt;padding:7pt 9pt;margin:5pt 0 8pt;font-size:8.2pt;break-inside:avoid}
.pend-ico{flex:0 0 auto;font:700 8pt "Segoe UI",sans-serif;color:var(--azul);border:1pt solid #C4D8EC;background:#fff;border-radius:4pt;padding:9pt 7pt}
.pend-d{color:var(--gris);font-size:7.6pt;margin-top:2pt}
/* rejillas y fichas */
.g2{display:grid;grid-template-columns:1fr 1fr;gap:9pt 14pt}.g3{display:grid;grid-template-columns:repeat(3,1fr);gap:8pt}
.g2>*,.g3>*{min-width:0}
.caja{border:.8pt solid var(--linea);border-radius:6pt;padding:7pt 9pt;break-inside:avoid;background:#fff}
.caja h4{margin-top:0}.caja.az{background:var(--azul-cl);border-color:#C4D8EC}
.fichas{display:grid;grid-template-columns:1fr 1fr;gap:8pt;margin:4pt 0 8pt}
.ficha{border:.8pt solid var(--linea);border-radius:6pt;padding:6pt 8pt;break-inside:avoid;background:#fff;font-size:8pt;margin-bottom:7pt}
.fichas .ficha{margin:0}
.ficha-h{display:flex;gap:6pt;align-items:center;margin-bottom:4pt;color:var(--azul-osc);font-size:9pt;flex-wrap:wrap}
.fn{display:inline-flex;align-items:center;justify-content:center;min-width:15pt;height:15pt;border-radius:50%;background:var(--azul);color:#fff;font:700 7.4pt "Segoe UI",sans-serif;padding:0 3pt}
.fn.pc{border-radius:3pt;background:var(--azul-osc)}
.ficha dl{margin:0;display:block}
.ficha dt{font-weight:650;color:var(--azul-osc);float:left;clear:left;width:58pt}.ficha dd{margin:0 0 1.5pt 62pt}.ficha dd::after{content:"";display:block;clear:left}
.ficha-img{float:right;width:34%;margin:0 0 4pt 7pt;border-radius:4pt;border:.6pt solid var(--linea)}
.dfg{display:grid;grid-template-columns:minmax(0,1fr) 24%;gap:7pt;align-items:start}
.dfg .ficha-img{float:none;width:100%;margin:2pt 0 0}
.tbl.matriz,.tbl.nb,.tbl.form{break-inside:avoid}
.averia .kvt th{width:20%}
h4.dcat{font-size:10.5pt;color:var(--azul);border-bottom:1pt solid var(--linea);padding-bottom:2pt;margin-top:10pt}
.hsg{margin:4pt 0 6pt}
.hswrap{position:relative}
.hswrap img{display:block;width:100%;border-radius:4pt;border:.6pt solid var(--linea)}
.hs{position:absolute;transform:translate(-50%,-50%);width:14pt;height:14pt;border-radius:50%;background:var(--azul);color:#fff;font:700 7pt/14pt "Segoe UI",sans-serif;text-align:center;border:1.2pt solid #fff;box-shadow:0 0 0 .8pt rgba(0,0,0,.35)}
.dg{border:.8pt solid var(--linea);border-radius:6pt;padding:6pt 9pt;margin:0 0 8pt;break-inside:avoid;font-size:8pt}
.dg h4{margin:0 0 4pt;color:var(--azul)}
.dg ul{margin:2pt 0 2pt;padding-left:13pt}
.dg-q > b{color:var(--azul-osc)}
.dg-fin{display:inline;background:var(--verde-cl);border-radius:3pt;padding:0 3pt}
.modnota{margin-top:2pt}
/* capítulo */
.chap{break-before:page}
.ch-hero{display:grid;grid-template-columns:1fr 150pt;gap:14pt;align-items:center;background:linear-gradient(135deg,#0E2A47 0%,#0B4F8C 100%);color:#fff;border-radius:9pt;padding:14pt 16pt;margin-bottom:10pt;break-inside:avoid}
.ch-hero .kick{font:700 7.6pt "Segoe UI",sans-serif;letter-spacing:.12em;text-transform:uppercase;color:#9FD3FF;margin-bottom:5pt}
.ch-hero h1{color:#fff;font-size:21pt;margin:0 0 6pt;font-weight:750;line-height:1.1}
.ch-hero h1 .n{color:#9FD3FF;margin-right:6pt}
.ch-hero p{color:#D9E8F6;margin:0;font-size:9.6pt}
.ch-hero .nivel{display:inline-block;margin-top:7pt;font:600 7.4pt "Segoe UI",sans-serif;background:rgba(255,255,255,.14);border-radius:10pt;padding:2pt 7pt}
.ch-hero img{width:150pt;height:110pt;object-fit:cover;border-radius:6pt;display:block;background:#fff}
.part-band{font:700 8pt "Segoe UI",sans-serif;letter-spacing:.14em;text-transform:uppercase;color:var(--azul);border-bottom:.8pt solid var(--linea);padding-bottom:4pt;margin-bottom:8pt}
.sec{margin-top:4pt}
/* portada */
.cover{height:251mm;display:flex;flex-direction:column}
.cover .top{display:flex;align-items:center;gap:12pt;padding-bottom:9pt;border-bottom:.8pt solid var(--linea)}
.cover .top img{height:32pt}
.cover .top .div{border-left:.8pt solid var(--linea);padding-left:12pt;font-size:8.6pt;color:var(--gris);line-height:1.35}
.cover .top .div b{color:var(--azul-osc);font-size:9.6pt}
.cover .banda{margin-top:14pt;background:linear-gradient(135deg,#0E2A47 0%,#0B4F8C 100%);color:#fff;border-radius:11pt;padding:22pt 22pt 0;display:grid;grid-template-columns:1fr 1fr;gap:10pt;align-items:end;overflow:hidden}
.cover .banda .txt{padding-bottom:22pt}
.cover .kick{font:700 8pt "Segoe UI",sans-serif;letter-spacing:.14em;text-transform:uppercase;color:#9FD3FF;margin-bottom:9pt}
.cover h1{color:#fff;font-size:34pt;font-weight:800;margin:0 0 10pt;line-height:1.02;letter-spacing:.01em}
.cover .sub{font-size:12pt;color:#D9E8F6;line-height:1.35;margin:0}
.cover .banda .prod{width:100%;display:block;border:0;border-radius:0;margin-bottom:0}
.cover .tira{margin-top:10pt;display:grid;grid-template-columns:repeat(3,1fr);gap:8pt}
.cover .tira img{width:100%;height:92pt;object-fit:cover;border-radius:6pt;border:.6pt solid var(--linea);display:block}
.cover .acceso{margin-top:12pt;display:grid;grid-template-columns:1fr 104pt;gap:14pt;align-items:center}
.cover .datos{display:grid;grid-template-columns:1fr 1fr;gap:8pt}
.cover .datos .caja{font-size:8.6pt;padding:6pt 9pt}
.cover .datos .caja h4{margin:0 0 2pt;font-size:8.6pt;color:var(--azul)}
.cover .datos .caja p{margin:0}
.qrbox{width:104pt;height:104pt;background:#fff;border:1.2pt solid #C4D8EC;border-radius:7pt;padding:7pt;display:flex;align-items:center;justify-content:center}
.qrbox svg{width:100%;height:100%;display:block}
.qrbox.vacio{border:1.2pt dashed #A9B5C2;background:#FAFBFC}
.qrbox.vacio span{font:600 7pt "Segoe UI",sans-serif;color:#9AA5B1;text-align:center;letter-spacing:.04em}
.cover .pie{margin-top:auto;font-size:7.4pt;color:var(--gris);border-top:.8pt solid var(--linea);padding-top:7pt;line-height:1.4}
/* índice */
.toc{list-style:none;padding:0;margin:4pt 0 10pt}
.toc li{display:flex;align-items:baseline;gap:6pt;padding:2pt 0;border-bottom:.6pt dotted #B9C3CE;font-size:8.6pt;break-inside:avoid}
.toc li a{color:var(--tinta)}
.toc li.part{border:0;margin-top:8pt;font:700 8pt "Segoe UI",sans-serif;letter-spacing:.12em;text-transform:uppercase;color:var(--azul);break-after:avoid}
.toc li.ch{font-size:9.8pt;font-weight:650;padding-top:4pt;break-after:avoid}
.toc li.ch .n{color:var(--azul);min-width:18pt;font-weight:700}
.toc li.sc{padding-left:24pt;font-size:8.3pt}
.toc li.sc .n{color:var(--gris);min-width:26pt}
.toc li.fm{font-weight:650}
.toc .pg{margin-left:auto;font-weight:700;color:var(--azul);font-variant-numeric:tabular-nums}
/* contraportada */
.back{page:back;break-before:page;height:251mm;display:flex;flex-direction:column;justify-content:space-between;background:linear-gradient(160deg,#0E2A47 0%,#0B4F8C 100%);color:#fff;border-radius:11pt;padding:26pt 24pt}
.back h2{color:#fff;border:0;font-size:26pt;margin:0 0 6pt;display:block}
.back p{color:#D9E8F6}
.back .logo{background:#fff;border-radius:8pt;padding:10pt 12pt;display:inline-block}
.back .logo img{height:34pt;display:block}
.back .fin{display:grid;grid-template-columns:1fr 104pt;gap:16pt;align-items:end}
.back .qrbox{border-color:#fff}
.back .qrbox.vacio{background:rgba(255,255,255,.08);border-color:rgba(255,255,255,.5)}
.back .qrbox.vacio span{color:rgba(255,255,255,.7)}
.back .meta{font-size:8.4pt;color:#C9DCF0;line-height:1.5}
`;

function documento(o) {
  const { chapters, PARTS, DATA, CFG, FOT, PR, esc } = o;
  const inl = PR.inl;
  const IMG = (k) => (FOT[k] ? '../../02_Prototipo_Navegable/assets/images/' + FOT[k].out : '');
  const LOGO = '../../02_Prototipo_Navegable/assets/icons/logo-acp.png';
  const fecha = fechaLarga(CFG.fecha);
  const qr = qrSvg(CFG.url_publicada);
  const qrBox = qr ? '<a class="qrbox" href="' + esc(CFG.url_publicada) + '">' + qr + '</a>' : '<div class="qrbox vacio"><span>ESPACIO<br>RESERVADO<br>PARA EL<br>CÓDIGO QR</span></div>';

  const cover = `<section class="cover" id="portada">
  <div class="top"><img src="${LOGO}" alt="Canal de Panamá"><div class="div"><b>División de Ingeniería</b><br>Laboratorio de impresión 3D</div></div>
  <div class="banda"><div class="txt"><div class="kick">Manual técnico · Versión ${esc(CFG.version)}</div><h1>ULTIMAKER S5</h1>
  <p class="sub">${esc(CFG.subtitulo)}</p></div><img class="prod" src="${IMG('web.producto')}" alt="Impresora UltiMaker S5"></div>
  <div class="tira"><img src="${IMG('web.laboratorio')}" alt="UltiMaker S5 en un entorno de trabajo"><img src="${IMG('um.trasera')}" alt="Vista posterior de la S5"><img src="${IMG('um.printcore_2')}" alt="Inserción de un print core"></div>
  <div class="acceso"><div class="datos">
    <div class="caja"><h4>Organización</h4><p>Autoridad del Canal de Panamá<br>División de Ingeniería · Laboratorio de impresión 3D</p></div>
    <div class="caja"><h4>Elaborado por</h4><p>${esc(CFG.autor)}</p></div>
    <div class="caja"><h4>Versión</h4><p>${esc(CFG.version)}</p></div>
    <div class="caja"><h4>Fecha</h4><p>${fecha}</p></div>
  </div>${qrBox}</div>
  <div class="pie">Equipo: impresora 3D UltiMaker S5 (versiones R1 y R2). Documento de uso interno. Fotografías de portada: imágenes oficiales de producto © UltiMaker; vista posterior y print core: manual oficial de la Ultimaker S5 © UltiMaker. Créditos completos en el capítulo 28.</div>
</section>`;

  const info = `<section id="info" class="pbefore"><h1 class="fmh">Información del documento</h1>
  <div class="tbl"><table><tbody>
  ${[['Título', 'ULTIMAKER S5'], ['Subtítulo', CFG.subtitulo], ['Equipo', 'Impresora 3D UltiMaker S5, versiones R1 y R2 (las diferencias se indican en el texto)'], ['Organización', 'Autoridad del Canal de Panamá · División de Ingeniería · Laboratorio de impresión 3D'],
    ['Elaborado por', CFG.autor], ['Versión', CFG.version], ['Fecha', fecha], ['Idioma', 'Español'], ['Destinatarios', 'Personal de la División de Ingeniería: operadores, técnicos y responsables del laboratorio'],
    ['Clasificación', 'Uso interno'], ['Formatos', 'PDF (este documento) y manual interactivo HTML con el mismo contenido'], ['Fuentes principales', 'Documentación oficial de UltiMaker: manual de instalación y uso (ES, 2018), manual de usuario S3/S5 (EN v2.4) y artículos del centro de soporte (consultados el 3 de diciembre de 2026)']]
    .map((r) => '<tr><td class="k" style="width:28%">' + r[0] + '</td><td>' + esc(r[1]) + '</td></tr>').join('')}
  </tbody></table></div>
  <h3>Control de versiones</h3>
  <div class="tbl"><table><thead><tr><th style="width:12%">Versión</th><th style="width:18%">Fecha</th><th style="width:22%">Autor</th><th>Descripción del cambio</th></tr></thead><tbody>
  <tr><td><b>${esc(CFG.version)}</b></td><td>${esc(CFG.fecha)}</td><td>${esc(CFG.autor)}</td><td>Primera edición: 28 capítulos, manual interactivo, calendario y registro de mantenimiento.</td></tr>
  <tr><td>&nbsp;</td><td></td><td></td><td></td></tr><tr><td>&nbsp;</td><td></td><td></td><td></td></tr></tbody></table></div>
  <h3>Revisión y aprobación</h3>
  <div class="tbl form"><table><thead><tr><th style="width:22%">Función</th><th style="width:30%">Nombre</th><th style="width:28%">Firma</th><th>Fecha</th></tr></thead><tbody>
  <tr><td>Revisado por</td><td></td><td></td><td></td></tr><tr><td>Aprobado por</td><td></td><td></td><td></td></tr></tbody></table></div>
  <div class="g2" style="margin-top:8pt">
   <div class="caja az"><h4>Alcance</h4><p>Operación, mantenimiento preventivo y correctivo, diagnóstico y gestión de la UltiMaker S5 del laboratorio. No sustituye la documentación oficial de UltiMaker: ante una diferencia, prevalece la documentación oficial más reciente.</p></div>
   <div class="caja az"><h4>Derechos de las imágenes</h4><p>Las imágenes oficiales © UltiMaker se usan con fines de formación interna. Antes de distribuir este documento fuera de la institución, solicite autorización (apartado <a href="#s-1.5">1.5</a>). Créditos completos en el capítulo 28.</p></div>
  </div></section>`;

  const tocRows = ['<li class="fm"><a href="#guia">Guía rápida</a><span class="pg" data-id="guia">0</span></li>'];
  PARTS.forEach((p) => {
    tocRows.push('<li class="part">Parte ' + p.id + ' · ' + esc(p.titulo) + '</li>');
    p.caps.forEach((n) => {
      const { c, secs } = chapters[n - 1];
      tocRows.push('<li class="ch"><span class="n">' + n + '</span><a href="#c-' + n + '">' + esc(c.titulo) + '</a><span class="pg" data-id="c-' + n + '">0</span></li>');
      secs.forEach(({ s }) => tocRows.push('<li class="sc"><span class="n">' + s.id + '</span><a href="#s-' + s.id + '">' + esc(s.t) + '</a><span class="pg" data-id="s-' + s.id + '">0</span></li>'));
    });
  });
  const toc = '<section id="contenido" class="pbefore"><h1 class="fmh">Contenido</h1><ol class="toc">' + tocRows.join('') + '</ol></section>';

  const quick = [['Cargar o cambiar material', '7.1'], ['Cambiar un print core', '10.3'], ['Nivelar la placa', '11.2'], ['Calibrar XY', '11.4'], ['Preparar una pieza en Cura', '12.9'], ['Antes de imprimir', '13.1'],
    ['Retirar la pieza y el soporte', '13.4'], ['Limpiar la placa de vidrio', '15.2'], ['Limpieza interior del print core', '10.6'], ['El alimentador no empuja', '8.5'], ['Código de error en pantalla', '20.2'],
    ['Diagnosticar un problema', '19.2'], ['Defecto en la pieza', '18.2'], ['Qué mantenimiento toca', '16.1'], ['Anotar un mantenimiento', '25.2'], ['Emergencias', '4.7']];
  const guia = `<section id="guia" class="pbefore"><h1 class="fmh">Guía rápida</h1>
  <p class="lead">Este manual reúne en 28 capítulos todo lo necesario para operar, mantener y diagnosticar la UltiMaker S5 del laboratorio. Use el índice o los accesos directos de esta página; los números azules son enlaces.</p>
  <div class="g2"><div>
   <h3>Accesos directos</h3><div class="tbl"><table><thead><tr><th>Necesito…</th><th style="width:22%">Apartado</th></tr></thead><tbody>
   ${quick.map((q) => '<tr><td>' + q[0] + '</td><td><a class="xref" href="#s-' + q[1] + '">' + q[1] + '</a></td></tr>').join('')}</tbody></table></div>
  </div><div>
   <h3>Palabras de señal</h3>
   <div class="av peligro"><span class="s">PELIGRO</span>Situación que, si no se evita, causará lesiones graves o la muerte.</div>
   <div class="av adv"><span class="s">ADVERTENCIA</span>Situación que, si no se evita, podría causar lesiones graves.</div>
   <div class="av prec"><span class="s">PRECAUCIÓN</span>Situación que podría causar lesiones leves o daños al equipo.</div>
   <div class="av tip"><span class="s">RECOMENDACIÓN</span>Buena práctica que mejora el resultado o evita problemas.</div>
   <div class="av nota"><span class="s">INFORMACIÓN</span>Dato útil para entender o completar una tarea.</div>
   <h3>Quién puede intervenir</h3>
   <div class="tbl"><table><tbody><tr><td class="k">Operador</td><td>Uso, limpiezas, cambios de material y print core, calibraciones guiadas.</td></tr>
   <tr><td class="k">Técnico</td><td>Desmontajes documentados (alimentadores, tubos, cubiertas, correas), firmware.</td></tr>
   <tr><td class="k">Servicio técnico</td><td>Electrónica, fuente de alimentación, motores y reparaciones internas.</td></tr></tbody></table></div>
   <h3>Origen de los datos</h3>
   <p class="small"><span class="tg of">Oficial</span> documentación de UltiMaker · <span class="tg acp">Laboratorio</span> recomendación propia del laboratorio · <span class="tg vf">Por verificar</span> dato que debe confirmarse en el equipo.</p>
  </div></div></section>`;

  const body = chapters.map(({ c, secs }) => {
    const p = PARTS.find((x) => x.caps.includes(c.n));
    const first = p.caps[0] === c.n;
    return '<section class="chap" id="c-' + c.n + '">' + (first ? '<div class="part-band">Parte ' + p.id + ' · ' + esc(p.titulo) + '</div>' : '') +
      '<header class="ch-hero"><div><div class="kick">Capítulo ' + c.n + ' · Parte ' + p.id + '</div><h1><span class="n">' + c.n + '.</span>' + esc(c.titulo) + '</h1><p>' + esc(c.resumen) + '</p><span class="nivel">Nivel: ' + esc(c.nivel) + '</span></div>' +
      (FOT[c.portada] ? '<img src="' + IMG(c.portada) + '" alt="">' : '') + '</header>' +
      secs.map(({ s, html }) => '<section class="sec" id="s-' + s.id + '"><h2><span class="num">' + s.id + '</span> ' + esc(s.t) + '</h2>' + html + '</section>').join('\n') + '</section>';
  }).join('\n');

  const back = `<section class="back" id="contraportada"><div><div class="logo"><img src="${LOGO}" alt="Canal de Panamá"></div></div>
  <div><h2>ULTIMAKER S5</h2><p style="font-size:12pt">${esc(CFG.subtitulo)}</p></div>
  <div class="fin"><div class="meta">Autoridad del Canal de Panamá<br>División de Ingeniería · Laboratorio de impresión 3D<br>Elaborado por ${esc(CFG.autor)} · Versión ${esc(CFG.version)} · ${fecha}<br>Documento de uso interno.</div>${qrBox}</div></section>`;

  const css = CSS.replace('__VER__', CFG.version).replace('__FECHA__', fecha) + '.pbefore{break-before:page}.fmh{font-size:18pt;margin:0 0 10pt;padding-bottom:5pt;border-bottom:2.4pt solid var(--azul)}';
  return '<!doctype html><html lang="es"><head><meta charset="utf-8"><title>ULTIMAKER S5 — ' + esc(CFG.subtitulo) + '</title><style>' + css + '</style></head><body>' +
    cover + info + toc + guia + body + back + '</body></html>';
}

module.exports = { documento, fechaLarga };
