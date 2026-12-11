# -*- coding: utf-8 -*-
"""
renders_cerro_pando.py - Renders de comprobación y presentación (EEVEE, estudio neutro, sin agua).

Uso:
    blender -b Blender/Cerro_Pando_Master.blend --python Scripts/renders_cerro_pando.py -- [--salida <carpeta>]
            [--vistas a,b,c] [--escala 1.0] [--muestras 64]
Genera Renders/render_<vista>.png para las vistas de cp/vistas.py y las capas de comparación:
    Renders/_capa_plano_gemelo.png      (estribor, ortográfica, 29.48 px/m, encuadre del plano del gemelo)
    Renders/_capa_plano_oficial.png     (estribor, ortográfica, 17.99 px/m isótropo, encuadre del plano oficial)
    Renders/_capa_plano_oficial_2026.png (ídem, 27.99 px/m, encuadre del plano de la ficha ACP 2026)
    Renders/_capa_foto01.png            (cámara aproximada de la fotografía 01, estimada por PnP)
Las láminas comparativas se componen después con Scripts/comparativas.py (Python 3 + Pillow).
"""
import bpy, sys, os, math, json

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from cp import vistas

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []


def arg(name, default=None):
    if name in argv:
        i = argv.index(name)
        return argv[i + 1] if i + 1 < len(argv) else True
    return default


BASE = os.path.abspath(arg('--salida', os.path.dirname(HERE)))
OUT = os.path.join(BASE, 'Renders')
os.makedirs(OUT, exist_ok=True)
SEL = arg('--vistas', None)
ESC = float(arg('--escala', 1.0))
MUESTRAS = int(arg('--muestras', 64))

sc = bpy.context.scene
try:
    sc.render.engine = 'BLENDER_EEVEE'
except TypeError:
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
try:
    sc.eevee.taa_render_samples = MUESTRAS
    sc.eevee.use_shadows = True
    sc.eevee.use_raytracing = True
    sc.eevee.ray_tracing_options.resolution_scale = '1'
except Exception:
    pass
sc.view_settings.view_transform = 'AgX'
try:
    sc.view_settings.look = 'AgX - Medium High Contrast'
except Exception:
    pass
sc.render.image_settings.file_format = 'PNG'
sc.render.image_settings.color_mode = 'RGBA'

# ocultar referencias y cámaras de otras colecciones
for o in bpy.data.objects:
    if o.name.startswith('REF_'):
        o.hide_render = True

# --- mundo de estudio (gradiente neutro) ---
world = bpy.data.worlds.new('Estudio_Render')
world.use_nodes = True
nt = world.node_tree
for n in list(nt.nodes):
    nt.nodes.remove(n)
out = nt.nodes.new('ShaderNodeOutputWorld')
bg = nt.nodes.new('ShaderNodeBackground')
tc = nt.nodes.new('ShaderNodeTexCoord')
sep = nt.nodes.new('ShaderNodeSeparateXYZ')
ramp = nt.nodes.new('ShaderNodeValToRGB')
nt.links.new(tc.outputs['Generated'], sep.inputs[0])
nt.links.new(sep.outputs['Z'], ramp.inputs['Fac'])
ramp.color_ramp.elements[0].position = 0.40
ramp.color_ramp.elements[0].color = (0.30, 0.31, 0.32, 1)
ramp.color_ramp.elements[1].position = 0.85
ramp.color_ramp.elements[1].color = (0.62, 0.66, 0.70, 1)
nt.links.new(ramp.outputs['Color'], bg.inputs['Color'])
bg.inputs['Strength'].default_value = 1.0
nt.links.new(bg.outputs['Background'], out.inputs['Surface'])
sc.world = world

pres = bpy.data.collections.get('90_PRESENTACION') or sc.collection
sun = bpy.data.objects.get('Sol_Estudio')
if sun is None:
    sun = bpy.data.objects.new('Sol_Estudio', bpy.data.lights.new('Sol_Estudio', 'SUN'))
    pres.objects.link(sun)
sun.data.energy = 3.2
sun.data.angle = math.radians(2.0)
fill = bpy.data.objects.new('Relleno', bpy.data.lights.new('Relleno', 'SUN'))
fill.data.energy = 0.9
fill.rotation_euler = (math.radians(65), 0, math.radians(150))
pres.objects.link(fill)

# suelo neutro (dique) bajo el canto bajo del skeg
bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, -6.30))
suelo = bpy.context.active_object
suelo.name = 'Suelo_Estudio'
for c in list(suelo.users_collection):
    c.objects.unlink(suelo)
pres.objects.link(suelo)
ms = bpy.data.materials.new('Suelo_Estudio')
ms.use_nodes = True
ms.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.36, 0.37, 0.38, 1)
ms.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.8
suelo.data.materials.append(ms)

cam = bpy.data.objects.new('CAM_Render', bpy.data.cameras.new('CAM_Render'))
pres.objects.link(cam)
sc.camera = cam


def render(nombre, res, path, transparent=False, suelo_visible=True):
    sc.render.resolution_x = int(res[0] * ESC)
    sc.render.resolution_y = int(res[1] * ESC)
    sc.render.film_transparent = transparent
    suelo.hide_render = not suelo_visible
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print('RENDER', path)


def sun_for(nombre):
    az = {'lateral_babor': 150, 'popa': 120, 'tres_cuartos_popa': 140, 'detalle_popa_chigres': 160}.get(nombre, -35)
    el = {'inferior': -50, 'casco_inferior_propulsion': 40}.get(nombre, 42)
    sun.rotation_euler = (math.radians(90 - el) if el > 0 else math.radians(180 + el), 0, math.radians(az))


lista = SEL.split(',') if SEL else list(vistas.VISTAS) + ['_plano_gemelo', '_plano_oficial', '_plano_oficial_2026',
                                                         '_foto01']
for nombre in lista:
    if nombre in vistas.VISTAS:
        res = vistas.aplicar(cam, nombre)
        sun_for(nombre)
        render(nombre, res, os.path.join(OUT, f'render_{nombre}.png'),
               suelo_visible=nombre not in ('inferior', 'casco_inferior_propulsion', 'proa', 'popa',
                                           'lateral_babor', 'lateral_estribor'))
    elif nombre == '_plano_gemelo':
        # encuadre idéntico al plano del gemelo: 1075 x 679 px, 29.48 px/m, origen en píxel (513, 428)
        S, W, H = 29.48, 1075, 679
        cam.data.type = 'ORTHO'
        cam.data.ortho_scale = W / S
        cam.location = ((W / 2 - 513) / S, -80, (428 - H / 2) / S)
        cam.rotation_euler = (math.radians(90), 0, 0)
        sun_for('lateral_estribor')
        e0 = ESC
        ESC = 2.0
        render(nombre, (W, H), os.path.join(OUT, '_capa_plano_gemelo.png'), transparent=True, suelo_visible=False)
        ESC = e0
    elif nombre == '_plano_oficial':
        # plano oficial: 628 px de ancho a 17.99 px/m; se renderiza isótropo (altura = 338/14.81*17.99 px)
        Sx, W = 17.99, 628
        Hm = 338 / 14.81
        H = int(round(Hm * Sx))
        cam.data.type = 'ORTHO'
        cam.data.ortho_scale = W / Sx
        cam.location = ((W / 2 - 309) / Sx, -80, 214.5 / 14.81 - Hm / 2)
        cam.rotation_euler = (math.radians(90), 0, 0)
        e0 = ESC
        ESC = 3.0
        render(nombre, (W, H), os.path.join(OUT, '_capa_plano_oficial.png'), transparent=True, suelo_visible=False)
        ESC = e0
    elif nombre == '_plano_oficial_2026':
        # plano de la ficha ACP 2026 (mismo dibujo, 968 x 519 px): 27.99 px/m en X (defensas 72-881 px = 28.90 m),
        # 23.14 px/m en Z (flotación fila 329.3 -> canto bajo del patín fila 472.3 = 6.18 m); isótropo a 27.99 px/m
        Sx, Sz, W, Hp, x0, zw = 27.99, 23.14, 968, 519, 476.5, 329.3
        Hm = Hp / Sz
        H = int(round(Hm * Sx))
        cam.data.type = 'ORTHO'
        cam.data.ortho_scale = W / Sx
        cam.location = ((W / 2 - x0) / Sx, -80, zw / Sz - Hm / 2)
        cam.rotation_euler = (math.radians(90), 0, 0)
        e0 = ESC
        ESC = 2.0
        render(nombre, (W, H), os.path.join(OUT, '_capa_plano_oficial_2026.png'), transparent=True, suelo_visible=False)
        ESC = e0
    elif nombre == '_foto01':
        p = os.path.join(HERE, 'cp', 'camara_foto01.json')
        if os.path.exists(p):
            with open(p, encoding='utf-8') as f:
                cj = json.load(f)
            cam.data.type = 'PERSP'
            cam.data.sensor_fit = 'HORIZONTAL'
            cam.data.sensor_width = 36.0
            cam.data.lens = cj['lens_mm']
            cam.location = cj['location']
            cam.rotation_mode = 'QUATERNION'
            cam.rotation_quaternion = cj['quaternion']
            sun_for('tres_cuartos_proa')
            e0 = ESC
            ESC = 1.0
            render(nombre, (cj['res'][0], cj['res'][1]), os.path.join(OUT, '_capa_foto01.png'), transparent=True,
                   suelo_visible=False)
            ESC = e0
            cam.rotation_mode = 'XYZ'
print('FIN RENDERS')
