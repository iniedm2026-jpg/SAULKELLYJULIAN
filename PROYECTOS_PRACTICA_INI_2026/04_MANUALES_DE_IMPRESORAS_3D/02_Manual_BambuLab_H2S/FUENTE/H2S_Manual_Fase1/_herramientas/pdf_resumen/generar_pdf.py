# -*- coding: utf-8 -*-
"""Genera «Manual H2S — Guía resumida de operación y mantenimiento» (PDF, tamaño carta).

Proceso:
  1. Chrome (headless) imprime guia_resumida.html con marcadores de documento.
  2. Con los marcadores se obtienen las páginas de cada sección y se completan los números del índice.
  3. Se vuelve a imprimir y se comprueba que el índice coincida.
  4. PyMuPDF agrega en cada página el hipervínculo del pie («📘 Consultar el manual completo en línea»)
     y los metadatos del documento.

Uso:  py generar_pdf.py [salida.pdf]
"""
import os, re, subprocess, sys, tempfile
import fitz  # PyMuPDF

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.normpath(os.path.join(AQUI, '..', '..'))
HTML = os.path.join(AQUI, 'guia_resumida.html')
SALIDA = sys.argv[1] if len(sys.argv) > 1 else os.path.join(RAIZ, '01_Documentos_Fase1', '10_Manual_H2S_Guia_Resumida.pdf')
CHROME = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
URL = 'https://sbarria1209-droid.github.io/H2S_Manual_Fase1/Manual-H2S.html'
TEXTO_PIE = 'Consultar el manual completo en línea'
TITULO = 'Manual H2S — Guía resumida de operación y mantenimiento'
SECCIONES = {
    '1.': 'La Bambu Lab H2S en breve', '2.': 'Seguridad', '3.': 'Instalación y preparación inicial',
    '4.': 'Encendido, apagado, pantalla y red', '5.': 'Carga y descarga de filamento', '6.': 'Calibración',
    '7.': 'Software y primera impresión', '8.': 'Materiales, placas y humedad', '9.': 'Mantenimiento preventivo',
    '10.': 'Resolución de problemas', '11.': 'Accesorio opcional: módulo láser',
    '12.': 'Datos por verificar, referencias y acceso al manual'}


def imprimir(html_path, pdf_path):
    perfil = tempfile.mkdtemp(prefix='h2s_pdf_')
    cmd = [CHROME, '--headless=new', '--disable-gpu', '--no-pdf-header-footer', '--generate-pdf-document-outline',
           '--allow-file-access-from-files', '--user-data-dir=' + perfil, '--virtual-time-budget=10000',
           '--print-to-pdf=' + pdf_path, 'file:///' + html_path.replace('\\', '/')]
    subprocess.run(cmd, check=True, capture_output=True)
    if not os.path.exists(pdf_path):
        raise SystemExit('Chrome no generó el PDF')


def paginas_por_seccion(pdf_path):
    """{'1.': página, ...} a partir de los marcadores de nivel de sección («N. Título»)."""
    doc = fitz.open(pdf_path)
    res = {}
    for nivel, titulo, pag in doc.get_toc():
        if nivel != 2:  # los títulos de sección (h2) son marcadores de nivel 2; Chrome puede duplicar el texto
            continue
        m = re.match(r'^\s*(\d+)\.', titulo)
        if m and (m.group(1) + '.') not in res:
            res[m.group(1) + '.'] = pag
    n = len(doc)
    doc.close()
    return res, n


def completar_indice(html, paginas):
    def rep(m):
        sec = m.group(1)
        return '<span class="pg" data-sec="%s">%s</span>' % (sec, paginas.get(sec, '?'))
    return re.sub(r'<span class="pg" data-sec="([\d.]+)">[^<]*</span>', rep, html)


def main():
    tmp_dir = tempfile.mkdtemp(prefix='h2s_guia_')
    pdf1 = os.path.join(tmp_dir, 'pasada1.pdf')
    imprimir(HTML, pdf1)
    pag1, _ = paginas_por_seccion(pdf1)

    html = open(HTML, encoding='utf-8').read()
    html_ok = completar_indice(html, pag1)
    html_tmp = os.path.join(AQUI, '_guia_resumida_indice.html')  # misma carpeta: rutas de imágenes relativas
    pdf2 = os.path.join(tmp_dir, 'pasada2.pdf')
    try:
        for _ in range(3):
            open(html_tmp, 'w', encoding='utf-8').write(html_ok)
            imprimir(html_tmp, pdf2)
            pag2, n = paginas_por_seccion(pdf2)
            if pag2 == pag1:
                break
            pag1 = pag2
            html_ok = completar_indice(html, pag1)
        else:
            raise SystemExit('El índice no se estabilizó: %r' % pag2)
    finally:
        if os.path.exists(html_tmp):
            os.remove(html_tmp)

    # Pie de página: hipervínculo real en cada página
    doc = fitz.open(pdf2)
    alto = doc[0].rect.height
    for pagina in doc:
        zonas = [r for r in pagina.search_for(TEXTO_PIE) if r.y0 > alto - 60]
        if len(zonas) != 1:
            raise SystemExit('Pie no encontrado en la página %d' % (pagina.number + 1))
        r = zonas[0]
        rect = fitz.Rect(r.x0 - 15, r.y0 - 2.5, r.x1 + 2, r.y1 + 2.5)  # incluye el emoji 📘
        pagina.insert_link({'kind': fitz.LINK_URI, 'from': rect, 'uri': URL})
    marcadores = [[1, 'Portada', 1], [1, 'Contenido', 2]] + [
        [1, '%s %s' % (k, SECCIONES[k]), v] for k, v in sorted(pag1.items(), key=lambda kv: int(kv[0][:-1]))]
    doc.set_toc(marcadores)
    doc.set_metadata({
        'title': TITULO,
        'author': 'División de Ingeniería',
        'subject': 'Guía resumida de consulta rápida del manual interactivo de la Bambu Lab H2S (prototipo Fase 1, v0.2). No aprobada oficialmente.',
        'keywords': 'Bambu Lab H2S, impresión 3D, operación, mantenimiento, guía resumida',
        'creator': 'guia_resumida.html + generar_pdf.py',
        'producer': 'Chrome (impresión a PDF) + PyMuPDF',
    })
    os.makedirs(os.path.dirname(SALIDA), exist_ok=True)
    doc.save(SALIDA, garbage=3, deflate=True)
    doc.close()
    print('PDF:', SALIDA)
    print('Páginas:', n, '| Índice:', ', '.join('%s %s' % (k, v) for k, v in sorted(pag1.items(), key=lambda kv: int(kv[0][:-1]))))


if __name__ == '__main__':
    main()
