# -*- coding: utf-8 -*-
"""Genera los documentos complementarios a partir de los datos verificados del manual (02_Manual_Interactivo/data):

  01_Documentos/01_Indice_Completo.html          índice de partes, capítulos, secciones, guías y módulos
  01_Documentos/02_Lista_Maestra_Imagenes.html   todas las imágenes (oficiales, pendientes y logotipos) con filtros
  01_Documentos/03_Checklist_Fotografias.html    fotografías pendientes del equipo institucional, por guía
  01_Documentos/04_Guia_Imagenes_Fuentes.md      criterios de imágenes, códigos, carpetas y fuentes
  01_Documentos/05_Datos_Por_Verificar.csv       datos institucionales y afirmaciones marcadas «por verificar»
  01_Documentos/06_Investigacion_Tecnica.md      método, fuentes, datos técnicos clave, discrepancias y limitaciones
  01_Documentos/07_Tarjetas_QR_Videos.html       tarjetas imprimibles con QR de los videos oficiales
  04_Videos_y_QR/                                lista de videos (CSV y MD) y códigos QR en PNG
  06_Fuentes_y_Referencias/Referencias.md        referencias oficiales y archivos SDS/TDS conservados

Requisitos: Node.js (para leer los datos), qrcode y Pillow.   Uso:  py -I generar_documentos.py
Ningún documento contiene enlaces ni QR hacia el futuro manual web.
"""
import csv, html, io, json, os, re, subprocess, sys
from collections import Counter, OrderedDict
import qrcode
import qrcode.image.svg

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.normpath(os.path.join(AQUI, '..'))
APP = os.path.join(RAIZ, '02_Manual_Interactivo')
DOCS = os.path.join(RAIZ, '01_Documentos')
VQR = os.path.join(RAIZ, '04_Videos_y_QR')
FUENTES = os.path.join(RAIZ, '06_Fuentes_y_Referencias')
VERSION, FECHA = '1.0', 'diciembre de 2026'
REL_APP = '../02_Manual_Interactivo/index.html'
REL_IMG = '../02_Manual_Interactivo/assets/img/'

NODE = r"""
global.window = {};
const fs = require('fs'), path = require('path');
const D = path.join(process.argv[1] || '', 'data');
['chapters','photos','guias','components','materials','washcure','defects','errors','tools','diagnostics','maintenance','verify','modules','videos','referencias']
  .forEach((f) => eval(fs.readFileSync(path.join(process.env.FL4_APP, 'data', f + '.js'), 'utf8')));
const F = window.FL4;
// afirmaciones marcadas [verificar] en todo el contenido, con su ubicación
const ver = [];
const walk = (o, ctx) => {
  if (typeof o === 'string') { if (/\[verificar/.test(o)) ver.push({ ctx, txt: o }); return; }
  if (Array.isArray(o)) { o.forEach((x) => walk(x, ctx)); return; }
  if (o && typeof o === 'object') Object.keys(o).forEach((k) => { if (k !== 'fuentes' && k !== 'fuente' && k !== 'ref' && k !== 'url') walk(o[k], ctx); });
};
F.chapters.forEach((c) => c.secciones.forEach((s) => walk(s, 'Capítulo ' + c.n + ' · ' + s.id + ' ' + s.t)));
Object.keys(F.guias).forEach((id) => { const g = F.guias[id]; walk({ a: g.objetivo, b: g.cuando, c: g.condiciones, d: g.av, e: g.final }, 'Guía: ' + g.t);
  g.pasos.forEach((p, i) => walk(p, 'Guía: ' + g.t + ' · paso ' + (i + 1))); });
F.components.forEach((x) => walk(x, 'Componente: ' + x.nombre));
F.materials.forEach((x) => walk(x, 'Material: ' + x.nombre));
F.washCure.forEach((x) => walk(x, 'Lavado y curado: ' + x.material));
F.defects.forEach((x) => walk(x, 'Defecto: ' + x.nombre));
F.errors.forEach((x) => walk(x, 'Error ' + (x.codigo || '') + ' ' + (x.en || '')));
F.tools.forEach((x) => walk(x, 'Herramienta: ' + (x.nombre || x.t || '')));
F.diagTrees.forEach((x) => walk(x, 'Diagnóstico: ' + x.titulo));
F.maintActivities.forEach((x) => walk(x, 'Mantenimiento: ' + x.comp + ' · ' + x.nombre));
process.stdout.write(JSON.stringify({ F, ver }));
"""

TAGTXT = {'oficial': '', 'SDS': ' (SDS)', 'TDS': ' (TDS)', 'ACP': ' (recomendación ACP)', 'opcional': ' (opcional)', 'verificar': ' (POR VERIFICAR)', 'tecnico': ' (técnico autorizado)'}
TAGRE = re.compile(r'\s*\[(oficial|SDS|TDS|ACP|opcional|verificar|tecnico)([^\]]*)\]\.?')
TAGH = {'SDS': ('sds', 'SDS'), 'TDS': ('tds', 'TDS'), 'ACP': ('acp', 'ACP'), 'opcional': ('op', 'Opcional'), 'verificar': ('vf', 'Por verificar'), 'tecnico': ('tec', 'Técnico autorizado')}


def plano(s):
    return TAGRE.sub(lambda m: TAGTXT.get(m.group(1), ''), str(s or '')).strip()


def sin_tags(s):
    return TAGRE.sub('', str(s or '')).strip()


def esc(s):
    return html.escape(str(s if s is not None else ''), quote=True)


def tags_html(s):
    out = esc(s)
    return re.sub(r'\s*\[(oficial|SDS|TDS|ACP|opcional|verificar|tecnico)([^\]]*)\]\.?',
                  lambda m: (' <span class="tg %s">%s</span>' % TAGH[m.group(1)]) if m.group(1) in TAGH else '', out)


def cargar():
    env = dict(os.environ, FL4_APP=APP)
    r = subprocess.run(['node', '-e', NODE], capture_output=True, env=env, timeout=120)
    if r.returncode:
        raise SystemExit(r.stderr.decode('utf-8', 'replace'))
    return json.loads(r.stdout.decode('utf-8'))


CSS = """
:root{--amb:#E99A17;--amb-osc:#B96808;--amb-txt:#8F5005;--amb-cl:#FDF3E1;--negro:#141414;--graf:#25272B;--gris:#5B5F66;--linea:#DADDE2;--fondo:#F4F5F7}
*{box-sizing:border-box} body{margin:0;font:14px/1.5 "Segoe UI",system-ui,sans-serif;color:var(--negro);background:var(--fondo)}
a{color:var(--amb-txt)} .wrap{max-width:1180px;margin:0 auto;padding:0 20px 40px}
header.top{background:#fff;border-bottom:3px solid var(--amb);margin-bottom:20px}
header.top .wrap{display:flex;align-items:center;gap:16px;padding:14px 20px}
header.top img{height:34px} header.top img.fl{height:16px;margin-left:auto}
header.top .div{border-left:1px solid var(--linea);padding-left:14px;font-size:12.5px;color:var(--gris);line-height:1.35} header.top .div b{color:var(--negro);font-size:13.5px}
h1{font-size:28px;margin:6px 0 4px;letter-spacing:-.01em} .sub{color:var(--gris);margin:0 0 16px}
h2{font-size:19px;margin:26px 0 10px;padding:6px 0 6px 12px;border-left:5px solid var(--amb);background:linear-gradient(90deg,var(--amb-cl),transparent 70%)}
h3{font-size:15px;margin:16px 0 6px;color:var(--amb-txt)}
.card{background:#fff;border:1px solid var(--linea);border-radius:10px;padding:14px 16px;margin:0 0 12px}
.stats{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:10px;margin:12px 0 18px}
.stat{background:#fff;border:1px solid var(--linea);border-top:3px solid var(--amb);border-radius:8px;padding:10px 12px}
.stat b{display:block;font-size:22px} .stat span{font-size:12px;color:var(--gris)}
table{width:100%;border-collapse:collapse;background:#fff;font-size:13px}
th{background:var(--graf);color:#fff;text-align:left;padding:7px 8px;border-bottom:2px solid var(--amb);position:sticky;top:0;z-index:1}
td{padding:6px 8px;border-bottom:1px solid var(--linea);vertical-align:top} tbody tr:nth-child(even) td{background:#FAFAFB}
.mono{font-family:Consolas,monospace;font-size:12px} .muted{color:var(--gris)} .small{font-size:12px}
.tg{display:inline-block;font:700 10px/1 "Segoe UI",sans-serif;text-transform:uppercase;padding:3px 5px;border-radius:4px;vertical-align:1px;white-space:nowrap}
.tg.sds{background:#FDECEA;color:#B3261E}.tg.tds{background:#E8F0FA;color:#1F5FA8}.tg.acp{background:var(--amb-cl);color:var(--amb-txt)}.tg.op{background:#F1EAFA;color:#6B3FA0}.tg.vf{background:#FFF7DD;color:#8A6100;border:1px dashed #D9B13C}.tg.tec{background:var(--graf);color:#FFB42A}
.badge{display:inline-block;font-size:11px;font-weight:650;padding:2px 7px;border-radius:20px;background:var(--fondo);border:1px solid var(--linea)}
.badge.ok{background:#E7F5EC;color:#1E7B45;border-color:#BFE3CC}.badge.pend{background:#FFF7DD;color:#8A6100;border-color:#EBD48A}
.tools{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:0 0 12px;position:sticky;top:0;background:var(--fondo);padding:8px 0;z-index:2}
input[type=search],select{font:inherit;padding:7px 10px;border:1px solid #C3C7CD;border-radius:8px;background:#fff;min-width:200px}
button{font:inherit;padding:7px 12px;border-radius:8px;border:1px solid #C3C7CD;background:#fff;cursor:pointer} button.pri{background:var(--amb);border-color:var(--amb);font-weight:650}
.nota{background:var(--amb-cl);border:1px solid #F0CB8C;border-radius:8px;padding:10px 14px;margin:0 0 14px}
.peligro{background:#FDECEA;border-left:4px solid #B3261E;border-radius:0 8px 8px 0;padding:10px 14px;margin:0 0 14px}
footer.pie{margin-top:30px;padding-top:12px;border-top:1px solid var(--linea);font-size:12px;color:var(--gris)}
.hidden{display:none!important}
@media print{body{background:#fff;font-size:11px} .tools,.no-print{display:none!important} th{position:static} header.top{margin-bottom:8px} .wrap{max-width:none;padding:0} a{color:inherit;text-decoration:none} tr{break-inside:avoid}}
"""


def pagina(titulo, sub, cuerpo, extra_css='', script=''):
    return ('<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            '<title>%s — Formlabs Form 4</title><style>%s%s</style></head><body>'
            '<header class="top"><div class="wrap"><img src="../02_Manual_Interactivo/assets/img/marca/logo-acp.png" alt="Canal de Panamá">'
            '<div class="div"><b>División de Ingeniería</b><br>Autoridad del Canal de Panamá</div>'
            '<img class="fl" src="../02_Manual_Interactivo/assets/img/marca/formlabs-logo-negro.svg" alt="Formlabs"></div></header>'
            '<main class="wrap"><p class="small muted no-print"><a href="../00_LEEME.html">← Inicio del paquete</a> · <a href="%s">Abrir el manual interactivo</a></p>'
            '<h1>%s</h1><p class="sub">%s · Versión %s · %s · Material de consulta interna</p>%s'
            '<footer class="pie">Manual Formlabs Form 4 · División de Ingeniería · Autoridad del Canal de Panamá. Elaborado a partir de la documentación oficial de Formlabs; '
            'no constituye aprobación institucional ni del fabricante. Imágenes © Formlabs, usadas con fines internos de capacitación.</footer></main>%s</body></html>') % (
        esc(titulo), CSS, extra_css, REL_APP, esc(titulo), esc(sub), VERSION, FECHA, cuerpo, script)


FILTRO_JS = """<script>(function(){var q=document.getElementById('q'),sels=[].slice.call(document.querySelectorAll('select[data-f]')),rows=[].slice.call(document.querySelectorAll('[data-row]')),n=document.getElementById('n');
function norm(s){return (s||'').normalize('NFD').replace(/[\\u0300-\\u036f]/g,'').toLowerCase();}
function run(){var t=norm(q.value),c=0;rows.forEach(function(r){var ok=!t||norm(r.textContent).indexOf(t)>=0;sels.forEach(function(s){if(s.value&&r.getAttribute('data-'+s.getAttribute('data-f'))!==s.value)ok=false;});r.classList.toggle('hidden',!ok);if(ok)c++;});
[].slice.call(document.querySelectorAll('[data-grupo]')).forEach(function(g){g.classList.toggle('hidden',!g.querySelector('[data-row]:not(.hidden)'));});if(n)n.textContent=c;}
q.addEventListener('input',run);sels.forEach(function(s){s.addEventListener('change',run);});run();})();</script>"""


# ------------------------------------------------------------------ 01 índice completo
def indice(F):
    ch = {c['n']: c for c in F['chapters']}
    G = F['guias']
    gpc = {}
    for gid, g in G.items():
        gpc.setdefault(g['cap'], []).append((gid, g))
    nsec = sum(len(c['secciones']) for c in F['chapters'])
    npas = sum(len(g['pasos']) for g in G.values())
    stats = [(len(F['chapters']), 'capítulos'), (nsec, 'secciones'), (len(G), 'guías paso a paso'), (npas, 'pasos de guía'),
             (sum(1 for p in F['photos'] if not p.get('pend') and not p.get('logo')), 'imágenes oficiales'), (sum(1 for p in F['photos'] if p.get('pend')), 'fotografías pendientes'),
             (len(F['videos']), 'videos oficiales'), (len(F['materials']), 'materiales'), (len(F['errors']), 'mensajes de error'), (len(F['diagTrees']), 'casos de diagnóstico'),
             (len(F['maintActivities']), 'tareas de mantenimiento'), (len(F['referencias']), 'referencias')]
    h = ['<div class="stats">' + ''.join('<div class="stat"><b>%d</b><span>%s</span></div>' % s for s in stats) + '</div>',
         '<div class="tools"><input type="search" id="q" placeholder="Buscar capítulo, sección o guía…" aria-label="Buscar"> <span class="small muted"><b id="n"></b> elementos visibles</span></div>']
    for parte in F['parts']:
        h.append('<h2>%s</h2>' % esc(parte['titulo']))
        for n in parte['caps']:
            c = ch.get(n)
            if not c:
                continue
            h.append('<div class="card" data-grupo><h3><a href="%s#/cap/%d">Capítulo %d. %s</a> <span class="badge">%s</span></h3><p class="small muted">%s</p>' % (
                REL_APP, n, n, esc(c['titulo']), esc(c.get('nivel', '')), esc(c.get('resumen', ''))))
            h.append('<table><thead><tr><th style="width:9%">Sección</th><th>Título</th><th style="width:16%">Imágenes</th></tr></thead><tbody>')
            for s in c['secciones']:
                h.append('<tr data-row><td class="mono"><a href="%s#/cap/%d/%s">%s</a></td><td>%s</td><td class="small muted">%s</td></tr>' % (
                    REL_APP, n, esc(s['id']), esc(s['id']), esc(s['t']), esc(', '.join(s.get('fotos') or [])[:80])))
            for gid, g in gpc.get(n, []):
                h.append('<tr data-row><td class="mono">Guía</td><td><a href="%s#/guia/%s"><b>%s</b></a> <span class="small muted">· %d pasos · %s · %s</span></td><td class="small muted">%s</td></tr>' % (
                    REL_APP, esc(gid), esc(g['t']), len(g['pasos']), esc(g.get('nivel', '')), esc(g.get('autorizacion', '')), 'Procedimiento oficial' if g.get('oficial') else 'Compuesta por la ACP'))
            h.append('</tbody></table></div>')
    mods = [('Inicio', ''), ('Índice con filtro por etiqueta', 'indice'), ('Mapa interactivo de componentes', 'componentes'), ('Catálogo y comparador de resinas', 'materiales'),
            ('Tabla oficial de lavado y curado', 'lavado-curado'), ('Galería de defectos', 'defectos'), ('Diagnóstico interactivo', 'diagnostico'), ('Biblioteca de mensajes de error', 'errores'),
            ('Herramientas, consumibles y repuestos', 'herramientas'), ('Guías paso a paso', 'guias'), ('Videoteca', 'videos'), ('Asistente de consulta', 'asistente'),
            ('Calendario de mantenimiento y listas de verificación', 'mantenimiento'), ('Inventario de resinas', 'inventario'), ('Control de tanques', 'tanques'), ('Bitácora', 'bitacora'),
            ('Flujo de trabajo completo', 'flujo'), ('Fotografías (lista maestra en el manual)', 'fotos'), ('Datos por verificar', 'verificar'), ('Marcadores', 'marcadores'),
            ('Referencias oficiales', 'referencias'), ('Ficha técnica', 'ficha'), ('Acerca del manual y respaldo de datos', 'acerca')]
    h.append('<h2>Módulos del manual interactivo</h2><div class="card" data-grupo><table><thead><tr><th>Módulo</th><th>Ruta</th></tr></thead><tbody>' +
             ''.join('<tr data-row><td><a href="%s#/%s">%s</a></td><td class="mono">#/%s</td></tr>' % (REL_APP, r, esc(t), r) for t, r in mods) + '</tbody></table></div>')
    return pagina('Índice completo', 'Partes, capítulos, secciones, guías y módulos', ''.join(h), script=FILTRO_JS)


# ------------------------------------------------------------------ 02 lista maestra de imágenes
TIPOS = OrderedDict([('F', 'Vista general'), ('D', 'Detalle de componente'), ('S', 'Paso de procedimiento'), ('P', 'Pantalla táctil'), ('W', 'Captura de PreForm o Dashboard'),
                     ('M', 'Material o pieza impresa'), ('E', 'Equipo complementario'), ('I', 'Ilustración propia'), ('L', 'Logotipo'), ('X', 'Fotografía pendiente (institucional)')])


def estado_foto(p):
    return 'pendiente' if p.get('pend') else 'logo' if p.get('logo') else 'institucional' if p.get('inst') else 'ilustracion' if p.get('tipo') == 'I' else 'animacion' if p.get('vid') else 'oficial'


def mini_ref(F, p, ancho=84, alto=60):
    """Miniatura de la imagen oficial de referencia de una fotografía pendiente ('' si no tiene)."""
    r = next((x for x in F['photos'] if x['c'] == p.get('ref') and not x.get('pend')), None) if p.get('ref') else None
    if not r:
        return ''
    f = r.get('poster') if r.get('vid') and r.get('poster') else r['f']
    return ('<img src="%s%s/%s" alt="Referencia oficial %s" title="Referencia oficial: %s" loading="lazy" style="width:%dpx;height:%dpx;object-fit:contain;border-radius:6px;border:1px dashed #EBD48A;background:#fff">'
            % (REL_IMG, esc(r['d']), esc(f), esc(r['c']), esc(r.get('t', '')), ancho, alto))


def lista_maestra(F):
    P = F['photos']
    cnt = Counter(estado_foto(p) for p in P)
    h = ['<div class="stats">' + ''.join('<div class="stat"><b>%d</b><span>%s</span></div>' % kv for kv in [
        (len(P), 'imágenes registradas'), (cnt['oficial'], 'imágenes oficiales'), (cnt['animacion'], 'animaciones oficiales (MP4)'), (cnt['pendiente'], 'fotografías pendientes'),
        (cnt['institucional'], 'fotografías institucionales'), (cnt['logo'], 'logotipos')]) + '</div>',
         '<div class="nota small">Las imágenes oficiales son © Formlabs y se usan con fines internos de capacitación; su página de origen figura en cada fila. Antes de distribuir el manual fuera de la institución, confirme los permisos de uso. '
         'No se usaron imágenes generadas por inteligencia artificial. Los originales están en <span class="mono">03_Imagenes_Formlabs/</span> y las copias optimizadas en <span class="mono">02_Manual_Interactivo/assets/img/</span>.</div>',
         '<div class="tools"><input type="search" id="q" placeholder="Buscar código, título o carpeta…" aria-label="Buscar"><select data-f="estado" aria-label="Estado"><option value="">Todos los estados</option>'
         '<option value="oficial">Oficiales</option><option value="animacion">Animaciones</option><option value="pendiente">Pendientes</option><option value="institucional">Institucionales</option><option value="ilustracion">Ilustraciones propias</option><option value="logo">Logotipos</option></select>'
         '<select data-f="tipo" aria-label="Tipo"><option value="">Todos los tipos</option>' + ''.join('<option value="%s">%s</option>' % (k, esc(v)) for k, v in TIPOS.items()) + '</select>'
         ' <span class="small muted"><b id="n"></b> visibles</span></div>',
         '<table><thead><tr><th style="width:92px">Imagen</th><th style="width:150px">Código</th><th>Título y descripción</th><th style="width:170px">Archivo</th><th style="width:90px">Usos</th><th style="width:110px">Origen</th></tr></thead><tbody>']
    for p in P:
        st = estado_foto(p)
        if st == 'pendiente':
            mr = mini_ref(F, p)
            mini = (mr + '<br><span class="small muted">%s %s</span>' % ('general' if p.get('refGen') else 'ref.', esc(p['ref']))) if mr else '<span class="small muted">📷 pendiente</span>'
        else:
            f = p.get('poster') if p.get('vid') and p.get('poster') else p['f']
            mini = '<img src="%s%s/%s" alt="" loading="lazy" style="width:84px;height:60px;object-fit:contain;border-radius:6px;border:1px solid #DADDE2;background:#fff">' % (REL_IMG, esc(p['d']), esc(f))
        badge = {'pendiente': '<span class="badge pend">Pendiente</span>', 'oficial': '<span class="badge ok">Oficial</span>', 'animacion': '<span class="badge ok">Animación</span>',
                 'institucional': '<span class="badge ok">Institucional</span>', 'logo': '<span class="badge">Logotipo</span>', 'ilustracion': '<span class="badge">Ilustración propia</span>'}[st]
        org = ('<a href="%s" target="_blank" rel="noopener">%s</a>' % (esc(p['pag']), esc(p.get('origen') or 'Formlabs'))) if p.get('pag') else esc(p.get('origen') or ('Equipo institucional' if st == 'pendiente' else ''))
        guia = (' · guía <span class="mono">%s</span>, paso %s' % (esc(p['guia']), p.get('paso'))) if p.get('guia') else ''
        h.append('<tr data-row data-estado="%s" data-tipo="%s"><td>%s</td><td class="mono">%s<br>%s</td><td><b>%s</b><br><span class="small muted">%s · %s%s</span></td><td class="mono small">%s/<br>%s</td><td class="small">%s</td><td class="small">%s</td></tr>' % (
            st, esc(p.get('tipo', '')), mini, esc(p['c']), badge, esc(p.get('t', '')), esc(TIPOS.get(p.get('tipo'), '')), esc(p.get('comp', '')), guia, esc(p['d']), esc(p['f']), esc(', '.join(p.get('usos') or [])), org))
    h.append('</tbody></table>')
    return pagina('Lista maestra de imágenes', 'Imágenes oficiales, animaciones, logotipos y fotografías pendientes', ''.join(h), script=FILTRO_JS)


# ------------------------------------------------------------------ 03 checklist de fotografías
def checklist_fotos(F):
    G = F['guias']
    pend = [p for p in F['photos'] if p.get('pend')]
    por = OrderedDict()
    for p in pend:
        por.setdefault(p.get('guia') or '—', []).append(p)
    h = ['<div class="stats"><div class="stat"><b>%d</b><span>fotografías pendientes</span></div><div class="stat"><b>%d</b><span>guías con fotografías pendientes</span></div>'
         '<div class="stat"><b id="tomadas">0</b><span>marcadas como tomadas (este navegador)</span></div></div>' % (len(pend), len(por)),
         '<div class="peligro"><b>Antes de fotografiar:</b> no capture números de serie, direcciones IP, nombres de red, contraseñas, pantallas con datos institucionales, documentos internos ni personas sin su consentimiento. '
         'Use guantes de nitrilo y gafas cuando la foto implique resina o solventes, y no altere un procedimiento para lograr la toma.</div>',
         '<div class="card small"><b>Criterios técnicos:</b> fotografía real del equipo de la ACP (no imágenes generadas por IA ni de otros modelos); horizontal 4:3 o 3:2; al menos 1600 px de ancho; luz difusa, sin reflejos sobre la cubierta naranja; '
         'encuadre que muestre solo el paso descrito. <b>Nombre del archivo:</b> exactamente el código (por ejemplo <span class="mono">G-desembalar-01.jpg</span>) en la carpeta indicada de <span class="mono">03_Imagenes_Formlabs/</span>. '
         '<b>Incorporación:</b> ejecute <span class="mono">py -I _herramientas/incorporar_fotos.py</span>; el script crea la copia web sin metadatos y quita la marca de pendiente. '
         '<b>Referencia oficial:</b> cuando existe, la última columna muestra la imagen oficial de Formlabs que el manual enseña mientras falta la foto; sirve de guía de encuadre, pero la foto debe ser del equipo institucional.</div>',
         '<div class="tools"><input type="search" id="q" placeholder="Buscar guía, código o descripción…" aria-label="Buscar"> <button class="pri" onclick="window.print()">Imprimir</button> <span class="small muted"><b id="n"></b> visibles</span></div>']
    for gid, ps in por.items():
        g = G.get(gid, {})
        h.append('<div class="card" data-grupo><h3>%s <span class="badge">%d</span></h3><p class="small muted">Capítulo %s · carpeta <span class="mono">03_Imagenes_Formlabs/%s/</span></p>'
                 '<table><thead><tr><th style="width:56px">Tomada</th><th style="width:56px">Revisada</th><th style="width:170px">Código</th><th style="width:28%%">Paso</th><th>Qué fotografiar</th><th style="width:100px">Referencia oficial</th></tr></thead><tbody>' % (
                     esc(g.get('t', gid)), len(ps), esc(g.get('cap', '')), esc(ps[0]['d'])))
        for p in ps:
            paso = ''
            if g and p.get('paso') and p['paso'] - 1 < len(g['pasos']):
                paso = '%d. %s' % (p['paso'], g['pasos'][p['paso'] - 1].get('t', ''))
            mr = mini_ref(F, p, 92, 66)
            h.append('<tr data-row><td><input type="checkbox" data-k="t:%s" aria-label="Tomada %s"></td><td><input type="checkbox" data-k="r:%s" aria-label="Revisada %s"></td><td class="mono">%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (
                esc(p['c']), esc(p['c']), esc(p['c']), esc(p['c']), esc(p['c']), esc(paso), esc(p.get('comp') or p.get('t')), (mr + '<br><span class="small muted mono">' + esc(p['ref']) + (' · general de la guía' if p.get('refGen') else '') + '</span>') if mr else '<span class="small muted">—</span>'))
        h.append('</tbody></table></div>')
    js = FILTRO_JS + """<script>(function(){var K='fl4.checklistFotografias',st={};try{st=JSON.parse(localStorage.getItem(K)||'{}')}catch(e){}
var bx=[].slice.call(document.querySelectorAll('input[data-k]'));function cnt(){document.getElementById('tomadas').textContent=bx.filter(function(b){return b.checked&&b.getAttribute('data-k').indexOf('t:')===0}).length;}
bx.forEach(function(b){b.checked=!!st[b.getAttribute('data-k')];b.addEventListener('change',function(){st[b.getAttribute('data-k')]=b.checked;try{localStorage.setItem(K,JSON.stringify(st))}catch(e){}cnt();});});cnt();})();</script>"""
    return pagina('Checklist de fotografías', 'Fotografías pendientes del equipo institucional, agrupadas por guía', ''.join(h), script=js)


# ------------------------------------------------------------------ 05 datos por verificar (CSV)
def datos_verificar(F, ver):
    filas = [['ID', 'Origen', 'Ubicación', 'Categoría', 'Dato o afirmación', 'Referencia oficial', 'Cómo verificarlo', 'Etiqueta', 'Valor observado', 'Verificado por', 'Fecha', 'Observaciones']]
    for v in F['verify']:
        filas.append([v['id'], 'Módulo «Datos por verificar»', 'Capítulos ' + str(v.get('caps', '')), v.get('cat', ''), plano(v.get('dato')), plano(v.get('ref')), plano(v.get('como')), v.get('tag', ''), '', '', '', ''])
    vistos = set()
    i = 0
    for x in ver:
        clave = (x['ctx'], x['txt'])
        if clave in vistos:
            continue
        vistos.add(clave)
        i += 1
        filas.append(['VC-%03d' % i, 'Contenido del manual', x['ctx'], 'Afirmación por verificar', plano(x['txt']), '', 'Comprobar en el equipo, con el distribuidor o en la documentación oficial vigente', 'POR VERIFICAR', '', '', '', ''])
    for m in F['materials']:
        if m.get('estado') and m['estado'] != 'oficial':
            i += 1
            filas.append(['VC-%03d' % i, 'Catálogo de materiales', 'Material: ' + m['nombre'], 'Compatibilidad', 'Compatibilidad o versión del material con la Form 4 por confirmar: ' + plano(m.get('compat')), '', 'Confirmar en la página oficial del material o con el distribuidor', 'POR VERIFICAR', '', '', '', ''])
    buf = io.StringIO()
    csv.writer(buf, quoting=csv.QUOTE_MINIMAL, lineterminator='\r\n').writerows(filas)
    open(os.path.join(DOCS, '05_Datos_Por_Verificar.csv'), 'w', encoding='utf-8-sig', newline='').write(buf.getvalue())
    return len(F['verify']), i


# ------------------------------------------------------------------ 07 tarjetas QR + 04 videos
def qr_svg(url):
    img = qrcode.make(url, image_factory=qrcode.image.svg.SvgPathImage, box_size=10, border=2)
    s = img.to_string(encoding='unicode')
    s = re.sub(r'<\?xml[^>]*\?>', '', s)
    s = re.sub(r'width="[^"]*mm" height="[^"]*mm"', 'width="100%" height="100%"', s, count=1)
    return s


def tarjetas(F):
    V = F['videos']
    cats = sorted(set(v.get('cat', '') for v in V))
    h = ['<div class="nota small">Cada tarjeta enlaza un video oficial de los canales «Formlabs» o «Formlabs Support» en YouTube (requiere internet). Imprima en carta y recorte por las líneas. '
         'Las tarjetas no contienen enlaces al manual web.</div>',
         '<div class="tools"><input type="search" id="q" placeholder="Buscar video…" aria-label="Buscar"><select data-f="cat" aria-label="Categoría"><option value="">Todas las categorías</option>' +
         ''.join('<option>%s</option>' % esc(c) for c in cats) + '</select><button class="pri" onclick="window.print()">Imprimir</button> <span class="small muted"><b id="n"></b> visibles</span></div><div class="cards">']
    for v in V:
        caps = ', '.join(str(c) for c in (v.get('caps') or []))
        h.append('<article class="qc" data-row data-cat="%s"><div class="qr">%s</div><div class="qb"><span class="badge">%s</span> <span class="badge">%s</span><h4>%s</h4><p class="small muted">%s</p>'
                 '<p class="small">%s · %s · %s%s</p><p class="mono small">%s</p></div></article>' % (
                     esc(v.get('cat', '')), qr_svg(v['url']), esc(v.get('modelo', '')), esc(v.get('cat', '')), esc(v['t']), esc(v.get('orig', '')),
                     esc(v.get('canal', '')), esc(v.get('dur', '')), esc(v.get('idioma', '')), (' · cap. ' + esc(caps)) if caps else '', esc(v['url'].replace('https://www.', ''))))
    h.append('</div>')
    css = """.cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(330px,1fr));gap:12px}
.qc{background:#fff;border:1px dashed #9AA0A8;border-radius:10px;padding:12px;display:grid;grid-template-columns:118px 1fr;gap:12px;break-inside:avoid}
.qc .qr{width:118px;height:118px}.qc .qr svg{display:block;width:118px;height:118px}.qc h4{margin:6px 0 2px;font-size:14px}.qc p{margin:2px 0}
@media print{.cards{grid-template-columns:repeat(2,1fr);gap:8px}.qc{padding:8px}}"""
    return pagina('Tarjetas QR de videos', 'Videos oficiales de Formlabs con código QR', ''.join(h), css, FILTRO_JS)


def videos_y_qr(F):
    d = os.path.join(VQR, 'QR')
    os.makedirs(d, exist_ok=True)
    for f in os.listdir(d):
        if f.endswith('.png'):
            os.remove(os.path.join(d, f))
    filas = [['ID', 'Título (español)', 'Título original', 'Canal', 'Duración', 'Idioma', 'Categoría', 'Modelo', 'Capítulos', 'URL', 'Archivo QR', 'Verificado']]
    md = ['# Videos oficiales y códigos QR — Formlabs Form 4', '', 'Versión %s · %s · Material de consulta interna. Videos de los canales oficiales «Formlabs» y «Formlabs Support» en YouTube (requieren internet).' % (VERSION, FECHA),
          'Los códigos QR de la carpeta `QR/` apuntan únicamente a estos videos oficiales; no hay QR hacia el manual web.', '',
          '| # | Video | Canal | Duración | Categoría | Capítulos | QR |', '|---|---|---|---|---|---|---|']
    for i, v in enumerate(F['videos'], 1):
        nombre = 'QR_%02d_%s.png' % (i, v.get('yt') or v['id'])
        qrcode.make(v['url'], box_size=10, border=2).save(os.path.join(d, nombre))
        caps = ', '.join(str(c) for c in (v.get('caps') or []))
        filas.append([v['id'], v['t'], v.get('orig', ''), v.get('canal', ''), v.get('dur', ''), v.get('idioma', ''), v.get('cat', ''), v.get('modelo', ''), caps, v['url'], 'QR/' + nombre, v.get('verificado', '')])
        md.append('| %d | [%s](%s)<br>*%s* | %s | %s | %s | %s | `QR/%s` |' % (i, v['t'].replace('|', '/'), v['url'], v.get('orig', '').replace('|', '/'), v.get('canal', ''), v.get('dur', ''), v.get('cat', ''), caps, nombre))
    buf = io.StringIO()
    csv.writer(buf, lineterminator='\r\n').writerows(filas)
    open(os.path.join(VQR, 'Lista_Videos.csv'), 'w', encoding='utf-8-sig', newline='').write(buf.getvalue())
    md += ['', 'Las tarjetas imprimibles con QR están en `01_Documentos/07_Tarjetas_QR_Videos.html`.', '']
    open(os.path.join(VQR, 'Lista_Videos.md'), 'w', encoding='utf-8').write('\n'.join(md))
    return len(F['videos'])


# ------------------------------------------------------------------ 04 guía de imágenes y fuentes (MD)
def guia_imagenes(F):
    P = F['photos']
    cnt = Counter(estado_foto(p) for p in P)
    porc = Counter(p['d'].split('/')[0] for p in P)
    t = ['# Guía de imágenes y fuentes — Manual Formlabs Form 4', '',
         'Versión %s · %s · División de Ingeniería, Autoridad del Canal de Panamá · Material de consulta interna.' % (VERSION, FECHA), '',
         '## 1. Principios', '',
         '- Solo se usan imágenes **oficiales de Formlabs** (dominios `formlabs.com` y `formlabs-media.formlabs.com`), logotipos institucionales y fotografías reales del equipo de la ACP.',
         '- **No** se usan imágenes generadas por inteligencia artificial, imágenes de otros modelos presentadas como Form 4, ni imágenes de terceros.',
         '- Cada imagen conserva su página de origen (campo `pag`) y el crédito «© Formlabs». Las imágenes se usan con fines internos de capacitación; antes de distribuir el manual fuera de la institución, confirme los permisos de uso.',
         '- Cuando un paso requiere una fotografía del equipo institucional que aún no existe, la foto queda **pendiente** (código y descripción de lo que debe fotografiarse) y el manual muestra mientras tanto una **imagen oficial de referencia** del mismo paso o, si no la hay, la **imagen general de la guía**, rotulada «no muestra este paso». La marca de pendiente se mantiene en ambos casos.',
         '- Las **ilustraciones propias** (código `ILU-`) son esquemas educativos elaborados a partir de las descripciones oficiales de Formlabs, solo donde no existe una imagen oficial adecuada: defectos sin foto oficial de la Form 4, equipo de protección y herramientas genéricas, componentes sin ubicación documentada y la estructura del código de error. Llevan la leyenda «no es una fotografía».',
         '- Las imágenes oficiales que mostraban otra generación de equipo o no coincidían con su descripción se retiraron tras revisión (por ejemplo, un cartucho de Form 2/Form 3); la lista está en `contenido_fuente/imagenes_complementarias.json` (clave `excluir`).',
         '- El diagrama del principio LFD es una ilustración propia, simplificada y no a escala.', '',
         '## 2. Estado actual', '',
         '| Concepto | Cantidad |', '|---|---|',
         '| Imágenes registradas | %d |' % len(P), '| Imágenes oficiales (fotos, capturas, diagramas) | %d |' % cnt['oficial'], '| Animaciones oficiales (MP4 optimizado + fotograma) | %d |' % cnt['animacion'],
         '| Fotografías pendientes del equipo institucional | %d |' % cnt['pendiente'], '| Fotografías institucionales incorporadas | %d |' % cnt['institucional'], '| Ilustraciones propias (esquemas educativos) | %d |' % cnt['ilustracion'], '| Logotipos | %d |' % cnt['logo'],
         '| Fotografías pendientes con imagen oficial de referencia del paso | %d |' % sum(1 for p in P if p.get('pend') and p.get('ref') and not p.get('refGen')),
         '| Fotografías pendientes con la imagen general de su guía | %d |' % sum(1 for p in P if p.get('pend') and p.get('refGen')), '',
         '## 3. Códigos', '',
         '| Prefijo | Uso | Ejemplo |', '|---|---|---|',
         '| `C<cap>-NN` | Imagen de un capítulo | `C01-01` |', '| `G-<guía>-NN` | Paso de una guía (oficial o pendiente; el número es el paso) | `G-desembalar-01` |',
         '| `CMP-` | Mapa de componentes | `CMP-01` |', '| `MAT-` | Catálogo de materiales | `MAT-01` |', '| `DEF-` | Galería de defectos | `DEF-01` |', '| `ERR-` | Biblioteca de errores | `ERR-01` |',
         '| `HER-` | Herramientas y consumibles | `HER-01` |', '| `R-<guía>-NN` | Imagen oficial de referencia para un paso con foto pendiente | `R-encender-01` |', '| `S<cap>-NN` | Imagen oficial añadida a una sección | `S02-01` |', '| `ILU-NN` | Ilustración propia (esquema educativo) | `ILU-01` |', '| `F4-PORTADA` | Fotografía de portada | — |', '| `LOGO-ACP`, `LOGO-FL` | Logotipos | — |', '',
         '## 4. Tipos', '', '| Tipo | Significado |', '|---|---|'] + ['| `%s` | %s |' % (k, v) for k, v in TIPOS.items()] + [
         '', '## 5. Carpetas', '',
         'Originales en `03_Imagenes_Formlabs/<carpeta>/` y copias web optimizadas (JPEG ≤ 1600 px, calidad 82; MP4 H.264 de 960 px sin audio) en `02_Manual_Interactivo/assets/img/<carpeta>/`.', '',
         '| Carpeta | Imágenes |', '|---|---|'] + ['| `%s` | %d |' % (k, v) for k, v in sorted(porc.items())] + [
         '', '## 6. Cómo incorporar las fotografías institucionales', '',
         '1. Consulte `01_Documentos/03_Checklist_Fotografias.html` (código, guía, paso y qué fotografiar).',
         '2. Revise que la fotografía **no** muestre números de serie, direcciones IP, nombres de red, contraseñas, pantallas con datos institucionales, documentos internos ni personas sin consentimiento.',
         '3. Guarde el archivo con el código exacto en la carpeta indicada, por ejemplo `03_Imagenes_Formlabs/30_Guias_Paso_a_Paso/desembalar/G-desembalar-01.jpg`.',
         '4. Ejecute `py -I _herramientas/incorporar_fotos.py` (use `--simular` para ver qué se incorporaría). El script crea la copia web sin metadatos EXIF/GPS y cambia la ficha a «Fotografía institucional · ACP».',
         '5. Abra el manual y revise la guía. Si vuelve a importar el contenido (`node importar.js contenido_fuente`), las fotografías existentes se reconocen automáticamente.', '',
         '## 7. Fuentes', '',
         '- Artículos de soporte, páginas de producto, hojas SDS y TDS de Formlabs consultados en diciembre de 2026 (lista completa en `06_Fuentes_y_Referencias/Referencias.md`).',
         '- Copias de texto de los artículos consultados en `06_Fuentes_y_Referencias/Documentacion_Oficial/` y PDF de SDS y TDS en `SDS/` y `TDS/`, para verificación sin conexión.',
         '- Videos oficiales: `04_Videos_y_QR/Lista_Videos.md`.', '']
    open(os.path.join(DOCS, '04_Guia_Imagenes_Fuentes.md'), 'w', encoding='utf-8').write('\n'.join(t))


# ------------------------------------------------------------------ 06 investigación técnica (MD)
def investigacion(F, ver, n_verif):
    ch = {c['n']: c for c in F['chapters']}
    sec = {s['id']: s for c in F['chapters'] for s in c['secciones']}
    refs = Counter(r['g'] for r in F['referencias'])
    mats = Counter((m.get('familia_es') or m.get('familia') or '—') for m in F['materials'])
    t = ['# Investigación técnica — Manual Formlabs Form 4', '',
         'Versión %s · %s · División de Ingeniería, Autoridad del Canal de Panamá · Material de consulta interna.' % (VERSION, FECHA), '',
         '## 1. Alcance y método', '',
         '- Equipo: impresora de resina **Formlabs Form 4** (tecnología Low Force Display™, MSLA), con Form Wash, Form Cure y PreForm. La Form 4B solo se menciona cuando el artículo oficial indica que aplica.',
         '- Se excluyó contenido de Form 2, Form 3 y Form 4L presentado como Form 4. Los códigos de error exclusivos de la Form 4L se descartaron (sección 31.10).',
         '- Fuentes: exclusivamente documentación oficial de Formlabs (artículos de soporte, páginas de producto y especificaciones, SDS, TDS y videos de sus canales oficiales), consultada en diciembre de 2026.',
         '- Cada afirmación del manual lleva una etiqueta de origen: oficial, SDS, TDS, recomendación ACP (propuesta pendiente de aprobación), opcional, por verificar o técnico autorizado.',
         '- No se inventaron procedimientos, parámetros, códigos, frecuencias ni compatibilidades; donde la fuente no es concluyente, el dato queda «por verificar».', '',
         '## 2. Fuentes consultadas', '', '| Grupo | Referencias |', '|---|---|'] + ['| %s | %d |' % (k, v) for k, v in refs.items()] + [
         '| Videos oficiales | %d |' % len(F['videos']), '',
         'Detalle en `06_Fuentes_y_Referencias/Referencias.md`. Textos de los artículos en `06_Fuentes_y_Referencias/Documentacion_Oficial/`.', '',
         '## 3. Especificaciones técnicas oficiales', '', 'Fuente: %s (%s). %s' % (F['specs']['fuente'], F['specs']['fecha'], plano(F['specs'].get('nota'))), '']
    for g in F['specs']['grupos']:
        t += ['### ' + g['t'], '', '| Característica | Valor |', '|---|---|'] + ['| %s | %s |' % (plano(a).replace('|', '/'), plano(b).replace('|', '/')) for a, b in g['filas']] + ['']
    t += ['## 4. Contenido resultante', '', '| Elemento | Cantidad |', '|---|---|',
          '| Capítulos | %d |' % len(F['chapters']), '| Secciones | %d |' % sum(len(c['secciones']) for c in F['chapters']),
          '| Guías paso a paso | %d (%d oficiales traducidas, %d compuestas por la ACP a partir de varias fuentes oficiales) |' % (len(F['guias']), sum(1 for g in F['guias'].values() if g.get('oficial')), sum(1 for g in F['guias'].values() if not g.get('oficial'))),
          '| Pasos de guía | %d |' % sum(len(g['pasos']) for g in F['guias'].values()),
          '| Materiales | %d |' % len(F['materials']), '| Combinaciones de lavado y curado (tabla oficial) | %d |' % len(F['washCure']),
          '| Mensajes de error | %d |' % len(F['errors']), '| Defectos de impresión | %d |' % len(F['defects']), '| Casos de diagnóstico | %d |' % len(F['diagTrees']),
          '| Componentes | %d |' % len(F['components']), '| Herramientas, consumibles y repuestos | %d |' % len(F['tools']), '| Tareas de mantenimiento | %d (%d propuestas ACP) |' % (len(F['maintActivities']), sum(1 for m in F['maintActivities'] if m.get('fuente') == 'acp')),
          '| Datos institucionales por verificar | %d |' % len(F['verify']), '| Afirmaciones del contenido marcadas «por verificar» | %d |' % n_verif, '',
          '### Materiales por familia', '', '| Familia | Materiales |', '|---|---|'] + ['| %s | %d |' % (k, v) for k, v in mats.most_common()] + ['']
    gf = [m for m in F['materials'] if re.search(r'grey|flame', m['nombre'], re.I)]
    if gf:
        t += ['### Materiales con verificación específica solicitada', '']
        for m in gf:
            t.append('- **%s** (%s): %s' % (m['nombre'], m.get('version', ''), plano(m.get('compat'))))
            for k in ('notas', 'nota', 'certificaciones'):
                if m.get(k):
                    t.append('  - %s' % plano(m[k] if isinstance(m[k], str) else '; '.join(m[k])))
        t.append('')
    t += ['## 5. Discrepancias registradas en las fuentes', '']
    for sid in ('35.9', '31.10'):
        s = sec.get(sid)
        if s:
            t += ['### %s %s' % (sid, s['t']), ''] + ['- ' + plano(x) for x in s.get('items', [])] + ['']
    t += ['## 6. Limitaciones', '',
          '- %d fotografías del equipo institucional están pendientes. Mientras tanto el manual muestra una imagen oficial de referencia del paso (%d) o la imagen general de la guía (%d), siempre con la marca de foto pendiente.' % (sum(1 for p in F['photos'] if p.get('pend')), sum(1 for p in F['photos'] if p.get('pend') and p.get('ref') and not p.get('refGen')), sum(1 for p in F['photos'] if p.get('pend') and p.get('refGen'))),
          '- Las posiciones de los puntos del mapa de componentes son aproximadas sobre imágenes oficiales.',
          '- Los videos se reproducen desde YouTube y requieren internet; el resto del manual funciona sin conexión.',
          '- Dos animaciones oficiales del cambio de solvente del Form Wash (G-cambiar-solvente-03 y -04) no pudieron descargarse (la URL devuelve una página web) y quedaron como fotografías pendientes.',
          '- Un artículo de la Form 2 («Cleaning after a resin spill») figura como fuente secundaria de una recomendación ACP sobre la limpieza de la cubierta; no se presenta como procedimiento de la Form 4.',
          '- Los datos de configuración institucional (red, ubicación, responsables, inventario) no se publican y deben registrarse localmente.',
          '- Las fichas reflejan los artículos consultados en diciembre de 2026; revíselas cuando Formlabs actualice la documentación o el firmware.', '']
    open(os.path.join(DOCS, '06_Investigacion_Tecnica.md'), 'w', encoding='utf-8').write('\n'.join(t))


# ------------------------------------------------------------------ Referencias.md
def referencias(F):
    R = F['referencias']
    grupos = OrderedDict()
    for r in R:
        grupos.setdefault(r['g'], []).append(r)
    t = ['# Referencias — Manual Formlabs Form 4', '', 'Versión %s · %s. Fuentes oficiales de Formlabs consultadas para elaborar el manual. Ante discrepancias prevalece la documentación oficial vigente.' % (VERSION, FECHA), '']
    for g, rs in grupos.items():
        t += ['## %s (%d)' % (g, len(rs)), ''] + ['- [%s](%s)' % (r['t'].replace('[', '(').replace(']', ')'), r['u']) for r in rs] + ['']
    t += ['## Videos oficiales (%d)' % len(F['videos']), ''] + ['- [%s](%s) — %s, %s' % (v['t'], v['url'], v.get('canal', ''), v.get('dur', '')) for v in F['videos']] + ['']
    for sub, titulo in (('SDS', 'Hojas de datos de seguridad (SDS) conservadas'), ('TDS', 'Hojas de datos técnicos (TDS) conservadas')):
        fs = sorted(f for f in os.listdir(os.path.join(FUENTES, sub)) if f.lower().endswith('.pdf'))
        t += ['## %s — carpeta `%s/` (%d)' % (titulo, sub, len(fs)), ''] + ['- `%s`' % f for f in fs] + ['']
    n = len([f for f in os.listdir(os.path.join(FUENTES, 'Documentacion_Oficial')) if f.endswith('.md')])
    t += ['## Documentación oficial — carpeta `Documentacion_Oficial/` (%d)' % n, '',
          'Copia de texto de cada artículo consultado (URL, fecha de consulta y contenido), para verificar el manual sin conexión. El texto pertenece a Formlabs y se conserva solo como referencia interna.', '']
    open(os.path.join(FUENTES, 'Referencias.md'), 'w', encoding='utf-8').write('\n'.join(t))
    return len(R)


def main():
    datos = cargar()
    F, ver = datos['F'], datos['ver']
    os.makedirs(DOCS, exist_ok=True)
    open(os.path.join(DOCS, '01_Indice_Completo.html'), 'w', encoding='utf-8').write(indice(F))
    open(os.path.join(DOCS, '02_Lista_Maestra_Imagenes.html'), 'w', encoding='utf-8').write(lista_maestra(F))
    open(os.path.join(DOCS, '03_Checklist_Fotografias.html'), 'w', encoding='utf-8').write(checklist_fotos(F))
    guia_imagenes(F)
    nv, nvc = datos_verificar(F, ver)
    investigacion(F, ver, nvc)
    open(os.path.join(DOCS, '07_Tarjetas_QR_Videos.html'), 'w', encoding='utf-8').write(tarjetas(F))
    nvid = videos_y_qr(F)
    nref = referencias(F)
    print(json.dumps({'documentos': sorted(os.listdir(DOCS)), 'verificar_modulo': nv, 'verificar_contenido': nvc, 'videos_qr': nvid, 'referencias': nref}, ensure_ascii=False))


if __name__ == '__main__':
    main()
