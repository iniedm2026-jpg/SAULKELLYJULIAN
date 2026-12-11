# Genera los PDF finales con el nombre original del plano y un PDF combinado con marcadores
import sys, os, json, csv
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import idw_render as R
import fitz
json_dir, mapa, out = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(out, exist_ok=True)
filas = [l.rstrip('\n').split('\t') for l in open(mapa, encoding='utf-8') if l.strip()]
combinado = fitz.open()
toc = []
for k, nombre in filas:
    if nombre.lower().startswith('copy of'):
        continue
    base = os.path.splitext(nombre)[0]
    dst = os.path.join(out, base + '.pdf')
    h = R.render(os.path.join(json_dir, k + '.json'), dst)
    doc = fitz.open(dst)
    doc.set_metadata({'title': base, 'subject': 'Plano %s (Inventor .idw)' % base, 'creator': 'idw_render'})
    doc.saveIncr()
    combinado.insert_pdf(doc)
    toc.append([1, base, combinado.page_count])
    w, hgt = h.sheet_size
    print('%s  %.0fx%.0f cm  %d KB' % (base, w, hgt, os.path.getsize(dst) // 1024), flush=True)
combinado.set_toc(toc)
combinado.set_metadata({'title': 'Planos 5029 - Cylindrical Valves CV2010', 'creator': 'idw_render'})
dst = os.path.join(out, '5029 - Juego completo (%d planos).pdf' % len(toc))
combinado.save(dst, garbage=3, deflate=True)
print('combinado', os.path.getsize(dst) // 1024, 'KB', flush=True)
