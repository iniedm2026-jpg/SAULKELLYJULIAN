# -*- coding: utf-8 -*-
"""render_util.py - renders de inspeccion (Workbench, colores por coleccion)."""
import os

import bpy
from mathutils import Vector

COL = {'FRAME': (0.55, 0.55, 0.58), 'HANDRAIL': (0.2, 0.6, 1.0), 'ARMS': (1.0, 0.55, 0.1), 'LINKAGES': (0.2, 0.85, 0.3),
       'CYLINDER': (0.9, 0.15, 0.15), 'FASTENERS': (0.95, 0.9, 0.2), 'OTHER': (0.7, 0.4, 0.9)}


def setup(res=(1600, 1000)):
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_WORKBENCH'
    sc.display.shading.color_type = 'OBJECT'
    sc.display.shading.light = 'STUDIO'
    sc.display.shading.show_cavity = True
    sc.render.resolution_x, sc.render.resolution_y = res
    for o in bpy.data.objects:
        if o.type == 'MESH':
            c = COL.get(o.get('collection', 'OTHER'), (0.5, 0.5, 0.5))
            o.color = (c[0], c[1], c[2], 1)
    cam = bpy.data.objects.get('InspCam')
    if cam is None:
        cd = bpy.data.cameras.new('InspCam')
        cd.type = 'ORTHO'
        cam = bpy.data.objects.new('InspCam', cd)
        sc.collection.objects.link(cam)
    sc.camera = cam
    return cam


def bbox_of(objs):
    pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return lo, hi


def render(path, center, size, direction=(1, 0, 0), only=None):
    sc = bpy.context.scene
    cam = setup()
    d = Vector(direction).normalized()
    cam.location = Vector(center) + d * size * 3
    cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    cam.data.ortho_scale = size
    cam.data.clip_end = size * 20
    if only is not None:
        keep = set(only)
        for o in bpy.data.objects:
            if o.type == 'MESH':
                o.hide_render = o not in keep
    os.makedirs(os.path.dirname(path), exist_ok=True)
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    for o in bpy.data.objects:
        if o.type == 'MESH':
            o.hide_render = False
