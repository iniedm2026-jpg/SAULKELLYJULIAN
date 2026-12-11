# -*- coding: utf-8 -*-
"""
comparativas.py - Láminas de comparación (Python 3 + Pillow + numpy; se ejecuta fuera de Blender).

Uso:  py -3 Scripts/comparativas.py [carpeta_base]
Lee Renders/_capa_*.png (generadas por renders_cerro_pando.py) y las referencias de Referencias/; escribe:
  Renders/comparacion_plano_gemelo.png   líneas del plano del gemelo (rojo) sobre el modelo, misma escala
  Renders/comparacion_plano_oficial.png  plano oficial CERRO PANDO: original y calibrado (factor declarado)
  Renders/comparacion_plano_oficial_2026.png  ídem con el plano de la ficha ACP 2026 (más resolución)
  Renders/comparacion_foto01.png         fotografía 01 junto al modelo con cámara aproximada
  Renders/lamina_vistas.jpg              hoja con todas las vistas renderizadas
Las referencias no se deforman para aparentar coincidencia: el plano oficial se muestra también sin tocar.
"""
import os, sys, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..'))
REN = os.path.join(BASE, 'Renders')
REF = os.path.join(BASE, 'Referencias')


def fnt(size, bold=False):
    for f in (('arialbd.ttf' if bold else 'arial.ttf'), 'DejaVuSans.ttf'):
        for d in (os.path.join(os.environ.get('WINDIR', r'C:\Windows'), 'Fonts'), ''):
            try:
                return ImageFont.truetype(os.path.join(d, f), size)
            except Exception:
                pass
    return ImageFont.load_default()


def titulo(img, txt, sub=None, h=70):
    W = img.width
    out = Image.new('RGB', (W, img.height + h), (250, 250, 248))
    out.paste(img, (0, h))
    d = ImageDraw.Draw(out)
    d.text((16, 10), txt, fill=(20, 30, 60), font=fnt(26, True))
    if sub:
        d.text((16, 42), sub, fill=(70, 70, 70), font=fnt(17))
    return out


def overlay_lines(render_rgba, plan_gray, color=(220, 0, 0), thr=0.6, bg=(255, 255, 255)):
    H, W = plan_gray.shape
    r = np.asarray(render_rgba.resize((W, H), Image.LANCZOS)).astype(float) / 255
    out = np.ones((H, W, 3)) * np.array(bg) / 255
    a = r[..., 3:4]
    out = out * (1 - a * 0.85) + r[..., :3] * a * 0.85
    out[plan_gray < thr] = np.array(color) / 255
    return Image.fromarray((out * 255).astype(np.uint8))


def main():
    hechos = []
    # ---- plano del gemelo (isótropo) ----
    capa = os.path.join(REN, '_capa_plano_gemelo.png')
    pl = os.path.join(REF, 'Complementarias_gemelo_Cerro_Jefe', 'Plano_lateral_Cerro_Jefe_ACP.png')
    if os.path.exists(capa) and os.path.exists(pl):
        plan = Image.open(pl).convert('L')
        S = 2
        plan2 = plan.resize((plan.width * S, plan.height * S), Image.LANCZOS)
        g = np.asarray(plan2).astype(float) / 255
        img = overlay_lines(Image.open(capa).convert('RGBA'), g, thr=0.70)
        img = titulo(img, 'Perfil de estribor: modelo (render ortográfico) vs plano de perfil ACP (líneas rojas)',
                     'Plano del gemelo CERRO JEFE (mismo dibujo que la ficha del CERRO PANDO, ráster isótropo); '
                     'escala 29.48 px/m, origen en flotación y media eslora; sin deformación del plano.')
        p = os.path.join(REN, 'comparacion_plano_gemelo.png')
        img.save(p)
        hechos.append(p)
    # ---- plano oficial del CERRO PANDO ----
    capa = os.path.join(REN, '_capa_plano_oficial.png')
    pl = os.path.join(REF, '01_Referencias', 'Oficial_ACP', 'Plano_lateral_oficial_ACP.png')
    if os.path.exists(capa) and os.path.exists(pl):
        plan = Image.open(pl).convert('L')
        sx, sz = 17.99, 14.81
        k = 3
        Wc = plan.width * k
        Hc = int(round(plan.height * (sx / sz) * k))
        cal = plan.resize((Wc, Hc), Image.LANCZOS)
        g = np.asarray(cal).astype(float) / 255
        ov = overlay_lines(Image.open(capa).convert('RGBA'), g, thr=0.80)
        orig = plan.resize((Wc, plan.height * k), Image.LANCZOS).convert('RGB')
        sheet = Image.new('RGB', (Wc, orig.height + ov.height + 40), (250, 250, 248))
        sheet.paste(orig, (0, 0))
        d = ImageDraw.Draw(sheet)
        d.text((10, orig.height + 8), 'Abajo: mismo plano escalado en vertical x %.3f (14.81 -> 17.99 px/m) según el '
               'calado 6.18 m, el puntal 5.17 m y la hélice de 2.80 m; líneas rojas sobre el modelo.' % (sx / sz),
               fill=(60, 60, 60), font=fnt(16))
        sheet.paste(ov, (0, orig.height + 40))
        img = titulo(sheet, 'Plano oficial de la ficha ACP del CERRO PANDO (arriba: ráster original, sin tocar)',
                     'El ráster del PDF está comprimido verticalmente (0.823); la calibración usa datos oficiales, '
                     'no se ajusta para aparentar coincidencia.')
        p = os.path.join(REN, 'comparacion_plano_oficial.png')
        img.save(p)
        hechos.append(p)
    # ---- plano de la ficha ACP 2026 (mismo dibujo, más resolución) ----
    capa = os.path.join(REN, '_capa_plano_oficial_2026.png')
    pl = os.path.join(REF, '01_Referencias', 'Oficial_ACP', 'Plano_lateral_oficial_ACP_2026.png')
    if os.path.exists(capa) and os.path.exists(pl):
        plan = Image.open(pl).convert('L')
        sx, sz = 27.99, 23.14
        k = 2
        Wc = plan.width * k
        Hc = int(round(plan.height * (sx / sz) * k))
        g = np.asarray(plan.resize((Wc, Hc), Image.LANCZOS)).astype(float) / 255
        ov = overlay_lines(Image.open(capa).convert('RGBA'), g, thr=0.80)
        orig = plan.resize((Wc, plan.height * k), Image.LANCZOS).convert('RGB')
        sheet = Image.new('RGB', (Wc, orig.height + ov.height + 40), (250, 250, 248))
        sheet.paste(orig, (0, 0))
        ImageDraw.Draw(sheet).text((10, orig.height + 8), 'Abajo: mismo plano escalado en vertical x %.3f (%.2f -> %.2f px/m) '
                                   'según el calado de 6.18 m; líneas rojas sobre el modelo (render ortográfico de '
                                   'estribor).' % (sx / sz, sz, sx), fill=(60, 60, 60), font=fnt(16))
        sheet.paste(ov, (0, orig.height + 40))
        img = titulo(sheet, 'Plano oficial de la ficha ACP 2026 del CERRO PANDO (arriba: ráster original, sin tocar)',
                     'Mismo dibujo que la ficha anterior con 1.54 veces más resolución (968 x 519 px); también '
                     'comprimido en vertical (%.3f). Escala horizontal por la eslora de 28.90 m.' % (sz / sx))
        p = os.path.join(REN, 'comparacion_plano_oficial_2026.png')
        img.save(p)
        hechos.append(p)
    # ---- foto 01 ----
    capa = os.path.join(REN, '_capa_foto01.png')
    fo = os.path.join(REF, '01_Referencias', 'Fotografias', '01_Tres_cuartos_desde_arriba_MarineTraffic.png')
    if os.path.exists(capa) and os.path.exists(fo):
        ph = Image.open(fo).convert('RGB')
        r = Image.open(capa).convert('RGBA').resize((ph.width * 2, ph.height * 2), Image.LANCZOS)
        ph2 = ph.resize((ph.width * 2, ph.height * 2), Image.LANCZOS)
        bg = Image.new('RGB', r.size, (128, 132, 136))
        bg.paste(r, (0, 0), r)
        mix = ph2.copy()
        a = r.split()[3].point(lambda v: int(v * 0.5))
        r2 = r.copy()
        r2.putalpha(a)
        mix = Image.alpha_composite(mix.convert('RGBA'), r2).convert('RGB')
        sheet = Image.new('RGB', (ph2.width * 3 + 40, ph2.height), (250, 250, 248))
        sheet.paste(ph2, (0, 0))
        sheet.paste(bg, (ph2.width + 20, 0))
        sheet.paste(mix, (2 * ph2.width + 40, 0))
        cam = {}
        try:
            with open(os.path.join(BASE, 'Scripts', 'cp', 'camara_foto01.json'), encoding='utf-8') as f:
                cam = json.load(f)
        except Exception:
            pass
        img = titulo(sheet, 'Fotografía 01 (MarineTraffic, © Darren Round) | modelo con cámara aproximada | fundido 50 %',
                     'Cámara estimada por ajuste de correspondencias (error medio %.1f px, elevación %s°). '
                     'Las diferencias incluyen error de cámara además de error geométrico.'
                     % (cam.get('error_medio_px', float('nan')), cam.get('elevacion_deg', '?')))
        p = os.path.join(REN, 'comparacion_foto01.png')
        img.save(p)
        hechos.append(p)
    # ---- escapes: fotos reales frente a vistas del modelo ----
    FA = os.path.join(REF, 'Fotografias_adicionales')
    pares = [
        (os.path.join(FA, '06_Cerro_Pando_vista_de_proa.jfif'), (345, 180, 455, 280),
         os.path.join(REN, 'render_frente_chimeneas.png'), (0.24, 0.10, 0.76, 0.56), 'Proa (foto 06)'),
        (os.path.join(FA, 'Armon_pruebas_de_mar_2013', 'Armon_CerroPando_2013_03.jpg'), (320, 170, 440, 300),
         os.path.join(REN, 'render_tres_cuartos_chimeneas.png'), (0.28, 0.0, 0.72, 0.80), 'Tres cuartos por babor (Armon 03)'),
        (os.path.join(FA, 'Armon_pruebas_de_mar_2013', 'Armon_CerroPando_2013_04.jpg'), (250, 150, 420, 300),
         os.path.join(REN, 'render_lateral_babor.png'), None, 'Costado de babor (Armon 04)'),
    ]
    filas = []
    for fp, fb, rp, rb, et in pares:
        if not (os.path.exists(fp) and os.path.exists(rp)):
            continue
        a = Image.open(fp).convert('RGB').crop(fb).resize((640, 600), Image.BICUBIC)
        r = Image.open(rp).convert('RGB')
        if rb is None:     # ortográfica de babor: 38 m de ancho, z = 3.7 en el centro, +x a la izquierda
            W_, H_ = r.size
            s_ = W_ / 38.0
            r = r.crop((int(W_ / 2 - 9.5 * s_), int(H_ / 2 - 9.8 * s_), int(W_ / 2 + 1.5 * s_), int(H_ / 2 + 0.3 * s_)))
        else:
            w_, h_ = r.size
            r = r.crop((int(w_ * rb[0]), int(h_ * rb[1]), int(w_ * rb[2]), int(h_ * rb[3])))
        r = r.resize((640, 600), Image.LANCZOS)
        t = Image.new('RGB', (1300, 640), (250, 250, 248))
        t.paste(a, (0, 40))
        t.paste(r, (660, 40))
        ImageDraw.Draw(t).text((8, 8), et + '  |  modelo', fill=(20, 30, 60), font=fnt(20, True))
        filas.append(t)
    if filas:
        sheet = Image.new('RGB', (1300, 640 * len(filas)), (250, 250, 248))
        for i, t in enumerate(filas):
            sheet.paste(t, (0, i * 640))
        img = titulo(sheet, 'Escapes del CERRO PANDO: fotografías reales (izquierda) y modelo (derecha)',
                     'Fotos: Astilleros Armon (pruebas de mar 2013) y foto 06 aportada; vistas del modelo con cámaras aproximadas.')
        p = os.path.join(REN, 'comparacion_escapes.png')
        img.save(p)
        hechos.append(p)
    # ---- hoja de vistas ----
    vistas = ['lateral_estribor', 'lateral_babor', 'proa', 'popa', 'superior', 'inferior', 'tres_cuartos_proa',
              'tres_cuartos_popa', 'detalle_puente', 'casco_inferior_propulsion', 'detalle_popa_chigres',
              'frente_chimeneas', 'tres_cuartos_chimeneas']
    tiles = []
    for v in vistas:
        p = os.path.join(REN, f'render_{v}.png')
        if os.path.exists(p):
            im = Image.open(p).convert('RGB')
            im.thumbnail((720, 405))
            t = Image.new('RGB', (720, 440), (250, 250, 248))
            t.paste(im, ((720 - im.width) // 2, 35))
            ImageDraw.Draw(t).text((8, 8), v.replace('_', ' '), fill=(20, 30, 60), font=fnt(20, True))
            tiles.append(t)
    if tiles:
        cols = 3
        rows = (len(tiles) + cols - 1) // cols
        sheet = Image.new('RGB', (cols * 720, rows * 440), (250, 250, 248))
        for i, t in enumerate(tiles):
            sheet.paste(t, ((i % cols) * 720, (i // cols) * 440))
        p = os.path.join(REN, 'lamina_vistas.jpg')
        sheet.save(p, quality=90)
        hechos.append(p)
    for p in hechos:
        print('OK', os.path.relpath(p, BASE))
    if not hechos:
        print('AVISO: no se generó ninguna lámina (faltan capas o referencias)')


if __name__ == '__main__':
    main()
