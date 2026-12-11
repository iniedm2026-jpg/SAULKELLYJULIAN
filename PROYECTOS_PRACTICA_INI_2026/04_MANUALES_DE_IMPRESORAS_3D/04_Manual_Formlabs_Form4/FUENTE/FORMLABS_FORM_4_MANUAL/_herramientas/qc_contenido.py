# -*- coding: utf-8 -*-
"""Control de calidad del contenido y de los entregables (complementa qc_navegador.js).

Uso:  py -I qc_contenido.py [--sin-red]

Comprueba:
  1. Términos que no deben aparecer (otros equipos, tecnologías FDM/láser, marcadores provisionales).
  2. Datos sensibles: direcciones IPv4, credenciales, rutas de red.
  3. Reglas de seguridad: IPA sobre la piel, vertido por el desagüe, destilación casera, herramientas metálicas sobre la película.
  4. Dominios de todas las URL de los entregables (solo Formlabs y YouTube) y ausencia de enlaces al futuro manual web en PDF/DOCX.
  5. Enlaces relativos de 00_LEEME.html, LEEME.md y 01_Documentos.
  6. Enlaces externos (referencias, videos, páginas de origen de imágenes), salvo con --sin-red.
Escribe 07_Control_de_Calidad/qc_contenido.json.
"""
import json, os, re, sys, glob, urllib.request, urllib.parse, urllib.error, ssl, concurrent.futures as cf
from collections import Counter, defaultdict
import fitz
import docx

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.normpath(os.path.join(AQUI, '..'))
APP = os.path.join(RAIZ, '02_Manual_Interactivo')
QC = os.path.join(RAIZ, '07_Control_de_Calidad')
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'
DOMINIOS_OK = ('formlabs.com', 'formlabs-media.formlabs.com', 'media.formlabs.com', 'youtube.com', 'youtu.be', 'youtube-nocookie.com', 'ytimg.com', 'w3.org')


def textos():
    """(nombre, texto) de cada entregable de texto."""
    out = []
    pats = [os.path.join(APP, 'data', '*.js'), os.path.join(APP, 'assets', 'js', '*.js'), os.path.join(APP, '*.html'),
            os.path.join(RAIZ, '01_Documentos', '*'), os.path.join(RAIZ, '*.md'), os.path.join(RAIZ, '*.html'),
            os.path.join(RAIZ, '04_Videos_y_QR', '*.*'), os.path.join(RAIZ, '06_Fuentes_y_Referencias', '*.md')]
    for p in pats:
        for f in sorted(glob.glob(p)):
            if os.path.isfile(f) and not f.endswith(('.png', '.jpg')) and 'vendor' not in f:
                out.append((os.path.relpath(f, RAIZ), open(f, encoding='utf-8-sig', errors='replace').read()))
    for f in sorted(glob.glob(os.path.join(RAIZ, '05_PDF', '*.pdf'))):
        d = fitz.open(f)
        out.append((os.path.relpath(f, RAIZ), '\n'.join(pg.get_text() for pg in d)))
        d.close()
    for f in sorted(glob.glob(os.path.join(RAIZ, '05_PDF', '*.docx'))):
        d = docx.Document(f)
        t = [p.text for p in d.paragraphs] + [c.text for tb in d.tables for r in tb.rows for c in r.cells]
        out.append((os.path.relpath(f, RAIZ), '\n'.join(t)))
    return out


def contexto(t, i, n=90):
    return re.sub(r'\s+', ' ', t[max(0, i - n):i + n]).strip()


PROHIBIDOS = {
    'otros equipos': r'\b(bambu|bambulab|h2s|prusa|creality|anycubic|elegoo)\b',
    'tecnología FDM / láser': r'\b(fdm|filamento|boquilla|nozzle|extrusor|hotend|cama caliente|\bams\b|grabado láser|corte láser|módulo láser)\b',
    'marcadores provisionales': r'(insertar enlace|enlace aquí|lorem ipsum|(?-i:\bTODO\b|\bFIXME\b)|xxx+|url provisional)',
}
SENSIBLES = {
    'IPv4': r'(?<![\d.])(?:25[0-5]|2[0-4]\d|1?\d?\d)(?:\.(?:25[0-5]|2[0-4]\d|1?\d?\d)){3}(?![\d.])',
    'credenciales': r'(contraseña|password|passwd|clave wi-?fi)\s*[:=]\s*\S+',
    'ruta de red': r'\\\\[A-Za-z0-9_-]+\\[A-Za-z0-9_$-]+',
}
SEGURIDAD = {  # (términos que deben coincidir en la misma frase, negación esperada)
    'IPA sobre la piel sin negación': ((r'\b(IPA|alcohol isopropílico)\b', r'\bpiel\b'), r'\b(no|nunca|ni|evite|jamás|sin)\b'),
    'desagüe sin negación': ((r'\b(desagüe|alcantarilla|fregadero|lavamanos)\b',), r'\b(no|nunca|ni|jamás|prohib)'),
    'destilación casera': ((r'\bdestil',), r'\b(no|nunca|ni|jamás|prohib|profesional|autorizad|servicio|comercial)'),
    'herramienta metálica sobre la película': ((r'\bmetálic[ao]s?\b', r'\bpelícula\b'), r'\b(no|nunca|ni|jamás|evite|perfora\w*|separad[ao]s?|daña\w*)\b'),
}
FRASES = re.compile(r'[^.;\n]{1,1200}')


def revisar_texto(docs):
    res = {'prohibidos': defaultdict(list), 'sensibles': defaultdict(list), 'seguridad': defaultdict(list), 'menciones_form3': [], 'urls': Counter(), 'dominios_no_permitidos': []}
    for nombre, t in docs:
        for k, rx in PROHIBIDOS.items():
            for m in re.finditer(rx, t, re.I):
                res['prohibidos'][k].append([nombre, contexto(t, m.start())])
        for k, rx in SENSIBLES.items():
            for m in re.finditer(rx, t, re.I):
                if k == 'IPv4' and re.search(r'(versi[oó]n|firmware|v\d|error|código|\d\.\d+\.\d+\.\d+ ?(mm|µm))', contexto(t, m.start(), 30), re.I):
                    continue
                if k == 'IPv4' and m.group(0).startswith('127.'):  # bucle local (servidor local del LEEME): no identifica ninguna red
                    continue
                res['sensibles'][k].append([nombre, contexto(t, m.start())])
        if not nombre.endswith(('Tarjetas_QR_Videos.html', '.pdf')):  # en el PDF las frases se cortan por línea; se revisa su fuente
            for frase in FRASES.findall(t):
                for k, (rxs, neg) in SEGURIDAD.items():
                    if all(re.search(x, frase, re.I) for x in rxs) and not re.search(neg, frase, re.I):
                        res['seguridad'][k].append([nombre, re.sub(r'\s+', ' ', frase).strip()[:240]])
        for m in re.finditer(r'\bForm 3\+?\b', t):
            res['menciones_form3'].append([nombre, contexto(t, m.start(), 70)])
        for u in re.findall(r'https?://[^\s"\'<>)\]]+', t):
            u = u.rstrip('.,;')
            res['urls'][u] += 1
            host = urllib.parse.urlparse(u).hostname or ''
            if host not in ('127.0.0.1', 'localhost') and not any(host == d or host.endswith('.' + d) for d in DOMINIOS_OK):  # bucle local permitido
                res['dominios_no_permitidos'].append([nombre, u])
    return res


def enlaces_web_en_documentos():
    """El PDF y el DOCX no deben enlazar al futuro manual web (ni a otros dominios)."""
    out = {}
    for f in sorted(glob.glob(os.path.join(RAIZ, '05_PDF', '*.pdf'))):
        d = fitz.open(f)
        links = [l.get('uri') for pg in d for l in pg.get_links() if l.get('uri')]
        hosts = Counter(urllib.parse.urlparse(u).hostname for u in links)
        out[os.path.basename(f)] = {'paginas': len(d), 'enlaces': len(links), 'dominios': dict(hosts)}
        d.close()
    for f in sorted(glob.glob(os.path.join(RAIZ, '05_PDF', '*.docx'))):
        d = docx.Document(f)
        links = [r.target_ref for r in d.part.rels.values() if 'hyperlink' in r.reltype]
        hosts = Counter(urllib.parse.urlparse(u).hostname for u in links)
        out[os.path.basename(f)] = {'enlaces': len(links), 'dominios': dict(hosts)}
    return out


def enlaces_relativos():
    rotos, total = [], 0
    archivos = [os.path.join(RAIZ, '00_LEEME.html'), os.path.join(RAIZ, 'LEEME.md')] + glob.glob(os.path.join(RAIZ, '01_Documentos', '*.html')) + glob.glob(os.path.join(RAIZ, '01_Documentos', '*.md'))
    for f in archivos:
        t = open(f, encoding='utf-8').read()
        refs = re.findall(r'(?:href|src)="([^"#:]+)(?:#[^"]*)?"', t) + re.findall(r'\]\(([^)#:]+)(?:#[^)]*)?\)', t) + re.findall(r'`((?:0\d_|_herramientas|LEEME|00_)[^`*]+?\.(?:html|pdf|docx|csv|md|py|js))`', t)
        for r in set(refs):
            r = urllib.parse.unquote(r.strip())
            if not r or r.startswith(('mailto', 'javascript')):
                continue
            total += 1
            base = os.path.dirname(f) if not r.startswith(('0', '_', 'LEEME')) or f.endswith(('00_LEEME.html', 'LEEME.md')) else RAIZ
            p = os.path.normpath(os.path.join(base, r))
            if not os.path.exists(p) and not os.path.exists(os.path.normpath(os.path.join(RAIZ, r))):
                rotos.append([os.path.relpath(f, RAIZ), r])
    return {'comprobados': total, 'rotos': rotos}


def cargar_datos():
    import subprocess
    js = ("global.window={};const fs=require('fs'),p=require('path');['photos','guias','videos','referencias'].forEach(f=>eval(fs.readFileSync(p.join(process.env.FL4_APP,'data',f+'.js'),'utf8')));"
          "const F=window.FL4;process.stdout.write(JSON.stringify({refs:F.referencias.map(r=>r.u),videos:F.videos.map(v=>v.url),pags:F.photos.filter(x=>x.pag).map(x=>x.pag),fuentes:[].concat(...Object.values(F.guias).map(g=>g.fuente||[]))}))")
    r = subprocess.run(['node', '-e', js], capture_output=True, env=dict(os.environ, FL4_APP=APP), timeout=60)
    return json.loads(r.stdout.decode('utf-8'))


def comprobar_url(u):
    ctx = ssl.create_default_context()
    try:
        if 'youtube.com/watch' in u or 'youtu.be/' in u:
            q = 'https://www.youtube.com/oembed?format=json&url=' + urllib.parse.quote(u, safe='')
            req = urllib.request.Request(q, headers={'User-Agent': UA})
            with urllib.request.urlopen(req, timeout=20, context=ctx) as r:
                return u, r.status, 'oEmbed'
        req = urllib.request.Request(u, headers={'User-Agent': UA, 'Accept': 'text/html,application/pdf,*/*'}, method='GET')
        with urllib.request.urlopen(req, timeout=25, context=ctx) as r:
            final = r.geturl()
            return u, r.status, ('redirige a ' + final) if final.rstrip('/') != u.rstrip('/') else ''
    except urllib.error.HTTPError as e:
        return u, e.code, str(e.reason)
    except Exception as e:
        return u, 0, type(e).__name__ + ': ' + str(e)[:120]


def enlaces_externos():
    d = cargar_datos()
    urls = sorted(set(d['refs']) | set(d['videos']) | set(d['pags']) | set(d['fuentes']))
    res = []
    with cf.ThreadPoolExecutor(max_workers=8) as ex:
        for u, st, nota in ex.map(comprobar_url, urls):
            res.append({'url': u, 'estado': st, 'nota': nota})
    ok = [r for r in res if 200 <= r['estado'] < 400]
    return {'comprobadas': len(res), 'correctas': len(ok), 'con_problema': [r for r in res if not (200 <= r['estado'] < 400)],
            'redirigidas': [r for r in res if r['nota'].startswith('redirige')]}


def main():
    docs = textos()
    r = revisar_texto(docs)
    salida = {
        'archivos_revisados': len(docs),
        'prohibidos': {k: v for k, v in r['prohibidos'].items()},
        'sensibles': {k: v for k, v in r['sensibles'].items()},
        'seguridad_revisar': {k: v for k, v in r['seguridad'].items()},
        'menciones_form3': len(r['menciones_form3']), 'menciones_form3_ejemplos': r['menciones_form3'][:40],
        'urls_unicas': len(r['urls']), 'dominios_no_permitidos': r['dominios_no_permitidos'],
        'pdf_docx': enlaces_web_en_documentos(),
        'enlaces_relativos': enlaces_relativos(),
    }
    if '--sin-red' not in sys.argv:
        salida['enlaces_externos'] = enlaces_externos()
    os.makedirs(QC, exist_ok=True)
    json.dump(salida, open(os.path.join(QC, 'qc_contenido.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    resumen = {'archivos': salida['archivos_revisados'], 'prohibidos': {k: len(v) for k, v in salida['prohibidos'].items()}, 'sensibles': {k: len(v) for k, v in salida['sensibles'].items()},
               'seguridad_revisar': {k: len(v) for k, v in salida['seguridad_revisar'].items()}, 'form3': salida['menciones_form3'], 'urls': salida['urls_unicas'],
               'dominios_no_permitidos': len(salida['dominios_no_permitidos']), 'relativos_rotos': len(salida['enlaces_relativos']['rotos']), 'pdf_docx': salida['pdf_docx']}
    if 'enlaces_externos' in salida:
        e = salida['enlaces_externos']
        resumen['externos'] = {'comprobadas': e['comprobadas'], 'correctas': e['correctas'], 'con_problema': len(e['con_problema']), 'redirigidas': len(e['redirigidas'])}
    print(json.dumps(resumen, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
