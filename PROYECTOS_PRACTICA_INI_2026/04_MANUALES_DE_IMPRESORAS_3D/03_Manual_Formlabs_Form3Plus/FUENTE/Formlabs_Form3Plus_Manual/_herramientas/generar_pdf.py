# -*- coding: utf-8 -*-
"""
Generador del PDF del Manual Formlabs Form 3+ (v1.0).

1. Lee los datos compilados (02_Prototipo_Navegable/data/*.json; ejecute antes compilar.py).
2. Escribe la fuente editable 01_Manual_PDF/Fuente_Editable/Manual_Form3Plus_impresion.html
   (usa estilos_impresion.css y qrcode.js de la misma carpeta).
3. Imprime con Microsoft Edge sin interfaz, numera el índice en dos pasadas leyendo los enlaces
   internos del PDF, y agrega marcadores (bookmarks) y metadatos con PyMuPDF.

Uso:  py "_herramientas/generar_pdf.py"
Requiere: Microsoft Edge, Python 3.10+, lxml y PyMuPDF (fitz).
"""
import json, re, sys, html, shutil, subprocess, time
from pathlib import Path
import lxml.html as LH
import fitz

RAIZ = Path(__file__).resolve().parent.parent
DATA = RAIZ / '02_Prototipo_Navegable' / 'data'
SALIDA = RAIZ / '01_Manual_PDF'
FUENTE = SALIDA / 'Fuente_Editable'
HTML_IMP = FUENTE / 'Manual_Form3Plus_impresion.html'
PDF_FINAL = SALIDA / 'Manual_Formlabs_Form3Plus_V1.0.pdf'
IMG = '../../02_Prototipo_Navegable/assets/images/'
LAB_DIR = RAIZ / '02_Prototipo_Navegable' / 'assets' / 'images' / 'laboratorio'
EDGE = [r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe', r'C:\Program Files\Microsoft\Edge\Application\msedge.exe']
MESES = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre']


def E(s):
    return html.escape('' if s is None else str(s), quote=True)


def J(nombre, defecto):
    try:
        return json.loads((DATA / nombre).read_text(encoding='utf-8'))
    except Exception:
        return defecto


CFG = J('config.json', {})
PARTES = J('parts.json', [])
CAPS = J('chapters.json', [])
FOTOS = J('photos.json', [])
COMP = J('components.json', {'vistas': [], 'componentes': []})
MATS = J('materials.json', [])
POST = J('postprocessing.json', {'lavado': [], 'curado': [], 'secado': []})
TANQ = J('resin_tanks.json', {'versiones': [], 'vida_por_material': []})
ERRS = J('errors.json', [])
DEFS = J('defects.json', [])
DIAG = J('diagnostics.json', {'categorias': [], 'arboles': []})
MANT = J('maintenance.json', {'grupos': [], 'actividades': []})
ACC = J('accessories.json', [])
KIT = J('kit.json', [])
VIDS = J('videos.json', [])
GLOS = J('glossary.json', [])
REFS = J('references.json', [])
P = {p['id']: p for p in FOTOS}
CAP = {c['n']: c for c in CAPS}

# Capítulo «hogar» de cada módulo: el PDF imprime el contenido completo solo allí; en los demás capítulos,
# una remisión. Los módulos con filtro data-material siempre se imprimen (son tablas cortas).
HOGAR_PREF = {'visor-componentes': 3, 'simulador-lfs': 1, 'selector-resinas': 12, 'matriz-materiales': 12, 'asistente-posprocesado': 21,
              'tabla-lavado': 21, 'tabla-curado': 22, 'tabla-vida-tanques': 8, 'diagnostico': 30, 'codigos-error': 31,
              'galeria-defectos': 28, 'tabla-mantenimiento': 26, 'calendario-mantenimiento': 26, 'registro-mantenimiento': 38,
              'control-tanques': 35, 'control-cartuchos': 35, 'control-solventes': 35, 'catalogo-accesorios': 33,
              'kit-laboratorio': 34, 'calculadora-costos': 36, 'biblioteca-videos': 39, 'glosario': 40, 'referencias': 41}


def _hogares():
    usos = {}
    for c in sorted(CAPS, key=lambda x: x['n']):
        for m in re.finditer(r'<div[^>]*class="module-embed"[^>]*>', c['html']):
            tag = m.group(0)
            mid = (re.search(r'data-mod="([^"]+)"', tag) or [None, None])[1]
            if mid and 'data-material=' not in tag:
                usos.setdefault(mid, []).append(c['n'])
    return {mid: (HOGAR_PREF[mid] if HOGAR_PREF.get(mid) in ns else ns[0]) for mid, ns in usos.items()}


HOGAR = _hogares()


def fecha_larga(iso):
    try:
        a, m, d = iso.split('-')
        return f'{int(d)} de {MESES[int(m) - 1]} de {a}'
    except Exception:
        return iso or ''


def norm(s):
    import unicodedata
    s = unicodedata.normalize('NFD', str(s or '').lower())
    return ''.join(ch for ch in s if unicodedata.category(ch) != 'Mn').replace('-', ' ').strip()


# ----------------------------------------------------------------- figuras
def figura(pid, pie=None, extra=''):
    p = P.get(pid)
    if not p:
        return f'<figure class="fig none"><div class="ph">Imagen «{E(pid)}» no registrada</div></figure>'
    cap = pie or p.get('descripcion', '')
    if p.get('tipo') == 'pendiente':
        arch = p.get('archivo', '')
        if arch and (LAB_DIR / arch).is_file():
            return f'<figure class="fig {extra}"><img src="{IMG}laboratorio/{E(arch)}" alt="{E(cap)}"><figcaption>{E(cap)} <span class="cr">Foto del laboratorio</span></figcaption></figure>'
        det = ' · '.join(x for x in [p.get('angulo'), p.get('distancia')] if x)
        return (f'<figure class="fig lab {extra}"><div class="ph"><b>FOTO PENDIENTE DEL LABORATORIO</b><span>{E(p.get("componente") or cap)}</span>'
                f'<span class="small">{E(det)}</span><code>{E(arch)}</code></div><figcaption>{E(cap)}</figcaption></figure>')
    return f'<figure class="fig {extra}"><img src="{IMG}{E(p.get("web", ""))}" alt="{E(cap)}"><figcaption>{E(cap)} <span class="cr">{E(p.get("credito", ""))}</span></figcaption></figure>'


def lista(xs):
    return '<ul>' + ''.join(f'<li>{E(x)}</li>' for x in xs) + '</ul>' if xs else ''


def fuente(u, t='Fuente'):
    return f'<a href="{E(u)}">{E(t)}</a>' if u else ''


# ----------------------------------------------------------------- módulos estáticos
def mat_match(row, m):
    r = norm(row.get('material'))
    return r in (norm(m.get('id')), norm(m.get('nombre')), norm((m.get('nombre') or '') + ' ' + (m.get('version') or '')))


def mats_filtrados(f):
    if not f:
        return MATS
    fs = [norm(x) for x in f.split(',') if x.strip()]
    ids = {norm(m.get('id')) for m in MATS}
    # id exacto si existe (así «grey» no incluye Grey Pro); si no, coincidencia dentro del nombre
    return [m for m in MATS if any((x == norm(m.get('id'))) if x in ids else (x in norm(m.get('nombre'))) for x in fs)]


def t_lavado(ms):
    filas = []
    for m in ms:
        for r in POST.get('lavado', []):
            if mat_match(r, m):
                filas.append(f'<tr><td>{E(m.get("nombre"))}</td><td>{E(r.get("version") or "—")}</td><td>{E(r.get("equipo"))}</td><td>{E(r.get("solvente"))}</td><td><b>{E(r.get("tiempo_min"))} min</b></td><td>{E(r.get("notas", ""))} {fuente(r.get("fuente"))}</td></tr>')
    if not filas:
        return '<p class="muted">Sin parámetros oficiales de lavado registrados para este material.</p>'
    return '<div class="table-wrap"><table class="t"><thead><tr><th>Material</th><th>Versión</th><th>Equipo</th><th>Solvente</th><th>Tiempo</th><th>Notas y fuente</th></tr></thead><tbody>' + ''.join(filas) + '</tbody></table></div>'


def t_curado(ms):
    filas = []
    for m in ms:
        for r in POST.get('curado', []):
            if mat_match(r, m):
                t = f'{E(r.get("temp_c"))} °C' if r.get('temp_c') not in (None, '') else '—'
                filas.append(f'<tr><td>{E(m.get("nombre"))}</td><td>{E(r.get("version") or "—")}</td><td>{E(r.get("equipo"))}</td><td><b>{t}</b></td><td><b>{E(r.get("tiempo_min"))} min</b></td><td>{E(r.get("notas", ""))} {fuente(r.get("fuente"))}</td></tr>')
    if not filas:
        return '<p class="muted">Sin parámetros oficiales de curado registrados para este material.</p>'
    return '<div class="table-wrap"><table class="t"><thead><tr><th>Material</th><th>Versión</th><th>Equipo</th><th>Temperatura</th><th>Tiempo</th><th>Notas y fuente</th></tr></thead><tbody>' + ''.join(filas) + '</tbody></table></div>'


def t_secado(ms):
    filas = [f'<li><b>{E(m.get("nombre"))}:</b> {E(r.get("indicacion"))} {fuente(r.get("fuente"))}</li>' for m in ms for r in POST.get('secado', []) if mat_match(r, m)]
    return '<h4>Secado antes del curado</h4><ul>' + ''.join(filas) + '</ul>' if filas else ''


def t_materiales(ms, detalle=True):
    out = ['<div class="table-wrap"><table class="t"><thead><tr><th>Material</th><th>Familia</th><th>Alturas de capa</th><th>Tanque</th><th>Plataforma</th><th>Vida útil</th></tr></thead><tbody>']
    fam = {'general': 'Propósito general', 'ingenieria': 'Ingeniería', 'especial': 'Especializado'}
    for m in ms:
        capas = ', '.join(str(x) for x in (m.get('alturas_capa_um') or [])) + (' µm' if m.get('alturas_capa_um') else '')
        out.append(f'<tr><td><b>{E(m.get("nombre"))}</b> {E(m.get("version") or "")}</td><td>{E(fam.get(m.get("familia"), m.get("familia", "")))}</td><td>{E(capas)}</td><td>{E(m.get("tanque", ""))}</td><td>{E(m.get("plataforma", ""))}</td><td>{E(m.get("vida_util", ""))}</td></tr>')
    out.append('</tbody></table></div>')
    if detalle:
        for m in ms:
            props = ''.join(f'<div><dt>{E(p.get("k"))}</dt><dd>{E(p.get("v"))}</dd></div>' for p in (m.get('propiedades') or []))
            out.append(f'<div class="bloque"><h4>{E(m.get("nombre"))} {E(m.get("version") or "")}</h4><p>{E(m.get("descripcion", ""))}</p>'
                       + (f'<dl class="kv">{props}</dl>' if props else '')
                       + (f'<div class="fila"><b>Aplicaciones</b><span>{E("; ".join(m.get("aplicaciones") or []))}</span></div>' if m.get('aplicaciones') else '')
                       + (f'<div class="fila"><b>Almacenamiento</b><span>{E(m.get("almacenamiento"))}</span></div>' if m.get('almacenamiento') else '')
                       + (f'<div class="fila"><b>Documentos</b><span>{fuente(m.get("tds_url"), "TDS")} {fuente(m.get("sds_url"), "SDS")}</span></div>' if m.get('tds_url') or m.get('sds_url') else '')
                       + '</div>')
    return ''.join(out)


def t_tanques(f):
    v = TANQ.get('versiones', [])
    vida = TANQ.get('vida_por_material', [])
    if f:
        fs = [norm(m.get('nombre')) for m in mats_filtrados(f)] or [norm(x) for x in f.split(',')]
        vida = [x for x in vida if any(y in norm(x.get('material')) for y in fs)]
    out = ''
    if v:
        out += '<div class="table-wrap"><table class="t"><thead><tr><th>Tanque</th><th>Compatibilidad</th><th>Características</th><th>Vida útil indicada</th></tr></thead><tbody>' + ''.join(
            f'<tr><td><b>{E(x.get("nombre"))}</b><br><span class="small muted">{E(x.get("notas", ""))}</span></td><td>{E(x.get("compatibilidad", ""))}</td><td>{lista(x.get("caracteristicas"))}</td><td>{E(x.get("vida_util", ""))} {fuente(x.get("fuente"))}</td></tr>' for x in v) + '</tbody></table></div>'
    if vida:
        out += '<div class="table-wrap"><table class="t"><caption>Vida útil por material</caption><thead><tr><th>Material</th><th>Tanque</th><th>Indicación</th></tr></thead><tbody>' + ''.join(
            f'<tr><td>{E(x.get("material"))}</td><td>{E(x.get("tanque", ""))}</td><td>{E(x.get("indicacion", ""))} {fuente((x.get("fuente") or "").split(" ; ")[0])}</td></tr>' for x in vida) + '</tbody></table></div>'
    return out or '<p class="muted">Sin datos de tanques.</p>'


def t_mantenimiento(hoja=False):
    out = []
    for g in MANT.get('grupos', []):
        acts = [a for a in MANT.get('actividades', []) if a.get('g') == g.get('id')]
        if not acts:
            continue
        if hoja:
            out.append(f'<div class="table-wrap"><table class="t form-t"><caption>{E(g.get("t"))}</caption><thead><tr><th>Actividad</th><th>Frecuencia</th><th>Última fecha</th><th>Próxima revisión</th><th>Responsable</th></tr></thead><tbody>'
                       + ''.join(f'<tr><td>{E(a.get("nombre"))}<br><span class="small muted">{E(a.get("equipo", ""))}</span></td><td>{E(a.get("frecuencia", ""))}</td><td></td><td></td><td></td></tr>' for a in acts) + '</tbody></table></div>')
        else:
            out.append(f'<div class="table-wrap"><table class="t"><caption>{E(g.get("t"))}</caption><thead><tr><th>Actividad</th><th>Equipo · componente</th><th>Frecuencia</th><th>Responsable</th><th>Origen</th></tr></thead><tbody>'
                       + ''.join(f'<tr><td><b>{E(a.get("nombre"))}</b>' + (f'<br><span class="small muted">Herramientas: {E(a.get("herramientas"))}</span>' if a.get('herramientas') else '')
                                 + f'</td><td>{E(a.get("equipo", ""))}' + (f' · {E(a.get("componente"))}' if a.get('componente') else '')
                                 + f'</td><td>{E(a.get("frecuencia", ""))}</td><td>{E(a.get("responsable", ""))}</td><td>' + ('<span class="tag oficial">Oficial</span>' if a.get('fuente') == 'oficial' else '<span class="tag acp">Laboratorio</span>') + f' {fuente(a.get("fuente_url"))}</td></tr>' for a in acts) + '</tbody></table></div>')
    return ''.join(out) or '<p class="muted">Sin programa de mantenimiento cargado.</p>'


FORM_COLS = {
    'control-tanques': ['Identificador', 'Versión', 'Material', 'Fecha de llenado', 'Última inspección', 'Estado', 'Observaciones'],
    'control-cartuchos': ['Identificador', 'Material', 'Lote', 'Vencimiento', 'Apertura', 'Restante (mL)', 'Estado'],
    'control-solventes': ['Equipo', 'Solvente', 'Fecha de llenado', 'Medición', 'Materiales lavados', 'Estado', 'Firma'],
    'registro-mantenimiento': ['Fecha', 'Equipo / n.º de serie', 'Actividad y componente', 'Problema / procedimiento', 'Estado final y próxima revisión', 'Responsable y firma'],
}


def formulario(cols, filas=8, alto=False):
    return (f'<div class="table-wrap"><table class="t form-t{" alto" if alto else ""}"><thead><tr>' + ''.join(f'<th>{E(c)}</th>' for c in cols) + '</tr></thead><tbody>'
            + ('<tr>' + '<td></td>' * len(cols) + '</tr>') * filas + '</tbody></table></div>')


def t_accesorios():
    clases = [('esencial', 'Esenciales'), ('recomendado', 'Recomendados'), ('consumible', 'Consumibles'), ('repuesto', 'Repuestos de emergencia'), ('mejora', 'Mejoras opcionales'), ('especializado', 'Especializados')]
    out = []
    for k, t in clases:
        xs = [a for a in ACC if a.get('clase') == k]
        if not xs:
            continue
        filas = []
        for a in xs:
            pr = a.get('precio')
            precio = f'{E(pr.get("moneda", "USD"))} {E(pr.get("valor"))} ({E(pr.get("fecha", ""))}) {fuente(pr.get("url"))}' if pr and pr.get('valor') not in (None, '') else 'Precio no publicado; solicitar cotización'
            filas.append(f'<tr><td><b>{E(a.get("nombre"))}</b>' + (' <span class="tag verificar">Descontinuado</span>' if a.get('descontinuado') else '') + f'<br><span class="small muted">{E(a.get("fabricante", ""))} · {E(a.get("pn") or "N.º de parte no publicado")}</span></td>'
                         f'<td>{E(a.get("funcion", ""))}</td><td>{E(a.get("compatibilidad", ""))}</td><td>{precio}</td><td>{E(a.get("disponibilidad", ""))}</td></tr>')
        out.append(f'<div class="table-wrap"><table class="t"><caption>{E(t)}</caption><thead><tr><th>Producto</th><th>Función</th><th>Compatibilidad</th><th>Precio (fecha)</th><th>Disponibilidad</th></tr></thead><tbody>' + ''.join(filas) + '</tbody></table></div>')
    return ''.join(out) or '<p class="muted">Sin catálogo cargado.</p>'


def t_kit():
    grupos = [('seguridad', 'Seguridad'), ('operacion', 'Operación'), ('limpieza', 'Limpieza'), ('repuestos', 'Repuestos')]
    out = []
    for k, t in grupos:
        xs = [x for x in KIT if x.get('grupo') == k]
        if xs:
            out.append(f'<div class="table-wrap"><table class="t"><caption>{E(t)}</caption><thead><tr><th>✓</th><th>Elemento</th><th>Función</th><th>Frecuencia</th><th>Prioridad</th><th>Cantidad</th></tr></thead><tbody>'
                       + ''.join(f'<tr><td>☐</td><td><b>{E(x.get("nombre"))}</b><br><span class="small muted">{E(x.get("almacenamiento", ""))}</span></td><td>{E(x.get("funcion", ""))}</td><td>{E(x.get("frecuencia", ""))}</td><td>{E(x.get("prioridad", ""))}</td><td></td></tr>' for x in xs) + '</tbody></table></div>')
    return ''.join(out) or '<p class="muted">Sin kit cargado.</p>'


def t_errores():
    sev = {'info': 'Información', 'aviso': 'Aviso', 'critico': 'Crítico'}
    out = []
    for e in ERRS:
        filas = ''.join(f'<div class="fila"><b>{k}</b><span>{v}</span></div>' for k, v in [
            ('Gravedad', E(sev.get(e.get('gravedad'), e.get('gravedad', '')))), ('Componente', E(e.get('componente', ''))), ('Descripción', E(e.get('descripcion', ''))),
            ('Causas', lista(e.get('causas'))), ('Comprobaciones', lista(e.get('comprobaciones'))), ('Solución', lista(e.get('solucion'))),
            ('Deténgase si', E(e.get('detener', ''))), ('Soporte', E(e.get('soporte', ''))), ('Fuente', fuente(e.get('url'), 'Formlabs'))] if v)
        out.append(f'<div class="bloque"><h4>{E(e.get("codigo") or "")} {E(e.get("mensaje") or "")}</h4><p class="muted">{E(e.get("titulo_es", ""))}</p>{filas}</div>')
    return ''.join(out) or '<p class="muted">Sin códigos de error cargados.</p>'


def t_defectos():
    cats = {'impresion': 'Impresión', 'lavado': 'Lavado', 'curado': 'Curado', 'diseno': 'Diseño'}
    out = []
    for d in DEFS:
        img = figura(d['img']) if d.get('img') and d['img'] in P else ''
        filas = ''.join(f'<div class="fila"><b>{k}</b><span>{v}</span></div>' for k, v in [
            ('Categoría', E(cats.get(d.get('cat'), d.get('cat', '')))), ('Cómo reconocerlo', E(d.get('reconocer', ''))), ('Causas', lista(d.get('causas'))),
            ('En PreForm', lista(d.get('preform'))), ('Inspeccionar', lista(d.get('inspeccionar'))), ('Solución', lista(d.get('solucion'))), ('Prevención', lista(d.get('prevencion')))] if v)
        cuerpo = f'<h4>{E(d.get("t"))}</h4><p>{E(d.get("desc", ""))}</p>{filas}'
        out.append(f'<div class="bloque def">{img}<div>{cuerpo}</div></div>' if img else f'<div class="bloque">{cuerpo}</div>')
    return ''.join(out) or '<p class="muted">Sin defectos cargados.</p>'


def t_diagnostico():
    tipos = {'stop': 'DETÉNGASE', 'escalar': 'ESCALAR', 'ok': 'RESUELTO', 'accion': 'ACCIÓN'}
    out = []
    for t in DIAG.get('arboles', []):
        nodos = t.get('nodos', {})
        vistos = set()

        def nodo(k, prof=0):
            if k in vistos or prof > 14:
                return f'<li class="muted">(continúa en el paso «{E(k)}» ya descrito)</li>'
            vistos.add(k)
            n = nodos.get(k, {})
            if 'q' in n:
                return f'<li><span class="q">{E(n["q"])}</span><ul>' + ''.join(f'<li><span class="op">{E(o.get("t"))} →</span><ul>{nodo(o.get("go"), prof + 1)}</ul></li>' for o in n.get('op', [])) + '</ul></li>'
            txt = ' '.join(x for x in [n.get('causa'), n.get('txt')] if x)
            extra = ' '.join(x for x in [('Siguiente: ' + n['siguiente']) if n.get('siguiente') else '', ('Soporte: ' + n['soporte']) if n.get('soporte') else ''] if x)
            return f'<li><span class="res {E(n.get("tipo", "accion"))}">{tipos.get(n.get("tipo"), "RESULTADO")}</span> {E(txt)} <span class="muted">{E(extra)}</span></li>'
        out.append(f'<div class="bloque arbol"><h4>{E(t.get("titulo"))}</h4><p class="muted small">Síntomas: {E("; ".join(t.get("sintomas") or []))}</p><ul>{nodo(t.get("inicio", "n1"))}</ul></div>')
    return ''.join(out) or '<p class="muted">Sin árboles de diagnóstico cargados.</p>'


def t_componentes():
    out = []
    for v in COMP.get('vistas', []):
        cs = [c for c in COMP.get('componentes', []) if c.get('vista') == v.get('id')]
        p = P.get(v.get('img'))
        if not p or p.get('tipo') == 'pendiente':
            continue
        pts = ''.join(f'<span class="pt" style="left:{c.get("x")}%;top:{c.get("y")}%">{i}</span>' for i, c in enumerate(cs, 1))
        ley = ''.join(f'<div><b>{i}.</b> <b>{E(c.get("nombre"))}</b> — {E(c.get("funcion", ""))}</div>' for i, c in enumerate(cs, 1))
        out.append(f'<div class="bloque"><h4>{E(v.get("t"))}</h4><div class="mapa"><img src="{IMG}{E(p.get("web"))}" alt="{E(v.get("t"))}">{pts}</div><p class="small muted">{E(p.get("credito", ""))}</p><div class="leyenda">{ley}</div></div>')
    return ''.join(out) or '<p class="muted">Sin mapa de componentes cargado.</p>'


def t_videos():
    if not VIDS:
        return '<p class="muted">Sin vídeos cargados.</p>'
    return '<div class="vids">' + ''.join(
        f'<div class="vid"><div class="qr" data-qr="{E(v.get("url"))}"></div><div><b>{E(v.get("t"))}</b>{E(v.get("canal", ""))} · {E(v.get("dur", ""))} · {E(v.get("modelo", ""))}<br>'
        f'<span class="muted">{E(v.get("tema", ""))}</span><br>Capítulos: {E(", ".join(str(x) for x in v.get("caps") or []))}<br><span class="u">{E(v.get("url"))}</span></div></div>' for v in VIDS) + '</div>'


def t_glosario():
    xs = sorted(GLOS, key=lambda g: norm(g.get('t')))
    return '<dl class="glos">' + ''.join(f'<div><dt>{E(g.get("t"))}' + (f' <span class="muted">({E(g.get("en"))})</span>' if g.get('en') and g.get('en') != g.get('t') else '') + f'</dt><dd>{E(g.get("def"))}</dd></div>' for g in xs) + '</dl>' if xs else '<p class="muted">Sin glosario cargado.</p>'


def t_referencias():
    tipos = [('manual', 'Manuales'), ('soporte', 'Artículos de soporte'), ('producto', 'Páginas de producto'), ('sds', 'Fichas de datos de seguridad (SDS)'), ('tds', 'Fichas técnicas (TDS)'), ('video', 'Vídeos'), ('tienda', 'Tienda y precios'), ('otro', 'Otras fuentes')]
    out = []
    for k, t in tipos:
        xs = [r for r in REFS if (r.get('tipo') or 'otro') == k]
        if xs:
            out.append(f'<h3>{E(t)}</h3><ol class="refs">' + ''.join(f'<li><b>{E(r.get("titulo"))}</b>. {E(r.get("autor", ""))}. {E(r.get("descripcion", ""))} <span class="u"><a href="{E(r.get("url"))}">{E(r.get("url"))}</a></span> (consultado {E(r.get("fecha", ""))}).</li>' for r in xs) + '</ol>')
    return ''.join(out) or '<p class="muted">Sin referencias cargadas.</p>'


SIM = ('<ol class="etapas"><li><b>Descenso.</b> La plataforma desciende hasta dejar el espesor de una capa de resina sobre la película flexible.</li>'
       '<li><b>Exposición.</b> La LPU se desplaza bajo el tanque; el láser atraviesa la ventana óptica y la película y solidifica la capa.</li>'
       '<li><b>Separación.</b> La película flexible se separa gradualmente de la capa curada; la plataforma sube una capa.</li>'
       '<li><b>Mezcla.</b> El mezclador recorre el tanque para mantener la resina homogénea.</li>'
       '<li><b>Llenado.</b> La impresora dispensa resina desde el cartucho para mantener el nivel.</li>'
       '<li><b>Fin.</b> La plataforma sube con la pieza invertida; sigue la retirada, el lavado y el curado.</li></ol>'
       '<p class="small muted">Simulación educativa disponible en el manual interactivo (Herramientas › Simulador del proceso LFS). Esquema simplificado y no a escala.</p>')

CALC = formulario(['Componente', 'Cálculo', 'Datos usados', 'Resultado (USD / B/.)'], 0) .replace('<tbody></tbody>', '<tbody>' + ''.join(
    f'<tr><td><b>{a}</b></td><td>{b}</td><td></td><td></td></tr>' for a, b in [
        ('Resina', 'Volumen (mL) × (1 + desperdicio) × precio por litro ÷ 1000'), ('Desgaste del tanque', 'Precio del tanque × horas del trabajo ÷ vida de referencia (h)'),
        ('Lavado', 'Precio del solvente por litro × litros por llenado ÷ trabajos por llenado'), ('Energía', 'Horas × consumo medido (kW) × tarifa por kWh'),
        ('Mano de obra', 'Horas del operador × costo por hora'), ('Otros consumibles', 'Importe directo'), ('Total del trabajo', 'Suma de los componentes'), ('Costo por pieza', 'Total ÷ número de piezas')]) + '</tbody>')


TITULOS = {'visor-componentes': 'Mapa de componentes', 'simulador-lfs': 'Simulador LFS (simulación educativa)', 'selector-resinas': 'Selector de resinas',
           'asistente-posprocesado': 'Lavado y curado por material', 'matriz-materiales': 'Matriz de materiales', 'diagnostico': 'Diagnóstico guiado',
           'codigos-error': 'Códigos de error y mensajes', 'galeria-defectos': 'Biblioteca de defectos', 'calendario-mantenimiento': 'Hoja de control del calendario de mantenimiento',
           'registro-mantenimiento': 'Formato de registro de mantenimiento', 'control-tanques': 'Formato de control de tanques', 'control-cartuchos': 'Formato de control de cartuchos',
           'control-solventes': 'Formato de control de solvente', 'catalogo-accesorios': 'Catálogo de accesorios', 'kit-laboratorio': 'Lista de inventario del kit',
           'calculadora-costos': 'Hoja de cálculo de costos', 'biblioteca-videos': 'Biblioteca de vídeos', 'glosario': 'Glosario', 'referencias': 'Referencias',
           'tabla-lavado': 'Parámetros de lavado', 'tabla-curado': 'Parámetros de curado', 'tabla-vida-tanques': 'Versiones y vida útil de los tanques', 'tabla-mantenimiento': 'Programa de mantenimiento'}


def modulo(mid, material=None, cap_n=None):
    hogar = HOGAR.get(mid)
    if not material and cap_n is not None and hogar is not None and hogar != cap_n:
        c = CAP.get(hogar, {})
        return (f'<div class="modulo ref"><div class="mcab">{E(TITULOS.get(mid, mid))}<span>Interactivo en el manual HTML</span></div>'
                f'<p>La versión impresa completa está en el <a href="#cap-{hogar}">capítulo {hogar}. {E(c.get("titulo", ""))}</a>.</p></div>')
    tit = TITULOS.get(mid, mid)
    ms = mats_filtrados(material)
    cuerpo = {
        'visor-componentes': t_componentes, 'simulador-lfs': lambda: SIM, 'selector-resinas': lambda: t_materiales(ms), 'matriz-materiales': lambda: t_materiales(ms, False),
        'asistente-posprocesado': lambda: t_lavado(ms) + t_curado(ms) + t_secado(ms) + '<p class="small muted">Si una combinación de material, versión y equipo no aparece, no hay un procedimiento confirmado: no extrapole parámetros.</p>',
        'tabla-lavado': lambda: t_lavado(ms), 'tabla-curado': lambda: t_curado(ms) + t_secado(ms), 'tabla-vida-tanques': lambda: t_tanques(material),
        'tabla-mantenimiento': t_mantenimiento, 'calendario-mantenimiento': lambda: t_mantenimiento(hoja=True),
        'registro-mantenimiento': lambda: formulario(FORM_COLS['registro-mantenimiento'], 8, True),
        'control-tanques': lambda: formulario(FORM_COLS['control-tanques']), 'control-cartuchos': lambda: formulario(FORM_COLS['control-cartuchos']),
        'control-solventes': lambda: formulario(FORM_COLS['control-solventes']), 'catalogo-accesorios': t_accesorios, 'kit-laboratorio': t_kit,
        'calculadora-costos': lambda: CALC, 'biblioteca-videos': t_videos, 'glosario': t_glosario, 'referencias': t_referencias,
        'codigos-error': t_errores, 'galeria-defectos': t_defectos, 'diagnostico': t_diagnostico,
    }.get(mid)
    html_c = cuerpo() if cuerpo else '<p class="muted">Contenido interactivo disponible en el manual HTML.</p>'
    nota = 'Versión impresa · interactivo en el manual HTML' if mid in ('visor-componentes', 'simulador-lfs', 'diagnostico', 'calendario-mantenimiento', 'registro-mantenimiento', 'control-tanques', 'control-cartuchos', 'control-solventes', 'calculadora-costos', 'kit-laboratorio') else ''
    return f'<div class="modulo"><div class="mcab">{E(tit)}<span>{E(nota)}</span></div>{html_c}</div>'


# ----------------------------------------------------------------- transformación de capítulos
SIG = {'danger': ('PELIGRO', '!'), 'warning': ('ADVERTENCIA', '!'), 'caution': ('PRECAUCIÓN', '!'), 'notice': ('AVISO', 'i'), 'tip': ('CONSEJO', '★'),
       'verificar': ('PENDIENTE DE CONFIRMAR', '?'), 'acp': ('RECOMENDACIÓN DEL LABORATORIO', 'L'), 'oficial': ('INDICACIÓN OFICIAL', '✓')}


def clases(el):
    return (el.get('class') or '').split()


def reemplazar(el, html_nuevo):
    nuevos = [n for n in LH.fragments_fromstring(html_nuevo) if not isinstance(n, str)]
    padre = el.getparent()
    i = padre.index(el)
    cola = el.tail
    padre.remove(el)
    for k, n in enumerate(nuevos):
        padre.insert(i + k, n)
    if nuevos:
        nuevos[-1].tail = (nuevos[-1].tail or '') + (cola or '')
    elif cola:
        if i > 0:
            padre[i - 1].tail = (padre[i - 1].tail or '') + cola
        else:
            padre.text = (padre.text or '') + cola


def transformar(c):
    raiz = LH.fragment_fromstring('<div>' + c['html'] + '</div>')
    # figuras
    for f in list(raiz.iter('figure')):
        cl = clases(f)
        if 'fig' not in cl:
            continue
        if 'diagram' in cl:
            continue
        pid = f.get('data-img')
        cap = f.find('figcaption')
        reemplazar(f, figura(pid, cap.text_content().strip() if cap is not None else None))
    # avisos
    for d in list(raiz.iter('div')):
        cl = clases(d)
        if 'callout' not in cl:
            continue
        tipo = next((t for t in SIG if t in cl), 'notice')
        sig, sim = SIG[tipo]
        cuerpo = LH.fragment_fromstring('<div class="cb"></div>')
        cuerpo.text = d.text
        d.text = None
        for ch in list(d):
            cuerpo.append(ch)
        b = LH.fragment_fromstring(f'<b class="sig">{E(sig + (" · " + d.get("data-t") if d.get("data-t") else ""))}</b>')
        br = LH.fragment_fromstring('<br>')
        br.tail = cuerpo.text
        cuerpo.text = None
        cuerpo.insert(0, b)
        cuerpo.insert(1, br)
        d.append(LH.fragment_fromstring(f'<div class="ico">{E(sim)}</div>'))
        d.append(cuerpo)
    # procedimientos
    for d in list(raiz.iter('div')):
        if 'proc' not in clases(d):
            continue
        meta = d.find('dl')
        nivel = ''
        if meta is not None and 'proc-meta' in clases(meta):
            filas, dt = [], None
            for ch in meta:
                if ch.tag == 'dt':
                    dt = ch
                elif ch.tag == 'dd' and dt is not None:
                    inner = (ch.text and E(ch.text) or '') + ''.join(LH.tostring(x, encoding='unicode') for x in ch)
                    filas.append(f'<tr><th>{E(dt.text_content())}</th><td>{inner}</td></tr>')
                    if 'nivel-' in inner and not nivel:
                        m = re.search(r'<span class="tag nivel-[^"]+">[^<]*</span>', inner)
                        nivel = m.group(0) if m else ''
                    dt = None
            reemplazar(meta, '<table class="meta">' + ''.join(filas) + '</table>')
        cab = LH.fragment_fromstring(f'<div class="proc-cab"><span class="pi">P</span><div><small>Procedimiento</small><b>{E(d.get("data-t") or "Procedimiento")}</b></div>{nivel}</div>')
        d.insert(0, cab)
        for k, t in (('verify', 'Cómo comprobar el resultado'), ('stop', 'Detenga el trabajo y pida asistencia si…')):
            for v in d:
                if k in clases(v):
                    h = LH.fragment_fromstring(f'<b class="vh">{t}</b>')
                    h.tail = v.text
                    v.text = None
                    v.insert(0, h)
    # listas de verificación
    for u in list(raiz.iter('ul')):
        if 'checklist' not in clases(u):
            continue
        caja = LH.fragment_fromstring(f'<div class="checklist-box"><div class="cl-cab"><span class="pi">✓</span><div><small>Lista de verificación</small><b>{E(u.get("data-t") or "Lista")}</b></div><span class="firma">Fecha: ________ · Firma: ______________</span></div></div>')
        padre = u.getparent()
        i = padre.index(u)
        cola = u.tail
        u.tail = None
        padre.remove(u)
        caja.append(u)
        caja.tail = cola
        padre.insert(i, caja)
    # módulos
    for d in list(raiz.iter('div')):
        if 'module-embed' in clases(d):
            reemplazar(d, modulo(d.get('data-mod'), d.get('data-material'), c['n']))
    # secciones: número separado
    for s in raiz.iter('section'):
        h2 = s.find('h2')
        if h2 is not None:
            t = h2.text_content().strip()
            m = re.match(r'(\d+(?:\.\d+)*)\s+(.*)', t, re.S)
            if m:
                for ch in list(h2):
                    h2.remove(ch)
                h2.text = None
                n = LH.fragment_fromstring(f'<span class="n">{E(m.group(1))}</span>')
                n.tail = ' ' + m.group(2)
                h2.insert(0, n)
    # enlaces del manual interactivo (#/...) → texto
    for a in list(raiz.iter('a')):
        h = a.get('href') or ''
        if h.startswith('#/'):
            a.tag = 'span'
            a.attrib.pop('href', None)
            a.set('class', 'ui-ref')
    out = (raiz.text or '') + ''.join(LH.tostring(ch, encoding='unicode') for ch in raiz)
    return out


# ----------------------------------------------------------------- documento
def documento(pags):
    pg = lambda a: str(pags.get(a, '')) if pags else '000'
    titulo = CFG.get('titulo_portada', 'FORMLABS FORM 3+')
    url = CFG.get('url_publicacion') or ''
    portada_img = P.get(CFG.get('portada'))
    foto = f'<div class="foto"><img src="{IMG}{E(portada_img.get("web"))}" alt=""><span class="cr">{E(portada_img.get("credito", ""))}</span></div>' if portada_img and portada_img.get('tipo') != 'pendiente' else ''
    qr = (f'<div class="q" data-qr="{E(url)}"></div>' if url else '<div class="q vacio">Espacio reservado para el código QR de la versión en línea</div>')
    h = ['<!doctype html><html lang="es"><head><meta charset="utf-8">',
         f'<title>{E(CFG.get("titulo", "Manual Formlabs Form 3+"))} v{E(CFG.get("version", "1.0"))}</title>',
         f'<meta name="author" content="{E(CFG.get("autor", ""))}"><link rel="stylesheet" href="estilos_impresion.css"><style>']
    for c in CAPS:
        t = f'{c["n"]} · {c["titulo"]}'.replace('"', '\\"')
        h.append(f'@page cap{c["n"]} {{ @top-right {{ content: "{t}"; font: 600 7.5pt "Segoe UI", Arial, sans-serif; color: #0B4F8C; vertical-align: bottom; padding-bottom: 3mm; }} }} .capitulo.c{c["n"]} {{ page: cap{c["n"]}; }}')
    h.append('</style></head><body>')
    # Portada
    h.append(f'''<section class="portada" id="portada"><div class="rejilla"></div>
<div class="cab"><img src="../../02_Prototipo_Navegable/assets/img/logo-acp-blanco.png" alt="Canal de Panamá"><span class="sep"></span><div class="org"><b>{E(CFG.get("division"))}</b>{E(CFG.get("laboratorio"))}</div></div>
{foto}
<div class="txt"><div class="eyebrow">Manual técnico · Versión {E(CFG.get("version"))}</div><h1>{E(titulo)}</h1><div class="barra"></div><p class="sub">{E(CFG.get("subtitulo"))}</p></div>
<div class="datos"><b>{E(CFG.get("institucion"))}</b><br>{E(CFG.get("division"))} · {E(CFG.get("laboratorio"))}<br>Elaborado por: <b>{E(CFG.get("autor"))}</b><br>Versión {E(CFG.get("version"))} · {E(fecha_larga(CFG.get("fecha")))}</div>
<div class="qr-box">{qr}{"Versión interactiva" if url else "QR pendiente de la URL de publicación"}</div></section>''')
    # Información del documento
    filas = [('Título', titulo), ('Subtítulo', CFG.get('subtitulo')), ('Equipo', CFG.get('equipo')), ('Institución', CFG.get('institucion')), ('División', CFG.get('division')),
             ('Área', CFG.get('laboratorio')), ('Elaborado por', CFG.get('autor')), ('Versión', CFG.get('version')), ('Fecha de elaboración', fecha_larga(CFG.get('fecha'))),
             ('Fecha de consulta de las fuentes', fecha_larga(CFG.get('fecha'))), ('Idioma', CFG.get('idioma')),
             ('Formatos', 'PDF (este documento) y manual interactivo HTML (02_Prototipo_Navegable/Manual-Form3Plus.html)'),
             ('Fuente principal', 'Manual de la Form 3+ en español, REV 01 (Formlabs), artículos de soporte y fichas técnicas de Formlabs citados en cada capítulo')]
    h.append('<section class="pag-ini salto" id="informacion"><h1>Información del documento</h1><table class="info">' + ''.join(f'<tr><th>{E(a)}</th><td>{E(b)}</td></tr>' for a, b in filas) + '</table>')
    h.append('<h2>Control de versiones</h2><table class="info"><tr><th style="width:12%">Versión</th><th style="width:16%">Fecha</th><th>Descripción</th><th style="width:18%">Responsable</th></tr>'
             + ''.join(f'<tr><td>{E(v.get("v"))}</td><td>{E(v.get("f"))}</td><td>{E(v.get("d"))}</td><td>{E(v.get("r"))}</td></tr>' for v in CFG.get('versiones', [])) + '</table>')
    h.append('<h2>Avisos</h2>' + CFG.get('avisos', '') + '<h2>Cómo usar este manual</h2>' + CFG.get('comoUsar', '').replace('<kbd>Ctrl</kbd> + <kbd>K</kbd>', '<kbd>Ctrl</kbd> + <kbd>K</kbd> (versión HTML)') + '</section>')
    # Índice
    h.append('<section class="pag-ini salto" id="indice"><h1>Índice</h1><div class="indice">')
    h.append(f'<a href="#guia"><span class="n"></span>Guía rápida de impresión<span class="dots"></span><span class="pg">{pg("guia")}</span></a>')
    for p in PARTES:
        h.append(f'<div class="ip"><a href="#parte-{E(p["id"])}">Parte {E(p["id"])} · {E(p["titulo"])}</a></div>')
        for n in p['caps']:
            c = CAP.get(n)
            if not c:
                continue
            h.append(f'<a class="ic" href="#cap-{n}"><span class="n">{n}</span>{E(c["titulo"])}<span class="dots"></span><span class="pg">{pg("cap-" + str(n))}</span></a>')
            for s in c.get('secciones', []):
                h.append(f'<a class="is" href="#{E(s["sid"])}"><span class="n">{E(s["id"])}</span>{E(s["t"])}<span class="dots"></span><span class="pg">{pg(s["sid"])}</span></a>')
    h.append('<div class="ip">Anexos</div>')
    for a, t in (('anexo-42', '42 · Investigación fotográfica: imágenes oficiales utilizadas'), ('anexo-43', '43 · Fotografías que tomará el laboratorio'), ('anexo-formatos', 'Formatos imprimibles')):
        h.append(f'<a class="ic" href="#{a}"><span class="n"></span>{E(t)}<span class="dots"></span><span class="pg">{pg(a)}</span></a>')
    h.append('</div></section>')
    # Guía rápida
    h.append('<section class="pag-ini salto" id="guia"><h1>Guía rápida de impresión</h1><p>Secuencia mínima para una impresión segura. Cada paso remite al capítulo con el procedimiento completo.</p><ol class="pasos">'
             + ''.join(f'<li><b>{E(x["t"])}</b><span>{E(x["d"])} <a href="{E(x["ref"])}">{E(x["refT"])}</a>.</span></li>' for x in CFG.get('guiaRapida', [])) + '</ol>'
             + f'<div class="callout danger"><div class="ico">!</div><div class="cb"><b class="sig">PELIGRO · DETÉNGASE Y AVISE</b><br>{E(CFG.get("detengase"))}</div></div></section>')
    # Partes y capítulos
    for p in PARTES:
        caps = [CAP[n] for n in p['caps'] if n in CAP]
        h.append(f'<section class="parte" id="parte-{E(p["id"])}"><div class="num">{E(p["id"])}</div><div class="lbl">Parte {E(p["id"])}</div><h1>{E(p["titulo"])}</h1><div class="barra"></div><ol>'
                 + ''.join(f'<li><span>{c["n"]}</span>{E(c["titulo"])}</li>' for c in caps) + '</ol></section>')
        for c in caps:
            secs = c.get('secciones', [])
            mini = '<nav class="mini-toc">' + ''.join(f'<a href="#{E(s["sid"])}"><b>{E(s["id"])}</b>{E(s["t"])}</a>' for s in secs) + '</nav>' if len(secs) > 2 else ''
            h.append(f'<article class="capitulo c{c["n"]}" id="cap-{c["n"]}"><header class="cap-cab"><div class="cap-num">{c["n"]}</div><div><div class="eyebrow">Parte {E(p["id"])} · {E(p["titulo"])}</div>'
                     f'<h1>{E(c["titulo"])}</h1><p class="resumen">{E(c.get("resumen"))}</p><div class="meta">Nivel: <b>{E(c.get("nivel", "Todos"))}</b> · {len(secs)} secciones</div></div></header>{mini}{transformar(c)}</article>')
    # Anexo 42: imágenes oficiales
    ofi = [x for x in FOTOS if x.get('tipo') != 'pendiente']
    h.append('<section class="apendice" id="anexo-42"><h1>42 · Investigación fotográfica: imágenes oficiales utilizadas</h1>'
             '<p>Imágenes reales de la Form 3+ y de la generación Form 3 obtenidas de fuentes oficiales de Formlabs, revisadas una por una para descartar otros modelos (Form 4, Form 3L, Form 2). Se reproducen con crédito «© Formlabs» para capacitación interna; confirme los permisos antes de cualquier distribución externa. Las ilustraciones propias se identifican como tales.</p>'
             '<div class="table-wrap"><table class="t"><thead><tr><th>Identificador</th><th>Descripción</th><th>Modelo</th><th>Capítulos</th><th>Origen</th></tr></thead><tbody>'
             + ''.join(f'<tr><td><code>{E(x["id"])}</code></td><td>{E(x.get("descripcion", ""))}</td><td>{E(x.get("modelo", ""))}</td><td>{E(", ".join(str(n) for n in x.get("caps") or []))}</td><td>{fuente(x.get("pagina") or x.get("origen_url"), "Página")} <span class="small muted">{E(x.get("credito", ""))}</span></td></tr>' for x in ofi)
             + '</tbody></table></div></section>')
    # Anexo 43: fotos del laboratorio
    pen = [x for x in FOTOS if x.get('tipo') == 'pendiente']
    h.append('<section class="apendice" id="anexo-43"><h1>43 · Fotografías que tomará el laboratorio</h1>'
             '<p>Lista de fotografías propias necesarias para completar el manual. Guarde cada foto con el nombre indicado en <code>02_Prototipo_Navegable/assets/images/laboratorio/</code>: el manual interactivo la muestra automáticamente y el PDF la incluye al volver a generarlo. Si el componente es interno y no accesible al operador, no desmonte el equipo: use la documentación oficial.</p>'
             '<div class="table-wrap"><table class="t"><thead><tr><th>Archivo y capítulo</th><th>Componente y objetivo</th><th>Ángulo y distancia</th><th>Elementos visibles</th><th>Seguridad</th></tr></thead><tbody>'
             + ''.join(f'<tr><td><code>{E(x.get("archivo"))}</code><br>Cap. {E(x.get("cap", ""))}</td><td><b>{E(x.get("componente", ""))}</b><br>{E(x.get("objetivo", ""))}</td><td>{E(x.get("angulo", ""))}<br>{E(x.get("distancia", ""))}</td><td>{E(x.get("elementos", ""))}</td><td>{E(x.get("seguridad", ""))}</td></tr>' for x in pen)
             + '</tbody></table></div></section>')
    # Formatos
    enc = '<div class="encab"><div>Equipo / n.º de serie:</div><div>Mes y año:</div><div>Responsable:</div></div>'
    h.append('<section class="apendice" id="anexo-formatos"><h1>Formatos imprimibles</h1><p>Formatos para uso en papel cuando no haya una computadora junto al equipo. Transcriba después los datos al manual interactivo (capítulos 35 y 38).</p></section>')
    for cod, t, cols, n in (('F-38-01', 'Registro de mantenimiento', FORM_COLS['registro-mantenimiento'], 14), ('F-35-01', 'Control de tanques de resina', FORM_COLS['control-tanques'], 18),
                            ('F-35-02', 'Control de cartuchos de resina', FORM_COLS['control-cartuchos'], 18), ('F-35-03', 'Control de solvente de lavado', FORM_COLS['control-solventes'], 18)):
        h.append(f'<section class="formato"><h2>{cod} · {E(t)}</h2>{enc}{formulario(cols, n, cod == "F-38-01")}</section>')
    h.append(f'<section class="formato"><h2>F-36-01 · Hoja de cálculo de costos</h2>{enc}{CALC}<p class="small muted">Estimación orientativa. Anote la fecha y el origen de cada precio. 1 B/. = 1 USD.</p></section>')
    # Contraportada
    h.append(f'<section class="contra"><img src="../../02_Prototipo_Navegable/assets/img/logo-acp-blanco.png" alt="Canal de Panamá"><b>{E(CFG.get("titulo"))} · Versión {E(CFG.get("version"))}</b>'
             f'<p>{E(CFG.get("subtitulo"))}</p><p>{E(CFG.get("institucion"))} · {E(CFG.get("division"))} · {E(CFG.get("laboratorio"))}</p><p>Elaborado por {E(CFG.get("autor"))} · {E(fecha_larga(CFG.get("fecha")))}</p>'
             '<p class="small">Documento de uso interno. Formlabs, Form 3+, PreForm, Form Wash y Form Cure son marcas de Formlabs.</p></section>')
    h.append('<script src="qrcode.js"></script><script>document.querySelectorAll("[data-qr]").forEach(function(e){try{var q=qrcode(0,"M");q.addData(e.getAttribute("data-qr"));q.make();e.innerHTML=q.createSvgTag({cellSize:4,margin:1,scalable:true});}catch(x){}});</script>')
    h.append('</body></html>')
    return '\n'.join(h)


# ----------------------------------------------------------------- impresión
def edge():
    for e in EDGE:
        if Path(e).is_file():
            return e
    sys.exit('No se encontró Microsoft Edge.')


def imprimir(html_txt, destino):
    HTML_IMP.write_text(html_txt, encoding='utf-8')
    perfil = FUENTE / '.perfil_edge'
    if destino.exists():
        destino.unlink()
    cmd = [edge(), '--headless=new', '--disable-gpu', '--no-pdf-header-footer', f'--user-data-dir={perfil}', '--virtual-time-budget=20000',
           '--run-all-compositor-stages-before-draw', f'--print-to-pdf={destino}', HTML_IMP.resolve().as_uri()]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=900)
    for _ in range(60):
        if destino.exists() and destino.stat().st_size > 0:
            break
        time.sleep(1)
    shutil.rmtree(perfil, ignore_errors=True)
    if not destino.exists():
        sys.exit('Edge no generó el PDF.')


def paginas_destino(pdf):
    """Lee los enlaces internos del índice: destino (id) -> número de página (1..n)."""
    d = fitz.open(pdf)
    res = {}
    for pg in d:
        for l in pg.get_links():
            nd = l.get('nameddest') or ''
            if nd and l.get('page', -1) >= 0 and nd not in res:
                res[nd] = l['page'] + 1
    d.close()
    return res


def comprimir_imagenes(d, umbral=150_000, calidad=85):
    """Convierte a JPEG, en su mismo objeto, las imágenes grandes guardadas sin pérdida.
    No toca el contenido de las páginas ni sus recursos (patrones, máscaras de transparencia)."""
    antes = despues = n = 0
    for x in range(1, d.xref_length()):
        try:
            if d.xref_get_key(x, 'Subtype')[1] != '/Image':
                continue
            filtro = d.xref_get_key(x, 'Filter')[1]
            if 'DCT' in filtro or 'JPX' in filtro or d.xref_get_key(x, 'ImageMask')[1] == 'true':
                continue
            raw = d.xref_stream_raw(x)
            if len(raw) < umbral:
                continue
            pix = fitz.Pixmap(d, x)
            if pix.alpha:
                pix = fitz.Pixmap(pix, 0)
            if pix.colorspace is None:
                continue
            if pix.colorspace.n not in (1, 3):
                pix = fitz.Pixmap(fitz.csRGB, pix)
            jpg = pix.tobytes('jpg', jpg_quality=calidad)
            if len(jpg) > len(raw) * 0.8:
                continue
            d.update_stream(x, jpg, new=False, compress=False)
            d.xref_set_key(x, 'Filter', '/DCTDecode')
            d.xref_set_key(x, 'DecodeParms', 'null')
            d.xref_set_key(x, 'ColorSpace', '/DeviceGray' if pix.n == 1 else '/DeviceRGB')
            d.xref_set_key(x, 'BitsPerComponent', '8')
            antes += len(raw)
            despues += len(jpg)
            n += 1
        except Exception as e:
            print(f'  Aviso: imagen {x} sin recomprimir ({e})')
    return n, antes, despues


def main():
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass
    FUENTE.mkdir(parents=True, exist_ok=True)
    qr_src = RAIZ / '02_Prototipo_Navegable' / 'assets' / 'js' / 'vendor' / 'qrcode.js'
    shutil.copy2(qr_src, FUENTE / 'qrcode.js')
    tmp = FUENTE / '_pasada.pdf'
    imprimir(documento(None), tmp)
    pags = paginas_destino(tmp)
    for i in range(3):
        imprimir(documento(pags), tmp)
        nuevas = paginas_destino(tmp)
        if nuevas == pags:
            break
        pags = nuevas
    # Marcadores y metadatos
    d = fitz.open(tmp)
    toc = [[1, 'Portada', 1], [1, 'Información del documento', pags.get('informacion', 2)], [1, 'Índice', pags.get('indice', 3)], [1, 'Guía rápida de impresión', pags.get('guia', 4)]]
    for p in PARTES:
        toc.append([1, f'Parte {p["id"]} · {p["titulo"]}', pags.get('parte-' + p['id'], 1)])
        for n in p['caps']:
            c = CAP.get(n)
            if not c:
                continue
            toc.append([2, f'{n}. {c["titulo"]}', pags.get(f'cap-{n}', 1)])
            for s in c.get('secciones', []):
                toc.append([3, f'{s["id"]} {s["t"]}', pags.get(s['sid'], pags.get(f'cap-{n}', 1))])
    toc.append([1, 'Anexos', pags.get('anexo-42', d.page_count)])
    for a, t in (('anexo-42', '42 · Investigación fotográfica'), ('anexo-43', '43 · Fotografías que tomará el laboratorio'), ('anexo-formatos', 'Formatos imprimibles')):
        toc.append([2, t, pags.get(a, d.page_count)])
    d.set_toc(toc)
    d.set_metadata({'title': f'{CFG.get("titulo_portada")} — {CFG.get("subtitulo")}', 'author': CFG.get('autor', ''), 'subject': f'{CFG.get("institucion")} · {CFG.get("division")} · {CFG.get("laboratorio")}',
                    'keywords': 'Formlabs Form 3+, LFS, estereolitografía, mantenimiento, diagnóstico, posprocesado, Grey Resin, Flame Retardant Resin', 'creator': 'Manual Formlabs Form 3+ v' + CFG.get('version', '1.0'), 'producer': 'Microsoft Edge + PyMuPDF'})
    d.set_page_labels([{'startpage': 0, 'prefix': '', 'style': 'D', 'firstpagenum': 1}])
    try:
        d.set_pagemode('UseOutlines')
    except Exception:
        pass
    # Recompresión de imágenes: reduce el PDF de ~95 MB a ~64 MB sin pérdida visible (unos 5 minutos).
    # Use «py _herramientas/generar_pdf.py --sin-comprimir» para una prueba rápida.
    # No use Document.rewrite_images: pierde los patrones del fondo de la portada.
    if '--sin-comprimir' not in sys.argv:
        print('Recomprimiendo imágenes del PDF (unos minutos)…', flush=True)
        n, antes, despues = comprimir_imagenes(d)
        print(f'  {n} imágenes: {antes / 1e6:.1f} MB → {despues / 1e6:.1f} MB')
    if PDF_FINAL.exists():
        PDF_FINAL.unlink()
    d.save(PDF_FINAL, garbage=3, deflate=True)
    n = d.page_count
    d.close()
    tmp.unlink(missing_ok=True)
    print(f'PDF generado: {PDF_FINAL.relative_to(RAIZ)} · {n} páginas · {len(toc)} marcadores')


if __name__ == '__main__':
    main()
