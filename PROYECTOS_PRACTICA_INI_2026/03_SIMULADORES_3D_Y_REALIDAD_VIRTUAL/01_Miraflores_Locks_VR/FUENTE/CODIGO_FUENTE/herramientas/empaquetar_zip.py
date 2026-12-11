# Crea MIRAFLORES_JUEGO_V3.zip junto a la carpeta del proyecto (listo para extraer y ejecutar con doble clic en el .bat).
# Incluye node_modules para poder reconstruir sin Internet. Uso: python herramientas/empaquetar_zip.py [nombre.zip]
# V4: excluye Capturas_V3 (copia de la evidencia de la V3, que sigue en su propia carpeta y en MIRAFLORES_JUEGO_V3.zip).
import os, zipfile, time
root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
name = os.path.basename(root)
import sys
out = os.path.join(os.path.dirname(root), sys.argv[1] if len(sys.argv) > 1 else name + '.zip')   # V4.1: nombre opcional (p. ej. MIRAFLORES_JUEGO_V4.1.zip)
t0 = time.time(); n = 0
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as z:
    for d, dirs, files in os.walk(root):
        # V4.2: también se omiten las capturas de versiones anteriores (están en sus propias carpetas y ZIP)
        dirs[:] = [x for x in dirs if x not in ('.git', '__pycache__') and not (d == root and x in ('Capturas_V3', 'Capturas_V4', 'Capturas_V4_2', 'Capturas_V4_3', 'Capturas_V5_0'))
                and not (os.path.basename(d) == 'fuentes' and x == 'pacifico')]   # V4.3: + Capturas_V4_2 · V5.0: + Capturas_V4_3 · v1.5: + Capturas_V5_0 (en su carpeta y ZIP) y el extracto OSM crudo del Pacífico (27 MB; se vuelve a descargar con descargar_pacifico.py)
        for f in files:
            p = os.path.join(d, f)
            arc = os.path.join(name, os.path.relpath(p, root))
            comp = zipfile.ZIP_STORED if f.lower().endswith(('.webm', '.jpg', '.png', '.zip')) else zipfile.ZIP_DEFLATED
            z.write(p, arc, compress_type=comp); n += 1
print(f'{out} · {n} archivos · {os.path.getsize(out) / 2**20:.1f} MB · {time.time() - t0:.1f} s')
