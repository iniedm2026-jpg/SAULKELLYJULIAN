# -*- coding: utf-8 -*-
"""
materiales.py - Materiales PBR (Principled BSDF) y texturas procedurales horneadas a imagen.

Las texturas se generan con numpy dentro de Blender y se guardan en <salida>/Texturas, de modo que el
.blend, el GLB y el FBX las llevan como imágenes normales (no dependen de nodos procedurales).
"""
import bpy, os, math
import numpy as np
from . import params as P

_MATS = {}
_TEXDIR = None


def lin2srgb(x):
    x = np.clip(x, 0, 1)
    return np.where(x <= 0.0031308, 12.92 * x, 1.055 * np.power(x, 1 / 2.4) - 0.055)


def periodic_noise(rng, h, w, sigma):
    """Ruido gaussiano filtrado en frecuencia: periódico (enlosable) por construcción."""
    a = rng.standard_normal((h, w))
    fy = np.fft.fftfreq(h)[:, None]
    fx = np.fft.fftfreq(w)[None, :]
    k = np.exp(-((fx * w) ** 2 + (fy * h) ** 2) / (2 * (w / (2 * math.pi * sigma)) ** 2))
    r = np.real(np.fft.ifft2(np.fft.fft2(a) * k))
    r -= r.mean()
    s = r.std()
    return r / (s if s > 1e-9 else 1)


def save_image(name, rgb_lin, fmt='JPEG'):
    """rgb_lin: array (h, w, 3) lineal, fila 0 = arriba. Guarda en Texturas/ y devuelve la imagen."""
    h, w, _ = rgb_lin.shape
    srgb = lin2srgb(rgb_lin)
    rgba = np.ones((h, w, 4), np.float32)
    rgba[..., :3] = srgb[::-1]          # Blender: fila 0 = abajo
    ext = '.jpg' if fmt == 'JPEG' else '.png'
    path = os.path.join(_TEXDIR, name + ext)
    img = bpy.data.images.get(name + ext) or bpy.data.images.new(name + ext, w, h, alpha=False)
    if img.size[0] != w or img.size[1] != h:
        img.scale(w, h)
    img.pixels.foreach_set(rgba.ravel())
    img.filepath_raw = path
    img.file_format = fmt
    try:
        img.save()
    except Exception:
        sc = bpy.context.scene
        sc.render.image_settings.file_format = fmt
        img.save_render(path)
    img.filepath = path
    img.reload()
    return img


# --------------------------------------------------------------------------------------------
# Texturas
# --------------------------------------------------------------------------------------------
def tex_casco(n=1024):
    rng = np.random.default_rng(11)
    base = np.array(P.COLORES['azul_casco'])
    m = periodic_noise(rng, n, n, 60) * 0.5 + periodic_noise(rng, n, n, 8) * 0.25
    # chorreras verticales suaves (pintura envejecida)
    st = periodic_noise(rng, 1, n, 2.5)[0]
    streak = np.tile(st, (n, 1)) * periodic_noise(rng, n, n, 120)
    f = 1 + 0.10 * m + 0.06 * streak
    return save_image('CP_Casco_Azul', base[None, None, :] * f[..., None])


def tex_caucho(n=1024):
    rng = np.random.default_rng(12)
    base = np.array(P.COLORES['caucho'])
    m = periodic_noise(rng, n, n, 40)
    fine = periodic_noise(rng, n, n, 2)
    scuff = np.clip(periodic_noise(rng, n, n, 18) - 1.3, 0, None)
    f = 1 + 0.12 * m + 0.10 * fine + 1.6 * scuff
    return save_image('CP_Defensa_Caucho', base[None, None, :] * f[..., None])


def tex_cubierta(n=1024):
    rng = np.random.default_rng(13)
    base = np.array(P.COLORES['gris_cubierta'])
    grit = periodic_noise(rng, n, n, 1.0)
    m = periodic_noise(rng, n, n, 90)
    dirt = np.clip(periodic_noise(rng, n, n, 30), 0, None)
    f = 1 + 0.08 * grit + 0.035 * m - 0.04 * dirt
    return save_image('CP_Cubierta_Antideslizante', base[None, None, :] * f[..., None])


def tex_escape(W=512, H=1024):
    """Escape: tramo bajo bronce oscuro y tramo alto dorado claro (tinte térmico, como en las fotos),
    vetas longitudinales y hollín junto a la boca. v = 1 en la boca (fila 0 de la imagen)."""
    rng = np.random.default_rng(14)
    v = np.linspace(1, 0, H)[:, None]                 # fila 0 = boca
    u = np.linspace(0, 1, W)[None, :]
    stre = periodic_noise(rng, 1, W, 3.0)[0][None, :]
    stre2 = periodic_noise(rng, 1, W, 14.0)[0][None, :]
    bronce = np.array((0.36, 0.22, 0.11))
    oro = np.array((0.80, 0.60, 0.32))
    claro = np.array((0.90, 0.80, 0.58))
    k = np.clip((v - 0.24) / 0.03, 0, 1)             # transición bronce -> oro en el primer codo
    base = bronce[None, None, :] * (1 - k[..., None]) + oro[None, None, :] * k[..., None]
    col = base * (1 + 0.10 * stre[..., None] + 0.05 * stre2[..., None])
    hl = (np.clip(stre - 1.0, 0, 1) * k)[..., None] * 0.55
    col = col * (1 - hl) + claro[None, None, :] * hl
    edge = 1.10 + 0.0 * u                            # sin hollín exterior: el negro está en la boca
    soot = np.clip((v - (edge - 0.03)) / 0.03, 0, 1)
    drips = np.zeros((1, W))
    for _ in range(0):
        c0, wd, ln = rng.uniform(0, W), rng.uniform(4, 10), rng.uniform(0.01, 0.04)
        dx = np.minimum(np.abs(np.arange(W) - c0), W - np.abs(np.arange(W) - c0))
        drips = np.maximum(drips, (dx < wd) * ln)
    soot = np.maximum(soot, np.clip((v - (edge - 0.03 - drips)) / 0.02, 0, 1) * 0.8)
    blk = np.array((0.03, 0.028, 0.026))
    col = col * (1 - soot[..., None]) + blk[None, None, :] * soot[..., None]
    return save_image('CP_Escape_Dorado', np.clip(col, 0, 1))


def tex_bandera(W=600, H=400):
    """Bandera de Panamá: cuarteles blanco/rojo arriba, azul/blanco abajo; estrella azul y roja."""
    blanco = np.array((0.95, 0.95, 0.95))
    rojo = np.array((0.60, 0.03, 0.04))
    azul = np.array((0.02, 0.06, 0.32))
    img = np.zeros((H, W, 3))
    img[:H // 2, :W // 2] = blanco
    img[:H // 2, W // 2:] = rojo
    img[H // 2:, :W // 2] = azul
    img[H // 2:, W // 2:] = blanco
    yy, xx = np.mgrid[0:H, 0:W]

    def star(cx, cy, R, col):
        ri = R * 0.382
        poly = []
        for k in range(10):
            a = math.pi / 2 + k * math.pi / 5
            rr = R if k % 2 == 0 else ri
            poly.append((cx + rr * math.cos(a), cy - rr * math.sin(a)))
        inside = np.zeros((H, W), bool)
        for k in range(10):                      # regla par-impar (cruce de rayos)
            (x1, y1), (x2, y2) = poly[k], poly[(k + 1) % 10]
            cond = ((y1 > yy) != (y2 > yy))
            xint = (x2 - x1) * (yy - y1) / ((y2 - y1) if y2 != y1 else 1e-9) + x1
            inside ^= cond & (xx < xint)
        img[inside] = col
    star(W * 0.25, H * 0.25, H * 0.15, azul)
    star(W * 0.75, H * 0.75, H * 0.15, rojo)
    return save_image('CP_Bandera_Panama', img)


# --------------------------------------------------------------------------------------------
# Materiales
# --------------------------------------------------------------------------------------------
def principled(name, color, metal=0.0, rough=0.5, image=None, alpha=1.0, emit=0.0, uv_scale=None,
               coat=0.0, bump=0.0, bump_scale=8.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = (*color, 1.0)
    b.inputs['Metallic'].default_value = metal
    b.inputs['Roughness'].default_value = rough
    m.diffuse_color = (*color, 1.0)
    m.metallic = metal
    m.roughness = rough
    if coat and 'Coat Weight' in b.inputs:
        b.inputs['Coat Weight'].default_value = coat
    if image is not None:
        t = nt.nodes.new('ShaderNodeTexImage')
        t.image = image
        t.location = (-500, 250)
        if uv_scale:
            uvn = nt.nodes.new('ShaderNodeTexCoord')
            mp = nt.nodes.new('ShaderNodeMapping')
            mp.inputs['Scale'].default_value = (uv_scale, uv_scale, 1)
            nt.links.new(uvn.outputs['UV'], mp.inputs['Vector'])
            nt.links.new(mp.outputs['Vector'], t.inputs['Vector'])
            uvn.location = (-900, 250)
            mp.location = (-700, 250)
        nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
    if bump > 0:
        nz = nt.nodes.new('ShaderNodeTexNoise')
        nz.inputs['Scale'].default_value = bump_scale
        bp = nt.nodes.new('ShaderNodeBump')
        bp.inputs['Strength'].default_value = bump
        nt.links.new(nz.outputs['Fac'], bp.inputs['Height'])
        nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
        nz.location = (-500, -250)
        bp.location = (-250, -250)
    if alpha < 1.0:
        b.inputs['Alpha'].default_value = alpha
        try:
            m.surface_render_method = 'BLENDED'
        except Exception:
            try:
                m.blend_method = 'BLEND'
            except Exception:
                pass
        m.use_backface_culling = False
    if emit > 0:
        b.inputs['Emission Color'].default_value = (*color, 1.0)
        b.inputs['Emission Strength'].default_value = emit
    return m


def crear(texdir):
    """Crea todas las texturas y materiales; devuelve dict nombre_corto -> material."""
    global _TEXDIR
    _TEXDIR = texdir
    os.makedirs(texdir, exist_ok=True)
    C = P.COLORES
    t_casco = tex_casco()
    t_caucho = tex_caucho()
    t_cub = tex_cubierta()
    t_esc = tex_escape()
    t_band = tex_bandera()
    M = {}
    M['casco'] = principled('CP_Casco_Azul', C['azul_casco'], 0.0, 0.42, t_casco, uv_scale=0.12, coat=0.2)
    M['fondo'] = principled('CP_Fondo_Antiincrustante', C['rojo_fondo'], 0.0, 0.72)
    M['defensa'] = principled('CP_Defensa_Caucho', C['caucho'], 0.0, 0.86, t_caucho, uv_scale=0.35,
                              bump=0.25, bump_scale=30)
    M['cubierta'] = principled('CP_Cubierta_Antideslizante', C['gris_cubierta'], 0.0, 0.82, t_cub,
                               uv_scale=0.25, bump=0.15, bump_scale=120)
    M['blanco'] = principled('CP_Superestructura_Blanco', C['blanco'], 0.0, 0.38, coat=0.15)
    M['azul'] = principled('CP_Azul_Marino', C['azul_casco'], 0.0, 0.40, coat=0.2)
    M['gris'] = principled('CP_Equipo_Gris', C['gris_equipo'], 0.0, 0.45)
    M['gris_osc'] = principled('CP_Equipo_Gris_Oscuro', (0.10, 0.11, 0.115), 0.0, 0.5)
    M['acero'] = principled('CP_Acero_Mecanizado', (0.55, 0.56, 0.57), 1.0, 0.32)
    M['rojo'] = principled('CP_Rojo_Contraincendios', C['rojo_ci'], 0.0, 0.35, coat=0.2)
    M['amarillo'] = principled('CP_Amarillo_Seguridad', C['amarillo'], 0.0, 0.45)
    M['vidrio'] = principled('CP_Vidrio_Puente', C['vidrio'], 0.0, 0.03, alpha=0.62)
    M['inox'] = principled('CP_Escape_Dorado', (0.72, 0.52, 0.27), 1.0, 0.30, t_esc)
    M['inox_plata'] = principled('CP_Inox_Tubo_Auxiliar', (0.62, 0.62, 0.60), 1.0, 0.28)
    M['hollin'] = principled('CP_Hollin_Boca', C['negro'], 0.2, 0.75)
    M['baranda'] = principled('CP_Baranda_Azul_Oscuro', (0.015, 0.02, 0.04), 0.0, 0.45)
    M['bronce'] = principled('CP_Helice_Bronce', (0.55, 0.38, 0.18), 1.0, 0.22)
    M['cabo'] = principled('CP_Cabo_Sintetico', C['cabo_verde'], 0.0, 0.8, bump=0.4, bump_scale=60)
    M['rotulo'] = principled('CP_Rotulo_Blanco', (0.88, 0.88, 0.86), 0.0, 0.35)
    M['rotulo_marron'] = principled('CP_Placa_Nombre_Marron', C['marron_rotulo'], 0.0, 0.4)
    M['negro'] = principled('CP_Negro_Mate', C['negro'], 0.0, 0.6)
    M['interior'] = principled('CP_Interior_Gris', (0.18, 0.19, 0.20), 0.0, 0.7)
    M['consola'] = principled('CP_Consola', (0.04, 0.045, 0.05), 0.0, 0.5)
    M['luz'] = principled('CP_Lente_Luz', (0.85, 0.85, 0.80), 0.0, 0.1, emit=0.0)
    M['bandera'] = principled('CP_Bandera_Panama', (1, 1, 1), 0.0, 0.7, t_band)
    M['rejilla'] = principled('CP_Rejilla_Ventilacion', (0.03, 0.03, 0.035), 0.3, 0.55)
    M['salvavidas_r'] = principled('CP_Salvavidas_Naranja', (0.75, 0.10, 0.02), 0.0, 0.5)
    M['colision'] = principled('CP_Colision', (0.1, 0.8, 0.2), 0.0, 1.0, alpha=0.25)
    for k, m in M.items():
        m['cp_clave'] = k
    return M
