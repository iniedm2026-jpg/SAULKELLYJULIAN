"""Optimiza las imágenes oficiales descargadas para el manual web.

Uso:  py -I optimizar_imagenes.py
- Lee imagenes_descarga.json (generado por importar.js).
- Valida cada original de 03_Imagenes_Formlabs (firma del archivo).
- Imágenes: JPEG de 1600 px como máximo (fondo blanco si hay transparencia).
- Animaciones .mp4: H.264 de 960 px de ancho, sin audio, más un fotograma
  fijo (<código>_poster.jpg) para el visor y el PDF. Requiere imageio-ffmpeg.
- Los originales no válidos se listan en imagenes_invalidas.json para que
  importar.js los trate como fotografías pendientes.
"""
import json, shutil, subprocess, sys
from pathlib import Path
from PIL import Image, ImageSequence

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
ORIG = ROOT / '03_Imagenes_Formlabs'
WEB = ROOT / '02_Manual_Interactivo' / 'assets' / 'img'
MAX = 1600

try:
    import imageio_ffmpeg
    FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
except Exception:
    FFMPEG = None


def firma_ok(p: Path, ext: str) -> bool:
    b = p.read_bytes()[:16]
    if ext == 'mp4':
        return b[4:8] == b'ftyp'
    if ext == 'svg':
        return b'<svg' in p.read_bytes()[:2048].lower() or b'<?xml' in b
    try:
        with Image.open(p) as im:
            im.verify()
        return True
    except Exception:
        return False


def a_jpeg(src: Path, dst: Path):
    with Image.open(src) as im:
        if getattr(im, 'is_animated', False):
            im = next(ImageSequence.Iterator(im)).copy()
        im.load()
        if im.mode in ('RGBA', 'LA', 'P'):
            im = im.convert('RGBA')
            bg = Image.new('RGB', im.size, (255, 255, 255))
            bg.paste(im, mask=im.split()[-1])
            im = bg
        else:
            im = im.convert('RGB')
        im.thumbnail((MAX, MAX), Image.LANCZOS)
        im.save(dst, 'JPEG', quality=82, optimize=True, progressive=True)


def video(src: Path, dst: Path, poster: Path):
    if not FFMPEG:
        shutil.copy2(src, dst)
        return
    if not dst.exists():
        subprocess.run([FFMPEG, '-y', '-loglevel', 'error', '-i', str(src), '-an', '-vf', "scale='min(960,iw)':-2",
                        '-c:v', 'libx264', '-preset', 'slow', '-crf', '30', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', str(dst)], check=True)
    if not poster.exists():
        # Fotograma a mitad del clip (más representativo que el primero).
        out = subprocess.run([FFMPEG, '-i', str(src)], capture_output=True, text=True).stderr
        dur = 2.0
        for line in out.splitlines():
            if 'Duration:' in line:
                h, m, s = line.split('Duration:')[1].split(',')[0].strip().split(':')
                dur = int(h) * 3600 + int(m) * 60 + float(s)
        subprocess.run([FFMPEG, '-y', '-loglevel', 'error', '-ss', str(max(0.0, dur / 2)), '-i', str(src), '-frames:v', '1',
                        '-vf', "scale='min(1280,iw)':-2", '-q:v', '3', str(poster)], check=True)


def main():
    lista = json.loads((HERE / 'imagenes_descarga.json').read_text(encoding='utf-8'))
    malas, n_img, n_vid = [], 0, 0
    for e in lista:
        src = ORIG / e['d'] / (e['c'] + '.' + e['ext'])
        if not src.exists() or not firma_ok(src, e['ext']):
            malas.append({'c': e['c'], 'url': e['url'], 'motivo': 'no descargado' if not src.exists() else 'el archivo no es una imagen o video válido'})
            continue
        out_dir = WEB / e['d']
        out_dir.mkdir(parents=True, exist_ok=True)
        dst = out_dir / e['f']
        if e['ext'] == 'mp4':
            video(src, dst, out_dir / (e['c'] + '_poster.jpg'))
            n_vid += 1
        elif e['ext'] == 'svg':
            shutil.copy2(src, dst)
            n_img += 1
        else:
            if not dst.exists():
                a_jpeg(src, dst)
            n_img += 1
    # Conserva las no válidas ya conocidas que importar.js excluyó de la lista (si no, volverían a entrar).
    previas = HERE / 'imagenes_invalidas.json'
    if previas.exists():
        urls = {e['url'] for e in lista}
        malas = [m for m in json.loads(previas.read_text(encoding='utf-8')) if m['url'] not in urls and m.get('motivo') != 'no descargado'] + malas
    (HERE / 'imagenes_invalidas.json').write_text(json.dumps(malas, ensure_ascii=False, indent=1), encoding='utf-8')
    tam = sum(f.stat().st_size for f in WEB.rglob('*') if f.is_file()) / 1048576
    print(f'Imágenes optimizadas: {n_img} · animaciones: {n_vid} · no válidas: {len(malas)} · tamaño web: {tam:.1f} MB')
    for m in malas:
        print('  NO VÁLIDA', m['c'], m['motivo'], m['url'])


if __name__ == '__main__':
    sys.exit(main())
