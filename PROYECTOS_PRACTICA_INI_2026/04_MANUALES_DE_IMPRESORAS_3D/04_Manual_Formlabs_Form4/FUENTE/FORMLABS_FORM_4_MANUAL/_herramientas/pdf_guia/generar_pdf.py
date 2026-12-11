# -*- coding: utf-8 -*-
"""Genera «Manual Formlabs Form 4 — Guía resumida de operación y mantenimiento» (PDF, carta).

Proceso:
  1. node generar_guia.js  → guia_resumida.html (composición editorial desde los datos verificados).
  2. Prepara copias ligeras de las imágenes (img/) para el PDF.
  3. Chrome sin interfaz imprime el HTML con marcadores; con ellos se completan los números del índice
     (segunda pasada hasta que el índice se estabiliza).
  4. PyMuPDF fija marcadores y metadatos.
El PDF NO contiene enlaces ni QR hacia el manual web (ver ENLACE_MANUAL_WEB en generar_guia.js).

Uso:  py -I generar_pdf.py [salida.pdf]
"""
import json, os, re, subprocess, sys, tempfile, shutil
import fitz  # PyMuPDF
from PIL import Image

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.normpath(os.path.join(AQUI, '..', '..'))
HTML = os.path.join(AQUI, 'guia_resumida.html')
SALIDA = sys.argv[1] if len(sys.argv) > 1 else os.path.join(RAIZ, '05_PDF', 'Manual_Formlabs_Form_4_Guia_Resumida.pdf')
CHROME = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
TITULO = 'Manual Formlabs Form 4 — Guía resumida de operación y mantenimiento'


def preparar_imagenes():
    lista = json.load(open(os.path.join(AQUI, 'imagenes_pdf.json'), encoding='utf-8'))
    out = os.path.join(AQUI, 'img')
    os.makedirs(out, exist_ok=True)
    for e in lista:
        dst = os.path.join(out, e['c'] + '.jpg')
        if os.path.exists(dst):
            continue
        with Image.open(e['src']) as im:
            im = im.convert('RGB')
            im.thumbnail((1100, 1100), Image.LANCZOS)
            im.save(dst, 'JPEG', quality=80, optimize=True, progressive=True)
    return len(lista)


def imprimir(html_path, pdf_path):
    perfil = tempfile.mkdtemp(prefix='fl4_pdf_')
    cmd = [CHROME, '--headless=new', '--disable-gpu', '--no-pdf-header-footer', '--generate-pdf-document-outline',
           '--allow-file-access-from-files', '--user-data-dir=' + perfil, '--virtual-time-budget=15000',
           '--print-to-pdf=' + pdf_path, 'file:///' + html_path.replace('\\', '/')]
    subprocess.run(cmd, check=True, capture_output=True, timeout=300)
    shutil.rmtree(perfil, ignore_errors=True)
    if not os.path.exists(pdf_path):
        raise SystemExit('Chrome no generó el PDF')


def paginas_por_seccion(pdf_path):
    doc = fitz.open(pdf_path)
    res = {}
    for nivel, titulo, pag in doc.get_toc():
        m = re.match(r'^\s*(\d+)\.\s', titulo)
        if nivel <= 2 and m and (m.group(1) + '.') not in res:
            res[m.group(1) + '.'] = pag
    n = len(doc)
    doc.close()
    return res, n


def completar_indice(html, paginas):
    return re.sub(r'<span class="pg" data-sec="([\d.]+)">[^<]*</span>',
                  lambda m: '<span class="pg" data-sec="%s">%s</span>' % (m.group(1), paginas.get(m.group(1), '?')), html)


def main():
    subprocess.run(['node', os.path.join(AQUI, 'generar_guia.js')], check=True)
    print('Imágenes para el PDF:', preparar_imagenes())
    secciones = dict((str(n) + '.', t) for n, t in json.load(open(os.path.join(AQUI, 'secciones.json'), encoding='utf-8')))
    tmp = tempfile.mkdtemp(prefix='fl4_guia_')
    pdf1 = os.path.join(tmp, 'p1.pdf')
    imprimir(HTML, pdf1)
    pag1, _ = paginas_por_seccion(pdf1)
    base = open(HTML, encoding='utf-8').read()
    html_tmp = os.path.join(AQUI, '_guia_indice.html')
    pdf2 = os.path.join(tmp, 'p2.pdf')
    try:
        for _ in range(4):
            open(html_tmp, 'w', encoding='utf-8').write(completar_indice(base, pag1))
            imprimir(html_tmp, pdf2)
            pag2, n = paginas_por_seccion(pdf2)
            if pag2 == pag1:
                break
            pag1 = pag2
        else:
            raise SystemExit('El índice no se estabilizó')
    finally:
        if os.path.exists(html_tmp):
            os.remove(html_tmp)
    faltan = [k for k in secciones if k not in pag1]
    if faltan:
        raise SystemExit('Secciones sin marcador: %s' % faltan)
    doc = fitz.open(pdf2)
    orden = sorted(pag1.items(), key=lambda kv: int(kv[0][:-1]))
    doc.set_toc([[1, 'Portada', 1], [1, 'Contenido', 2]] + [[1, '%s %s' % (k, secciones[k]), v] for k, v in orden])
    doc.set_metadata({
        'title': TITULO, 'author': 'División de Ingeniería — Autoridad del Canal de Panamá',
        'subject': 'Guía resumida de operación y mantenimiento de la impresora Formlabs Form 4. Versión 1.0. Material de consulta interna.',
        'keywords': 'Formlabs, Form 4, LFD, PreForm, Form Wash, Form Cure, resina, mantenimiento',
        'creator': 'generar_guia.js + estilo_guia.css', 'producer': 'Chrome (impresión a PDF) + PyMuPDF'})
    os.makedirs(os.path.dirname(SALIDA), exist_ok=True)
    doc.save(SALIDA, garbage=3, deflate=True)
    doc.close()
    print('PDF:', SALIDA, '| páginas:', n, '| tamaño: %.1f MB' % (os.path.getsize(SALIDA) / 1048576))
    print('Índice:', ', '.join('%s%s' % (k, v) for k, v in orden))


if __name__ == '__main__':
    main()
