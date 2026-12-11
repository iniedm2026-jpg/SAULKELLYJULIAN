# -*- coding: utf-8 -*-
"""
Compilador del Manual Formlabs Form 3+ (v1.0).

Une los capítulos (fuente/capitulos/capNN.html), los datos (fuente/datos/*.json)
y las imágenes (03_Recursos_Visuales) y genera:
  02_Prototipo_Navegable/data/*.json      datos legibles por persona (fuente publicada)
  02_Prototipo_Navegable/data/datos.js    mismo contenido para abrir el manual con doble clic (file://)
  02_Prototipo_Navegable/assets/images/   imágenes optimizadas para la web
  _herramientas/informe_compilacion.md    validación: imágenes, enlaces, anclas y módulos

Uso (desde cualquier carpeta):  py "_herramientas/compilar.py"   [--sin-imagenes]
Requiere Python 3.10+ y Pillow.
"""
import json, re, sys, shutil, html
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
FUENTE = RAIZ / '_herramientas' / 'fuente'
WEB = RAIZ / '02_Prototipo_Navegable'
DATA = WEB / 'data'
IMG_OUT = WEB / 'assets' / 'images'
RECURSOS = RAIZ / '03_Recursos_Visuales'
MAX_W = 1600

sys.path.insert(0, str(Path(__file__).resolve().parent))
from configuracion import CONFIG, PARTES  # noqa: E402

MODULOS = {'visor-componentes', 'simulador-lfs', 'selector-resinas', 'asistente-posprocesado', 'matriz-materiales', 'diagnostico',
           'codigos-error', 'galeria-defectos', 'calendario-mantenimiento', 'registro-mantenimiento', 'control-tanques', 'control-cartuchos',
           'control-solventes', 'catalogo-accesorios', 'kit-laboratorio', 'calculadora-costos', 'biblioteca-videos', 'glosario', 'referencias',
           'tabla-lavado', 'tabla-curado', 'tabla-vida-tanques', 'tabla-mantenimiento'}
REVISAR = [(r'Form\s*4', 'menciona Form 4: confirme que no se presenta como Form 3+'),
           (r'desag[üu]e', 'menciona desagüe: confirme que no se recomienda verter'),
           (r'desactiv\w*\s+(el\s+|los\s+)?(sensor|interbloqueo|enclavamiento)', 'menciona desactivar sensores o interbloqueos'),
           (r'puente(ar|e)\b|bypass', 'menciona puentear o bypass')]

avisos = []
def aviso(tipo, txt):
    avisos.append((tipo, txt))


def leer_json(p, defecto=None):
    try:
        return json.loads(p.read_text(encoding='utf-8-sig'))
    except FileNotFoundError:
        return defecto
    except json.JSONDecodeError as e:
        aviso('ERROR', f'JSON no válido en {p.name}: {e}')
        return defecto


# ---------------------------------------------------------------- capítulos
def capitulos():
    caps = []
    for f in sorted((FUENTE / 'capitulos').glob('cap[0-9][0-9].html')):
        txt = f.read_text(encoding='utf-8-sig')
        m = re.match(r'\s*<!--\s*meta\s*(\{.*?\})\s*-->', txt, re.S)
        if not m:
            aviso('ERROR', f'{f.name}: falta la línea <!--meta {{...}}-->'); continue
        try:
            meta = json.loads(m.group(1))
        except json.JSONDecodeError as e:
            aviso('ERROR', f'{f.name}: metadatos no válidos: {e}'); continue
        cuerpo = txt[m.end():].strip()
        n = int(meta.get('n') or int(f.stem[3:]))
        secs = []
        for sm in re.finditer(r'<section[^>]*\bid="(s\d+-\d+)"[^>]*>\s*<h2[^>]*>(.*?)</h2>', cuerpo, re.S):
            h2 = re.sub(r'<[^>]+>', '', sm.group(2)).strip()
            nm = re.match(r'(\d+(?:\.\d+)*)\s+(.*)', h2, re.S)
            secs.append({'id': nm.group(1) if nm else '', 'sid': sm.group(1), 't': html.unescape(nm.group(2) if nm else h2).strip()})
            if not sm.group(1).startswith(f's{n}-'):
                aviso('AVISO', f'cap{n:02d}: la sección {sm.group(1)} no sigue el formato s{n}-M')
        anclas = [a for a in re.findall(r'\bid="([^"]+)"', cuerpo) if not re.match(r's\d+-\d+$', a)]
        caps.append({'n': n, 'id': meta.get('id', f'cap{n}'), 'titulo': meta.get('titulo', f'Capítulo {n}'),
                     'resumen': meta.get('resumen', ''), 'nivel': meta.get('nivel', 'Todos'), 'icon': meta.get('icon', 'book'),
                     'secciones': secs, 'anclas': anclas, 'html': cuerpo, '_archivo': f.name})
    caps.sort(key=lambda c: c['n'])
    return caps


# ---------------------------------------------------------------- fotos
def fotos_y_imagenes(optimizar=True):
    fotos, vistos = [], {}
    for f in sorted((FUENTE / 'datos').glob('fotos_*.json')):
        for p in leer_json(f, []) or []:
            if not isinstance(p, dict) or not p.get('id'):
                continue
            if p['id'] in vistos:
                aviso('AVISO', f"Imagen duplicada «{p['id']}» en {f.name} (se conserva la de {vistos[p['id']]})"); continue
            vistos[p['id']] = f.name
            p['_origen'] = f.name
            fotos.append(p)
    try:
        from PIL import Image
    except ImportError:
        Image = None
        aviso('AVISO', 'Pillow no está instalado: las imágenes se copian sin optimizar')
    final = []
    for p in fotos:
        if p.get('tipo') == 'pendiente':
            p['archivo'] = Path(p.get('archivo', p['id'] + '.jpg')).name
            final.append(p); continue
        rel = str(p.get('archivo', '')).replace('\\', '/')
        rel_corto = re.sub(r'^.*?03_Recursos_Visuales/', '', rel)
        src = RECURSOS / rel_corto
        if not src.is_file():
            aviso('ERROR', f"Imagen «{p['id']}»: no existe el archivo {rel}"); continue
        dst = IMG_OUT / rel_corto
        dst.parent.mkdir(parents=True, exist_ok=True)
        try:
            if src.suffix.lower() == '.svg':
                if not dst.exists() or dst.stat().st_mtime < src.stat().st_mtime:
                    shutil.copy2(src, dst)
                vb = re.search(r'viewBox="\s*[-\d.]+[\s,]+[-\d.]+[\s,]+([\d.]+)[\s,]+([\d.]+)', src.read_text(encoding='utf-8', errors='ignore'))
                w, h = (round(float(vb.group(1))), round(float(vb.group(2)))) if vb else (None, None)
            elif Image:
                with Image.open(src) as im:
                    w, h = im.size
                    if optimizar and (not dst.exists() or dst.stat().st_mtime < src.stat().st_mtime):
                        im2 = im
                        if w > MAX_W:
                            im2 = im.resize((MAX_W, round(h * MAX_W / w)), Image.LANCZOS)
                        if src.suffix.lower() in ('.jpg', '.jpeg'):
                            im2.convert('RGB').save(dst, 'JPEG', quality=85, optimize=True, progressive=True)
                        elif src.suffix.lower() == '.png':
                            im2.save(dst, 'PNG', optimize=True)
                        elif src.suffix.lower() == '.webp':
                            im2.save(dst, 'WEBP', quality=85)
                        else:
                            shutil.copy2(src, dst)
                    if w > MAX_W:
                        h, w = round(h * MAX_W / w), MAX_W
            else:
                shutil.copy2(src, dst); w = h = None
        except Exception as e:  # imagen dañada o formato no admitido
            aviso('ERROR', f"Imagen «{p['id']}»: no se pudo procesar {rel}: {e}"); continue
        p['archivo'] = '03_Recursos_Visuales/' + rel_corto
        p['web'] = rel_corto
        if w:
            p['w'], p['h'] = w, h
        final.append(p)
    return final


def miniaturas(videos):
    for v in videos:
        t = str(v.get('thumb', '')).replace('\\', '/')
        if not t:
            continue
        rel = re.sub(r'^.*?03_Recursos_Visuales/', '', t)
        src = RECURSOS / rel
        if src.is_file():
            dst = IMG_OUT / rel; dst.parent.mkdir(parents=True, exist_ok=True)
            if not dst.exists() or dst.stat().st_mtime < src.stat().st_mtime:
                shutil.copy2(src, dst)
        else:
            aviso('AVISO', f"Vídeo «{v.get('id')}»: no existe la miniatura {t}")
            v['thumb'] = ''


# ---------------------------------------------------------------- referencias
def referencias():
    refs, por_url = [], {}
    for f in sorted((FUENTE / 'datos').glob('referencias_*.json')):
        for r in leer_json(f, []) or []:
            if not isinstance(r, dict) or not r.get('url'):
                continue
            k = r['url'].rstrip('/').lower()
            if k in por_url:
                prev = por_url[k]
                prev['caps'] = sorted(set(prev.get('caps') or []) | set(r.get('caps') or []))
                continue
            r.setdefault('fecha', CONFIG['fecha'])
            r['caps'] = sorted(set(r.get('caps') or []))
            por_url[k] = r; refs.append(r)
    for i, r in enumerate(refs, 1):
        r['id'] = r.get('id') or f'ref-{i}'
    ids = {}
    for r in refs:
        if r['id'] in ids:
            r['id'] = r['id'] + '-' + str(len(ids))
        ids[r['id']] = 1
    return refs


# ---------------------------------------------------------------- validación
def validar(caps, fotos, datos):
    ids_foto = {p['id'] for p in fotos}
    anclas = {}
    for c in caps:
        for s in c['secciones']:
            anclas.setdefault(s['sid'], []).append(c['n'])
        for a in c['anclas']:
            anclas.setdefault(a, []).append(c['n'])
    for a, ns in anclas.items():
        if len(ns) > 1:
            aviso('ERROR', f'Identificador duplicado «{a}» en los capítulos {ns}')
    nums = {c['n'] for c in caps}
    for c in caps:
        tag = f"cap{c['n']:02d}"
        for i in re.findall(r'data-img="([^"]+)"', c['html']):
            if i not in ids_foto:
                aviso('ERROR', f'{tag}: imagen «{i}» no registrada en fotos_*.json')
        for h in re.findall(r'href="#([^"]+)"', c['html']):
            if h.startswith('/'):
                continue
            m = re.match(r'cap-(\d+)$', h)
            if m:
                if int(m.group(1)) not in nums:
                    aviso('AVISO', f'{tag}: enlace a capítulo inexistente #{h}')
            elif h not in anclas:
                aviso('ERROR', f'{tag}: enlace interno roto #{h}')
        for mod in re.findall(r'data-mod="([^"]+)"', c['html']):
            if mod not in MODULOS:
                aviso('ERROR', f'{tag}: módulo desconocido «{mod}»')
        for pat, msg in REVISAR:
            for m in re.finditer(pat, re.sub(r'<[^>]+>', ' ', c['html']), re.I):
                aviso('REVISAR', f'{tag}: {msg}')
                break
        if re.search(r'<h1\b', c['html']):
            aviso('AVISO', f'{tag}: contiene <h1> (use h2/h3)')
        if re.search(r'<script\b', c['html'], re.I):
            aviso('ERROR', f'{tag}: contiene <script>')
    # imágenes de los datos
    def chk(lista, campo, nombre):
        for x in lista or []:
            if isinstance(x, dict) and x.get(campo) and x[campo] not in ids_foto:
                aviso('AVISO', f"{nombre}: imagen «{x[campo]}» de «{x.get('id', x.get('nombre', '?'))}» no registrada")
    comp = datos.get('componentes') or {}
    chk(comp.get('vistas'), 'img', 'componentes.json (vistas)')
    chk(comp.get('componentes'), 'img', 'componentes.json')
    chk(datos.get('materiales'), 'img', 'materiales.json')
    chk(datos.get('defectos'), 'img', 'defectos.json')
    chk(datos.get('accesorios'), 'img', 'accesorios.json')
    # procedimientos citados desde los datos
    for a in (datos.get('mantenimiento') or {}).get('actividades', []):
        p = str(a.get('proc') or '').lstrip('#')
        if p and not p.startswith('cap-') and p not in anclas:
            aviso('AVISO', f"mantenimiento.json: «{a.get('id')}» cita el ancla inexistente #{p}")
    for t in (datos.get('diagnostico') or {}).get('arboles', []):
        for k, nodo in (t.get('nodos') or {}).items():
            p = str(nodo.get('proc') or '').lstrip('#')
            if p and not p.startswith('cap-') and p not in anclas:
                aviso('AVISO', f"diagnostico.json: árbol «{t.get('id')}», nodo {k}, cita el ancla inexistente #{p}")
            for op in nodo.get('op', []) or []:
                if op.get('go') and op['go'] not in t.get('nodos', {}):
                    aviso('ERROR', f"diagnostico.json: árbol «{t.get('id')}», nodo {k}: destino «{op['go']}» inexistente")
    return anclas


# ---------------------------------------------------------------- principal
def main():
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass
    optimizar = '--sin-imagenes' not in sys.argv
    DATA.mkdir(parents=True, exist_ok=True)
    D = FUENTE / 'datos'
    caps = capitulos()
    datos = {
        'componentes': leer_json(D / 'componentes.json', {'vistas': [], 'componentes': []}),
        'materiales': leer_json(D / 'materiales.json', []),
        'posprocesado': leer_json(D / 'posprocesado.json', {'lavado': [], 'curado': [], 'secado': []}),
        'tanques': leer_json(D / 'tanques.json', {'versiones': [], 'vida_por_material': []}),
        'errores': leer_json(D / 'errores.json', []),
        'defectos': leer_json(D / 'defectos.json', []),
        'diagnostico': leer_json(D / 'diagnostico.json', {'categorias': [], 'arboles': []}),
        'mantenimiento': leer_json(D / 'mantenimiento.json', {'grupos': [], 'actividades': []}),
        'accesorios': leer_json(D / 'accesorios.json', []),
        'kit': leer_json(D / 'kit.json', []),
        'videos': leer_json(D / 'videos.json', []),
        'glosario': leer_json(D / 'glosario.json', []),
    }
    fotos = fotos_y_imagenes(optimizar)
    miniaturas(datos['videos'])
    refs = referencias()
    validar(caps, fotos, datos)

    partes = [dict(p, caps=[n for n in p['caps'] if any(c['n'] == n for c in caps)]) for p in PARTES]
    faltan = sorted(set(range(1, 42)) - {c['n'] for c in caps})
    if faltan:
        aviso('AVISO', f'Capítulos sin archivo: {faltan}')

    publicar = {
        'config': ('config.json', 'config', CONFIG),
        'partes': ('parts.json', 'parts', partes),
        'capitulos': ('chapters.json', 'chapters', [{k: v for k, v in c.items() if not k.startswith('_')} for c in caps]),
        'fotos': ('photos.json', 'photos', [{k: v for k, v in p.items() if not k.startswith('_')} for p in fotos]),
        'componentes': ('components.json', 'componentes', datos['componentes']),
        'materiales': ('materials.json', 'materiales', datos['materiales']),
        'posprocesado': ('postprocessing.json', 'post', datos['posprocesado']),
        'tanques': ('resin_tanks.json', 'tanques', datos['tanques']),
        'errores': ('errors.json', 'errors', datos['errores']),
        'defectos': ('defects.json', 'defects', datos['defectos']),
        'diagnostico': ('diagnostics.json', 'diag', datos['diagnostico']),
        'mantenimiento': ('maintenance.json', 'maint', datos['mantenimiento']),
        'accesorios': ('accessories.json', 'accesorios', datos['accesorios']),
        'kit': ('kit.json', 'kit', datos['kit']),
        'videos': ('videos.json', 'videos', datos['videos']),
        'glosario': ('glossary.json', 'glossary', datos['glosario']),
        'referencias': ('references.json', 'refs', refs),
    }
    js = ['/* Datos del Manual Formlabs Form 3+. ARCHIVO GENERADO por _herramientas/compilar.py: no lo edite a mano;',
          '   edite _herramientas/fuente y vuelva a compilar. Los mismos datos están en data/*.json. */',
          'var F3P = window.F3P = window.F3P || {};']
    for clave, (archivo, var, valor) in publicar.items():
        (DATA / archivo).write_text(json.dumps(valor, ensure_ascii=False, indent=1), encoding='utf-8')
        js.append(f'F3P.{var} = ' + json.dumps(valor, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/') + ';')
    js.append('/* Alias usados por los módulos */ F3P.materials = F3P.materiales; F3P.accessories = F3P.accesorios; F3P.components = F3P.componentes;')
    (DATA / 'datos.js').write_text('\n'.join(js) + '\n', encoding='utf-8')

    # informe
    n_proc = sum(len(re.findall(r'class="proc"', c['html'])) for c in caps)
    n_cl = sum(len(re.findall(r'class="checklist"', c['html'])) for c in caps)
    n_pal = sum(len(re.sub(r'<[^>]+>', ' ', c['html']).split()) for c in caps)
    ofi = sum(1 for p in fotos if p.get('tipo') != 'pendiente'); pend = len(fotos) - ofi
    lineas = ['# Informe de compilación', '', f"Manual Formlabs Form 3+ v{CONFIG['version']}", '',
              f'- Capítulos: {len(caps)} · secciones: {sum(len(c["secciones"]) for c in caps)} · procedimientos: {n_proc} · listas: {n_cl} · palabras: {n_pal:,}'.replace(',', ' '),
              f'- Imágenes oficiales: {ofi} · fotos pendientes del laboratorio: {pend}',
              f"- Materiales: {len(datos['materiales'])} · errores: {len(datos['errores'])} · defectos: {len(datos['defectos'])} · árboles de diagnóstico: {len(datos['diagnostico'].get('arboles', []))}",
              f"- Actividades de mantenimiento: {len(datos['mantenimiento'].get('actividades', []))} · accesorios: {len(datos['accesorios'])} · kit: {len(datos['kit'])}",
              f"- Vídeos: {len(datos['videos'])} · glosario: {len(datos['glosario'])} · referencias: {len(refs)}", '',
              '## Capítulos', '', '| N.º | Título | Secciones | Palabras |', '|---|---|---|---|']
    for c in caps:
        lineas.append(f"| {c['n']} | {c['titulo']} | {len(c['secciones'])} | {len(re.sub(r'<[^>]+>', ' ', c['html']).split())} |")
    lineas += ['', '## Validación', '']
    if not avisos:
        lineas.append('Sin observaciones.')
    for t in ('ERROR', 'AVISO', 'REVISAR'):
        xs = [x for k, x in avisos if k == t]
        if xs:
            lineas.append(f'### {t} ({len(xs)})'); lineas.append('')
            lineas += [f'- {x}' for x in xs]; lineas.append('')
    (RAIZ / '_herramientas' / 'informe_compilacion.md').write_text('\n'.join(lineas) + '\n', encoding='utf-8')
    errores = sum(1 for k, _ in avisos if k == 'ERROR')
    print(f'Capítulos {len(caps)} · imágenes {len(fotos)} · referencias {len(refs)} · errores {errores} · avisos {len(avisos) - errores}')
    print('Informe: _herramientas/informe_compilacion.md')


if __name__ == '__main__':
    main()
