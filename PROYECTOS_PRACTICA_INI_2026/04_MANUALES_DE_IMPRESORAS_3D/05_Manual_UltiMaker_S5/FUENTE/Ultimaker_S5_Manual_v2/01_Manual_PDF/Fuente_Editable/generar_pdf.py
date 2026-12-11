# -*- coding: utf-8 -*-
"""Genera 01_Manual_PDF/Manual_Ultimaker_S5_V1.0.pdf (tamaño carta) a partir de manual_s5_impresion.html.

Proceso (el mismo que el PDF de referencia de la H2S):
  1. Chrome (headless) imprime el HTML con el esquema de títulos del documento.
  2. Con ese esquema se obtiene la página de cada capítulo y apartado, y se completan los números del índice.
  3. Se vuelve a imprimir hasta que el índice no cambia.
  4. PyMuPDF sustituye los marcadores por un árbol Partes > Capítulos > Apartados y escribe los metadatos.

Antes: node generar.js   (crea manual_s5_impresion.html e imágenes)
Uso:   py -I generar_pdf.py [salida.pdf]
"""
import json, os, re, subprocess, sys, tempfile
import fitz  # PyMuPDF

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.normpath(os.path.join(AQUI, '..', '..'))
HTML = os.path.join(AQUI, 'manual_s5_impresion.html')
CFG = json.load(open(os.path.join(AQUI, 'config.json'), encoding='utf-8'))
SALIDA = sys.argv[1] if len(sys.argv) > 1 else os.path.join(RAIZ, '01_Manual_PDF', 'Manual_Ultimaker_S5_V%s.pdf' % CFG['version'])
CHROMES = [r'C:\Program Files\Google\Chrome\Application\chrome.exe', r'C:\Program Files (x86)\Google\Chrome\Application\chrome.exe',
           r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe', r'C:\Program Files\Microsoft\Edge\Application\msedge.exe']
CHROME = next((c for c in CHROMES if os.path.exists(c)), None)
PARTES = [('I', 'Fundamentos', range(1, 5)), ('II', 'Puesta en marcha', range(5, 8)), ('III', 'Sistema de extrusión', range(8, 12)),
          ('IV', 'Software e impresión', range(12, 15)), ('V', 'Mantenimiento', range(15, 18)), ('VI', 'Calidad y diagnóstico', range(18, 22)),
          ('VII', 'Accesorios y gestión', range(22, 26)), ('VIII', 'Recursos', range(26, 29))]


def imprimir(html_path, pdf_path):
    perfil = tempfile.mkdtemp(prefix='s5_pdf_')
    cmd = [CHROME, '--headless=new', '--disable-gpu', '--no-pdf-header-footer', '--generate-pdf-document-outline',
           '--allow-file-access-from-files', '--user-data-dir=' + perfil, '--virtual-time-budget=30000', '--run-all-compositor-stages-before-draw',
           '--print-to-pdf=' + pdf_path, 'file:///' + html_path.replace('\\', '/')]
    subprocess.run(cmd, check=True, capture_output=True, timeout=600)
    if not os.path.exists(pdf_path):
        raise SystemExit('Chrome no generó el PDF')


def paginas(pdf_path, ids_sec):
    """{'c-5': pág., 's-5.3': pág., 'info': pág., ...} a partir del esquema que genera Chrome."""
    doc = fitz.open(pdf_path)
    res = {}
    for nivel, titulo, pag in doc.get_toc():
        t = re.sub(r'\s+', ' ', titulo).strip()
        sid = next((s for s in ids_sec if t.startswith(s + s) or re.match(re.escape(s) + r'(?=\D)', t)), None)
        if sid and nivel >= 2:
            res.setdefault('s-' + sid, pag); continue
        m = re.match(r'^(\d{1,2})\.(?!\d)\s*\D', t)
        if m and 1 <= int(m.group(1)) <= 28 and nivel == 1:
            res.setdefault('c-' + m.group(1), pag); continue
        for k, v in (('info', 'Información del documento'), ('contenido', 'Contenido'), ('guia', 'Guía rápida')):
            if t.startswith(v) and nivel == 1:
                res.setdefault(k, pag)
    n = len(doc)
    doc.close()
    return res, n


def completar_indice(html, pags):
    return re.sub(r'<span class="pg" data-id="([^"]+)">[^<]*</span>', lambda m: '<span class="pg" data-id="%s">%s</span>' % (m.group(1), pags.get(m.group(1), '?')), html)


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    if not CHROME:
        raise SystemExit('No se encontró Chrome ni Edge')
    html = open(HTML, encoding='utf-8').read()
    ids_sec = set(re.findall(r'<section class="sec" id="s-([\d.]+)"', html))
    titulos_sec = dict(re.findall(r'<section class="sec" id="s-([\d.]+)"><h2><span class="num">[\d.]+</span> ([^<]+)</h2>', html))
    titulos_cap = dict(re.findall(r'<section class="chap" id="c-(\d+)">.*?<h1><span class="n">\d+\.</span>([^<]+)</h1>', html))
    tmp = tempfile.mkdtemp(prefix='s5_manual_')
    pdf = os.path.join(tmp, 'pasada.pdf')
    html_tmp = os.path.join(AQUI, '_manual_s5_indice.html')   # misma carpeta: rutas relativas de imágenes
    pags = {}
    try:
        actual = html
        for i in range(4):
            open(html_tmp, 'w', encoding='utf-8').write(actual)
            imprimir(html_tmp, pdf)
            nuevas, total = paginas(pdf, ids_sec)
            print('Pasada %d: %d páginas, %d destinos' % (i + 1, total, len(nuevas)))
            if nuevas == pags:
                break
            pags = nuevas
            actual = completar_indice(html, pags)
        else:
            raise SystemExit('El índice no se estabilizó')
    finally:
        if os.path.exists(html_tmp):
            os.remove(html_tmp)
    faltan = sorted(set('s-' + s for s in ids_sec) - set(pags)) + ['c-%d' % n for n in range(1, 29) if 'c-%d' % n not in pags]
    if faltan:
        raise SystemExit('Sin página para: %s' % ', '.join(faltan))
    open(os.path.join(AQUI, '_paginas.json'), 'w', encoding='utf-8').write(json.dumps(pags, indent=1, ensure_ascii=False))

    doc = fitz.open(pdf)
    total = len(doc)
    toc = [[1, 'Portada', 1], [1, 'Información del documento', pags['info']], [1, 'Contenido', pags['contenido']], [1, 'Guía rápida', pags['guia']]]
    clave = lambda s: tuple(int(x) for x in s.split('.'))
    for pid, ptit, caps in PARTES:
        toc.append([1, 'Parte %s · %s' % (pid, ptit), pags['c-%d' % caps[0]]])
        for n in caps:
            toc.append([2, '%d. %s' % (n, titulos_cap[str(n)].strip()), pags['c-%d' % n]])
            for s in sorted((x for x in ids_sec if x.split('.')[0] == str(n)), key=clave):
                toc.append([3, '%s %s' % (s, titulos_sec[s].strip().replace('&amp;', '&')), pags['s-' + s]])
    toc.append([1, 'Contraportada', total])
    doc.set_toc(toc)
    doc.set_metadata({
        'title': 'ULTIMAKER S5 — %s' % CFG['subtitulo'],
        'author': CFG['autor'],
        'subject': 'Manual de la impresora 3D UltiMaker S5 · Autoridad del Canal de Panamá · División de Ingeniería · Laboratorio de impresión 3D · Versión %s (%s)' % (CFG['version'], CFG['fecha']),
        'keywords': 'UltiMaker S5, impresión 3D, operación, mantenimiento preventivo, mantenimiento correctivo, diagnóstico',
        'creator': 'manual_s5_impresion.html + generar_pdf.py',
        'producer': 'Chrome (impresión a PDF) + PyMuPDF',
    })
    enlaces = sum(1 for p in doc for l in p.get_links() if l['kind'] in (fitz.LINK_GOTO, fitz.LINK_NAMED))
    externos = sum(1 for p in doc for l in p.get_links() if l['kind'] == fitz.LINK_URI)
    os.makedirs(os.path.dirname(SALIDA), exist_ok=True)
    doc.save(SALIDA, garbage=3, deflate=True)
    doc.close()
    print('PDF:', SALIDA)
    print('Páginas: %d · marcadores: %d · enlaces internos: %d · enlaces externos: %d' % (total, len(toc), enlaces, externos))


if __name__ == '__main__':
    main()
