# -*- coding: utf-8 -*-
"""Genera los PDF imprimibles complementarios en 05_PDF:
  Calendario_Mantenimiento.pdf, Checklist_Operacion.pdf y Formatos_Registro.pdf.
Uso:  py -I generar_complementos.py
"""
import os, subprocess, tempfile, shutil
import fitz  # PyMuPDF

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.normpath(os.path.join(AQUI, '..', '..'))
CHROME = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
AUTOR = 'División de Ingeniería — Autoridad del Canal de Panamá'
DOCS = [
    ('calendario.html', 'Calendario_Mantenimiento.pdf', 'Calendario de mantenimiento — Formlabs Form 4',
     'Calendario imprimible de mantenimiento de la Form 4, Form Wash y Form Cure (programa oficial de Formlabs y propuestas ACP).'),
    ('checklists.html', 'Checklist_Operacion.pdf', 'Listas de verificación de operación — Formlabs Form 4',
     'Listas de verificación: antes de imprimir, después de imprimir, lavado y curado, seguridad.'),
    ('formatos.html', 'Formatos_Registro.pdf', 'Formatos de registro — Formlabs Form 4',
     'Formatos imprimibles de bitácora de impresiones y mantenimiento, inventario de resinas y control de tanques.'),
]


def imprimir(html_path, pdf_path):
    perfil = tempfile.mkdtemp(prefix='fl4_pdf_')
    cmd = [CHROME, '--headless=new', '--disable-gpu', '--no-pdf-header-footer', '--allow-file-access-from-files',
           '--user-data-dir=' + perfil, '--virtual-time-budget=10000', '--print-to-pdf=' + pdf_path,
           'file:///' + html_path.replace('\\', '/')]
    subprocess.run(cmd, check=True, capture_output=True, timeout=300)
    shutil.rmtree(perfil, ignore_errors=True)


def main():
    subprocess.run(['node', os.path.join(AQUI, 'generar_complementos.js')], check=True)
    tmp = tempfile.mkdtemp(prefix='fl4_comp_')
    for html, pdf, titulo, asunto in DOCS:
        t = os.path.join(tmp, pdf)
        imprimir(os.path.join(AQUI, html), t)
        d = fitz.open(t)
        d.set_metadata({'title': titulo, 'author': AUTOR, 'subject': asunto + ' Versión 1.0. Material de consulta interna.',
                        'keywords': 'Formlabs, Form 4, mantenimiento, lista de verificación, registro',
                        'creator': 'generar_complementos.js + estilo_guia.css', 'producer': 'Chrome (impresión a PDF) + PyMuPDF'})
        out = os.path.join(RAIZ, '05_PDF', pdf)
        d.save(out, garbage=3, deflate=True)
        print(pdf, '| páginas:', len(d), '| %.0f KB' % (os.path.getsize(out) / 1024))
        d.close()
    shutil.rmtree(tmp, ignore_errors=True)


if __name__ == '__main__':
    main()
