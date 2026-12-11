# -*- coding: utf-8 -*-
"""
stl_3_vistas_previas.py - Vistas previas de los STL de impresión (Blender, motor Workbench, aspecto de resina gris).

Uso:  blender -b --factory-startup --python Scripts/stl_3_vistas_previas.py -- <archivo.stl> <carpeta_salida> [prefijo]
"""
import bpy, sys, os, math
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
STL, OUTD = os.path.abspath(argv[0]), os.path.abspath(argv[1])
PRE = argv[2] if len(argv) > 2 else os.path.splitext(os.path.basename(STL))[0]
os.makedirs(OUTD, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.stl_import(filepath=STL)
ob = bpy.context.selected_objects[0]
me = ob.data
for p in me.polygons:
    p.use_smooth = False
mn = Vector([min(v.co[i] for v in me.vertices) for i in range(3)])
mx = Vector([max(v.co[i] for v in me.vertices) for i in range(3)])
c = (mn + mx) / 2
size = (mx - mn).length

sc = bpy.context.scene
sc.render.engine = 'BLENDER_WORKBENCH'
sh = sc.display.shading
sh.light = 'STUDIO'
sh.color_type = 'SINGLE'
sh.single_color = (0.55, 0.56, 0.58)
sh.show_cavity = True
sh.cavity_type = 'BOTH'
sh.curvature_ridge_factor = 1.0
sh.curvature_valley_factor = 1.0
sh.show_shadows = True
sh.shadow_intensity = 0.4
sc.display.shadow_focus = 0.2
sh.background_type = 'VIEWPORT'
sh.background_color = (0.96, 0.96, 0.97)
sc.render.resolution_percentage = 100
sc.render.film_transparent = False

cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
sc.collection.objects.link(cam)
sc.camera = cam

# vistas: (nombre, dirección desde el centro, distancia relativa, objetivo relativo, lente, resolución)
VIEWS = [
    ('tres_cuartos_proa', (1.0, 0.85, 0.55), 1.15, (0, 0, 0), 50, (1800, 1200)),
    ('tres_cuartos_popa', (-1.0, -0.85, 0.6), 1.15, (0, 0, 0), 50, (1800, 1200)),
    ('costado_babor', (0.0, 1.0, 0.08), 1.5, (0, 0, 0), 50, (2000, 1100)),
    ('planta', (0.0, 0.0, 1.0), 1.6, (0, 0, 0), 50, (1400, 1800)),
    ('detalle_puente_escapes', (0.9, 0.75, 0.55), 0.55, (0.03, 0.0, 0.25), 50, (1800, 1400)),
    ('detalle_popa', (-0.8, 0.9, 0.7), 0.5, (-0.36, 0.0, 0.12), 50, (1800, 1400)),
    ('detalle_proa_rotulo', (0.55, 1.0, 0.25), 0.45, (0.30, 0.18, 0.02), 50, (1800, 1300)),
]
for name, d, dist, off, lens, res in VIEWS:
    d = Vector(d).normalized()
    tgt = c + Vector((off[0] * (mx.x - mn.x), off[1] * (mx.y - mn.y), off[2] * (mx.z - mn.z)))
    cam.location = tgt + d * size * dist
    cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens = lens
    cam.data.clip_end = size * 10
    if name == 'planta':
        cam.rotation_euler = (0.0, 0.0, math.radians(90))
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.filepath = os.path.join(OUTD, '%s_%s.png' % (PRE, name))
    bpy.ops.render.render(write_still=True)
    print('vista', sc.render.filepath)
