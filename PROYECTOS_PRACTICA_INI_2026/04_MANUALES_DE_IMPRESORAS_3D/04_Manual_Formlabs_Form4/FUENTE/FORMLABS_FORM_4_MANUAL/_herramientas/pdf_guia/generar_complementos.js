/* Genera los HTML de los documentos imprimibles complementarios (se convierten a PDF con generar_complementos.py):
     calendario.html  → 05_PDF/Calendario_Mantenimiento.pdf   (carta horizontal)
     checklists.html  → 05_PDF/Checklist_Operacion.pdf        (carta vertical)
     formatos.html    → 05_PDF/Formatos_Registro.pdf          (carta horizontal: bitácora, inventario, control de tanques)
   Todo el contenido sale de los datos verificados de 02_Manual_Interactivo/data. Sin enlaces ni QR hacia el manual web.
   Uso: node generar_complementos.js */
const fs = require('fs'), path = require('path');
const VERSION = '1.0', FECHA = 'Diciembre de 2026';
const AQUI = __dirname, APP = path.resolve(AQUI, '..', '..', '02_Manual_Interactivo');
global.window = {};
['chapters', 'guias', 'maintenance', 'modules', 'materials'].forEach((f) => { eval(fs.readFileSync(path.join(APP, 'data', f + '.js'), 'utf8')); });
const F = window.FL4;

const esc = (s) => String(s == null ? '' : s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const TAG = { oficial: '', SDS: ['sds', 'SDS'], TDS: ['tds', 'TDS'], ACP: ['acp', 'Recomendación ACP'], opcional: ['op', 'Opcional'], verificar: ['vf', 'Por verificar'], tecnico: ['tec', 'Técnico autorizado'] };
const tg = (s) => esc(s).replace(/\s*\[(oficial|SDS|TDS|ACP|opcional|verificar|tecnico)([^\]]*)\]\.?/g, (m, k) => { const t = TAG[k]; return t ? ' <span class="tg ' + t[0] + '">' + t[1] + '</span>' : ''; });
const plain = (s) => String(s || '').replace(/\s*\[(oficial|SDS|TDS|ACP|opcional|verificar|tecnico)[^\]]*\]\.?/g, '').trim();
const LOGO_ACP = '../../02_Manual_Interactivo/assets/img/marca/logo-acp.png', LOGO_FL = '../../02_Manual_Interactivo/assets/img/marca/formlabs-logo-negro.svg';

const baseCss = fs.readFileSync(path.join(AQUI, 'estilo_guia.css'), 'utf8');
const pageCss = (titulo, horizontal) => '@page{size:letter' + (horizontal ? ' landscape' : '') + '; margin:13mm 12mm 15mm 12mm;' +
  '@top-left{content:"' + titulo + '"} @top-right{content:"Formlabs Form 4 · Versión ' + VERSION + ' · Material de consulta interna"}' +
  '@bottom-left{content:"División de Ingeniería · Autoridad del Canal de Panamá"} @bottom-right{content:"Página " counter(page) " de " counter(pages)}}' +
  '@page :first{margin:13mm 12mm 15mm 12mm; @top-left{content:none} @top-right{content:none}' +
  '@bottom-left{content:"División de Ingeniería · Autoridad del Canal de Panamá"} @bottom-right{content:"Página " counter(page) " de " counter(pages)}}';
const extraCss = `
.dh{display:flex; align-items:center; gap:11pt; padding-bottom:7pt; border-bottom:2.4pt solid var(--amb); margin-bottom:8pt}
.dh img{height:26pt} .dh img.fl{height:12pt}
.dh .div{border-left:.8pt solid var(--linea); padding-left:10pt; font-size:7.8pt; color:var(--gris); line-height:1.3; white-space:nowrap}
.dh .lg span{white-space:nowrap}
body.v .dh h1{font-size:14pt} body.v .dh .st{font-size:7.4pt}
.dh .div b{color:var(--negro); font-size:8.6pt}
.dh .tt{margin-left:auto; text-align:right}
.dh h1{font-size:17pt; margin:0; font-weight:780; letter-spacing:-.01em}
.dh .st{font-size:8pt; color:var(--gris); margin-top:2pt}
.dh .lg{display:flex; flex-direction:column; align-items:flex-end; gap:5pt; margin-left:12pt; padding-left:12pt; border-left:.8pt solid var(--linea)}
.campos{display:grid; gap:5pt 10pt; margin:0 0 8pt; font-size:8pt}
.campos div{border-bottom:.8pt solid #8E939A; padding:9pt 0 1.5pt; color:var(--gris); white-space:nowrap}
.campos div b{color:var(--negro); font-weight:650}
.c4{grid-template-columns:repeat(4,1fr)} .c3{grid-template-columns:repeat(3,1fr)} .c6{grid-template-columns:repeat(6,1fr)}
.ley{font-size:7.4pt; line-height:2; color:var(--graf); margin:0 0 6pt}
.ley > span{white-space:nowrap; margin-right:8pt}
.ley b{margin-left:4pt}
.ley b{font-weight:700; color:var(--amb-txt)}
.ley .cod{display:inline-grid; place-items:center; width:12pt; height:12pt; border-radius:3pt; background:var(--graf); color:var(--amb-br); font:750 7pt "Segoe UI",sans-serif; margin-right:3pt}
table.forma{font-size:7.2pt; table-layout:fixed}
table.forma th{font-size:6.9pt; padding:3pt 3pt; line-height:1.15; vertical-align:middle}
table.forma td{padding:2.3pt 3pt; vertical-align:top}
table.forma td.w{background:#fff!important; border-left:.6pt solid var(--linea); height:16pt}
table.forma tbody tr:nth-child(even) td.w{background:#FBFBFC!important}
table.blanco td{height:21pt; border:.6pt solid #B9BDC3; background:#fff!important}
table.blanco tbody tr:nth-child(even) td{background:#FAFAFB!important}
table.chkt td{font-size:8.2pt; padding:4pt 5pt; vertical-align:middle}
table.chkt td.n{width:5%; color:var(--amb-osc); font-weight:750; text-align:center}
table.chkt td.bx{width:6.5%; text-align:center; font-size:11pt; color:#6E737A; background:#fff!important; border-left:.6pt solid var(--linea)}
table.chkt td.ob{width:22%; background:#fff!important; border-left:.6pt solid var(--linea)}
table.chkt th.c{text-align:center}
.firmas{display:grid; grid-template-columns:1fr 1fr 1fr; gap:18pt; margin-top:20pt; font-size:7.8pt; color:var(--gris)}
.firmas div{border-top:.8pt solid #6E737A; padding-top:3pt; text-align:center}
.pag{break-before:page}
.nota{font-size:7.4pt; color:var(--gris); margin:4pt 0 0}
.chk-h{display:flex; align-items:baseline; gap:8pt; margin:0 0 6pt}
.chk-h h2{flex:1; margin:0}
.chk-h .n{font:750 8pt "Segoe UI",sans-serif; color:var(--amb-txt); white-space:nowrap}
.pie-doc{margin-top:8pt; font-size:7pt; color:var(--gris); border-top:.6pt solid var(--linea); padding-top:4pt}
`;
const head = (titulo, sub) => '<div class="dh"><img src="' + LOGO_ACP + '" alt="Canal de Panamá"><div class="div"><b>División de Ingeniería</b><br>Autoridad del Canal de Panamá</div>' +
  '<div class="tt"><h1>' + esc(titulo) + '</h1><div class="st">' + esc(sub) + '</div></div><div class="lg"><img class="fl" src="' + LOGO_FL + '" alt="Formlabs"><span class="small muted">Versión ' + VERSION + ' · ' + FECHA + '</span></div></div>';
const doc = (titulo, horizontal, body) => '<!doctype html><html lang="es"><head><meta charset="utf-8"><title>' + esc(titulo) + '</title><meta name="author" content="División de Ingeniería">' +
  '<style>' + baseCss + pageCss(titulo, horizontal) + extraCss + '</style></head><body' + (horizontal ? '' : ' class="v"') + '>' + body + '</body></html>';
const PIE = '<div class="pie-doc">Formato elaborado a partir de la documentación oficial de Formlabs para la generación Form 4. No constituye aprobación institucional ni del fabricante; ante discrepancias prevalece la documentación oficial vigente. Las recomendaciones ACP son propuestas pendientes de aprobación. No registre direcciones IP, contraseñas, nombres de red ni números de serie.</div>';
const blancas = (cab, n, anchos) => '<table class="forma blanco"><colgroup>' + anchos.map((w) => '<col style="width:' + w + '%">').join('') + '</colgroup><thead><tr>' + cab.map((c) => '<th>' + c + '</th>').join('') + '</tr></thead><tbody>' +
  Array.from({ length: n }, () => '<tr>' + cab.map(() => '<td></td>').join('') + '</tr>').join('') + '</tbody></table>';

/* ---------- 1. Calendario de mantenimiento ---------- */
const GN = { 'entre-impresiones': 'Entre impresiones', 'cambio-resina': 'Al cambiar de resina', periodica: 'Periódica', uso: 'Según uso o desgaste (consumibles)', incidental: 'Incidental (según evento)', area: 'Área de trabajo', almacenamiento: 'Almacenamiento de resinas' };
const CRIT = { evento: 'Evento', fecha: 'Fecha', desgaste: 'Desgaste / inspección', uso: 'Uso' };
let filas = '', nAct = 0, nAcp = 0, nTec = 0;
Object.keys(GN).forEach((g) => {
  const xs = F.maintActivities.filter((m) => m.g === g); if (!xs.length) return;
  filas += '<tr class="grp"><td colspan="11">' + esc(GN[g]) + ' (' + xs.length + ')</td></tr>';
  xs.forEach((m) => {
    nAct++; if (m.fuente === 'acp') nAcp++; if (/T[ée]cnico/.test(m.autorizacion)) nTec++;
    const gu = m.guia && F.guias[m.guia];
    filas += '<tr><td class="k">' + esc(m.comp) + '</td><td>' + tg(m.nombre) + '</td><td>' + esc(plain(m.frecuencia)) + '<span class="da">Criterio: ' + esc(CRIT[m.criterio] || m.criterio) + '</span></td>' +
      '<td>' + (m.fuente === 'acp' ? '<span class="tg acp">ACP</span>' : 'Oficial') + '</td><td>' + (/T[ée]cnico/.test(m.autorizacion) ? '<span class="tg tec">Técnico</span>' : 'Operador') + '</td>' +
      '<td class="small">' + (gu ? esc(gu.t) : '') + (m.cap ? '<span class="da">Cap. ' + m.cap + '</span>' : '') + '</td>' +
      '<td class="w"></td><td class="w"></td><td class="w"></td><td class="w"></td><td class="w"></td></tr>';
  });
});
const cal = head('Calendario de mantenimiento', 'Formlabs Form 4 · Form Wash · Form Cure · Formato imprimible') +
  '<div class="campos c4"><div><b>Equipo (identificador interno):</b></div><div><b>Ubicación:</b></div><div><b>Periodo:</b></div><div><b>Responsable:</b></div></div>' +
  '<div class="ley"><b>Fuente:</b> Oficial = programa de mantenimiento de Formlabs · <span class="tg acp">ACP</span> = propuesta institucional pendiente de aprobación' +
  '&nbsp;&nbsp;<b>Estado:</b><span><span class="cod">A</span>Al día</span><span><span class="cod">P</span>Próximo a vencer</span><span><span class="cod">V</span>Vencido</span><span><span class="cod">I</span>Pendiente de inspección</span><span><span class="cod">S</span>Requiere servicio técnico</span></div>' +
  '<div class="av nota"><span class="s">CRITERIO</span>Tanques, mezcladores, plataformas y cartuchos se controlan por uso, desgaste o evento según las guías oficiales, no por una fecha de vencimiento inventada ni por una vida útil universal. Las tareas marcadas <span class="tg tec">Técnico</span> no deben realizarlas los operadores.</div>' +
  '<table class="forma mant"><colgroup><col style="width:8.5%"><col style="width:20%"><col style="width:12%"><col style="width:5%"><col style="width:6%"><col style="width:12.5%"><col style="width:7%"><col style="width:7%"><col style="width:7%"><col style="width:4%"><col style="width:11%"></colgroup>' +
  '<thead><tr><th>Componente</th><th>Actividad</th><th>Frecuencia</th><th>Fuente</th><th>Autoriz.</th><th>Procedimiento (guía)</th><th>Última ejecución</th><th>Próxima revisión</th><th>Responsable</th><th>Est.</th><th>Observaciones</th></tr></thead><tbody>' + filas + '</tbody></table>' +
  '<section class="pag"><h2>Registro de ejecución</h2><p class="intro">Anote cada tarea realizada. Para consumibles, indique el tanque, mezclador, plataforma o cartucho con su identificador interno (no use números de serie). Resultado: Correcto · Con observaciones · Requiere servicio técnico.</p>' +
  blancas(['Fecha', 'Actividad', 'Componente / identificador interno', 'Responsable', 'Resultado', 'Observaciones, piezas sustituidas'], 18, [9, 24, 16, 12, 12, 27]) + PIE + '</section>';
fs.writeFileSync(path.join(AQUI, 'calendario.html'), doc('Calendario de mantenimiento — Formlabs Form 4', true, cal), 'utf8');

/* ---------- 2. Listas de verificación de operación ---------- */
const CK = F.checklists, CKK = Object.keys(CK);
const ckCampos = { 'antes-imprimir': ['Fecha', 'Operador', 'Proyecto / pieza', 'Resina y versión', 'Tanque (ID interno)', 'Plataforma'], 'despues-imprimir': ['Fecha', 'Operador', 'Proyecto / pieza', 'Resina y versión', 'Tanque (ID interno)', 'Resultado'],
  'lavado-curado': ['Fecha', 'Operador', 'Proyecto / pieza', 'Resina y versión', 'Lavado (equipo · solvente · min)', 'Curado (equipo · min · °C)'], seguridad: ['Fecha', 'Responsable del área', 'Área / ubicación', 'Turno', 'SDS revisadas', 'Observaciones'] };
const ckl = CKK.map((k, i) => {
  const C = CK[k];
  return '<section' + (i ? ' class="pag"' : '') + '>' + (i ? '' : head('Listas de verificación de operación', 'Formlabs Form 4 · Antes de imprimir · Después de imprimir · Lavado y curado · Seguridad') +
    '<p class="intro">Imprima la lista que corresponda y márquela en cada trabajo. Sí = cumple · No = no cumple (no continúe hasta corregir o consultar al responsable) · N/A = no aplica. Los tiempos y temperaturas de lavado y curado se toman siempre de la tabla oficial del material.</p>') +
    '<div class="chk-h"><h2><span class="num">' + (i + 1) + '.</span> ' + esc(C.t) + '</h2><span class="n">' + C.items.length + ' puntos</span></div>' +
    '<div class="campos c3">' + (ckCampos[k] || ckCampos['antes-imprimir']).map((c) => '<div><b>' + esc(c) + ':</b></div>').join('') + '</div>' +
    '<table class="chkt"><thead><tr><th>#</th><th>Verificación</th><th class="c">Sí</th><th class="c">No</th><th class="c">N/A</th><th>Observación</th></tr></thead><tbody>' +
    C.items.map((it, j) => '<tr><td class="n">' + (j + 1) + '</td><td>' + tg(it) + '</td><td class="bx">☐</td><td class="bx">☐</td><td class="bx">☐</td><td class="ob"></td></tr>').join('') + '</tbody></table>' +
    '<p class="nota">' + esc(C.nota) + '</p>' +
    (k === 'seguridad' ? '<div class="av peligro"><span class="s">PELIGRO</span>Nunca limpie la piel con IPA: use agua y jabón. No vierta resina ni solvente por el desagüe. La resina curada parcialmente y los residuos contaminados se gestionan según la SDS y la normativa aplicable.</div>' : '') +
    '<div class="firmas"><div>Operador</div><div>Supervisor / responsable</div><div>Fecha y hora</div></div>' + PIE + '</section>';
}).join('');
fs.writeFileSync(path.join(AQUI, 'checklists.html'), doc('Listas de verificación de operación — Formlabs Form 4', false, ckl), 'utf8');

/* ---------- 3. Formatos de registro: bitácora, inventario, control de tanques ---------- */
const fmt = head('Formatos de registro', 'Formlabs Form 4 · Bitácora · Inventario de resinas · Control de tanques') +
  '<p class="intro">Versión en papel de los registros locales del manual interactivo (los datos del manual se guardan solo en el navegador de cada equipo y no se sincronizan entre computadoras). Use identificadores internos para tanques y plataformas; no registre números de serie, direcciones IP, contraseñas ni nombres de red.</p>' +
  '<h2><span class="num">1.</span> Bitácora de impresiones y mantenimiento</h2>' +
  '<div class="ley"><b>Resultado:</b> Exitosa · Exitosa con observaciones · Parcial · Fallida · Mantenimiento &nbsp; <b>Consumo:</b> estimado según PreForm &nbsp; <b>Lavado y curado:</b> según la tabla oficial del material</div>' +
  blancas(['Fecha', 'Proyecto / pieza', 'Resina y versión', 'Capa (mm)', 'Impresión (h)', 'Consumo (mL)', 'Tanque', 'Plataforma', 'Operador', 'Resultado', 'Lavado: equipo · solvente · min', 'Curado: equipo · min · °C', 'Incidencias, mantenimiento y observaciones'], 13, [6.5, 11, 9, 4.5, 5, 5, 5.5, 6.5, 7, 7, 9.5, 8.5, 15]) +
  '<section class="pag"><h2><span class="num">2.</span> Inventario de resinas</h2>' +
  '<div class="ley"><b>Estado:</b> Sin abrir · En uso · Próximo a vencer · Vencido · En cuarentena · Agotado · Desechado &nbsp; <b>Vencimiento:</b> según la etiqueta del cartucho &nbsp; <b>Cantidad:</b> registro manual (el manual no lee los sensores de la impresora)</div>' +
  blancas(['Resina', 'Versión', 'Color', 'Código de lote', 'Recepción', 'Apertura', 'Vencimiento', 'Cantidad estimada (mL)', 'Tanque asignado', 'Ubicación', 'Estado', 'Observaciones'], 15, [11, 5.5, 7, 9, 7, 7, 7, 7, 7.5, 9, 8, 15]) +
  '<p class="nota">Almacene los cartuchos según la SDS y las indicaciones del fabricante. El umbral de 60 días para «próximo a vencer» que usa el manual interactivo es una recomendación ACP propuesta.</p></section>' +
  '<section class="pag"><h2><span class="num">3.</span> Control de tanques</h2>' +
  '<div class="ley"><b>Estado:</b> Disponible · En uso · Pendiente de limpieza · Pendiente de inspección · Dañado · Retirado &nbsp; <b>Película:</b> Sin daños visibles · Marcas o turbidez leves · Daño visible (no usar) &nbsp; <b>Mezclador:</b> Correcto · Requiere limpieza · Dañado</div>' +
  blancas(['Identificador interno', 'Material asignado', 'Instalación', 'Primer uso', 'Horas', 'Capas', 'Impre-siones', 'Película', 'Bandas / zonas de desgaste', 'Mezclador', 'Última inspección', 'Última limpieza', 'Estado', 'Sustitución o retiro', 'Observaciones'], 14, [7, 8.5, 6, 6, 4.5, 4.5, 5, 7, 7, 6.5, 6.5, 6.5, 6.5, 6, 12.5]) +
  '<div class="av nota"><span class="s">NOTA</span>La vida útil del tanque depende del uso, del material y del estado de la película. Formlabs no establece un número universal de impresiones: el reemplazo se decide por inspección según la guía oficial de daño y desgaste. No use herramientas metálicas sobre la película.</div>' + PIE + '</section>';
fs.writeFileSync(path.join(AQUI, 'formatos.html'), doc('Formatos de registro — Formlabs Form 4', true, fmt), 'utf8');

console.log(JSON.stringify({ calendario: { actividades: nAct, acp: nAcp, tecnico: nTec }, checklists: CKK.map((k) => [CK[k].t, CK[k].items.length]), formatos: 3 }));
