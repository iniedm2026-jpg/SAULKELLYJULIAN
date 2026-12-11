# -*- coding: utf-8 -*-
"""inspect_render.py - Renders de inspeccion (Workbench) para analizar el mecanismo.
Uso: blender --background --python inspect_render.py -- [blend] [salida_prefijo] [filtro_top...]
"""
import math
import os
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
out_prefix = argv[0] if argv else os.path.join(common.TESTS, 'renders', 'view')
focus = argv[1:]
os.makedirs(os.path.dirname(out_prefix), exist_ok=True)

COL = {'FRAME': (0.55, 0.55, 0.58), 'HANDRAIL': (0.2, 0.6, 1.0), 'ARMS': (1.0, 0.55, 0.1), 'LINKAGES': (0.2, 0.85, 0.3),
       'CYLINDER': (0.9, 0.15, 0.15), 'FASTENERS': (0.95, 0.9, 0.2), 'OTHER': (0.7, 0.4, 0.9)}
objs = [o for o in bpy.data.objects if o.type == 'MESH']
for o in objs:
    c = COL.get(o.get('collection', 'OTHER'), (0.5, 0.5, 0.5))
    o.color = (c[0], c[1], c[2], 1)
sel = objs
if focus:
    def match(o, f):
        if f.startswith('k:'):
            k = o.get('inventorKey', '')
            return any(k == x or k.startswith(x + ':') for x in f[2:].split(','))
        return f.lower() in (o.get('topAssembly', '') + o.get('inventorName', '')).lower()
    sel = [o for o in objs if any(match(o, f) for f in focus)]
    for o in objs:
        o.hide_render = o not in sel
pts = []
for o in sel:
    for c in o.bound_box:
        pts.append(o.matrix_world @ Vector(c))
lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
ctr = (lo + hi) / 2
size = max((hi - lo).length, 0.5)
print('bbox', lo, hi)
sc = bpy.context.scene
sc.render.engine = 'BLENDER_WORKBENCH'
sc.display.shading.color_type = 'OBJECT'
sc.display.shading.light = 'STUDIO'
sc.display.shading.show_cavity = True
sc.render.resolution_x = 1600
sc.render.resolution_y = 1000
sc.render.film_transparent = False
cam_data = bpy.data.cameras.new('InspCam')
cam_data.type = 'ORTHO'
cam = bpy.data.objects.new('InspCam', cam_data)
sc.collection.objects.link(cam)
sc.camera = cam
views = {
    'side_x': Vector((1, 0, 0)), 'top': Vector((0, 0, 1)), 'front_y': Vector((0, -1, 0)),
    'iso': Vector((1, -1, 0.8)),
}
for name, d in views.items():
    d = d.normalized()
    cam.location = ctr + d * size * 2
    cam.rotation_euler = (-d).to_track_quat('-Z', 'Y' if abs(d.z) < 0.99 else 'Y').to_euler()
    cam_data.ortho_scale = size * 1.05
    cam_data.clip_end = size * 10
    sc.render.filepath = '%s_%s.png' % (out_prefix, name)
    bpy.ops.render.render(write_still=True)
    print('render', sc.render.filepath)
