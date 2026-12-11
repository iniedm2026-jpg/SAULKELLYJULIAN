# -*- coding: utf-8 -*-
"""scene_setup.py - FASE 17: camara, iluminacion, suelo y fondo (presentacion industrial limpia)."""
import math

import bpy
from mathutils import Vector

import materials as MAT


def machine_bbox():
    pts = []
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.get('inventorKey'):
            for c in o.bound_box:
                pts.append(o.matrix_world @ Vector(c))
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return lo, hi


def setup(log, mech_focus=None):
    sc = bpy.context.scene
    env = bpy.data.collections.new('ENTORNO')
    sc.collection.children.link(env)
    lo, hi = machine_bbox()
    ctr = (lo + hi) / 2
    size = (hi - lo)
    envm = MAT.env_materials()
    # suelo bajo la compuerta
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(ctr.x, ctr.y, lo.z - 0.005))
    floor = bpy.context.active_object
    floor.name = 'ENV_Suelo'
    floor.scale = (size.x * 4 + 20, size.y * 1.6 + 20, 1)
    floor.data.materials.append(envm['floor'])
    for c in floor.users_collection:
        c.objects.unlink(floor)
    env.objects.link(floor)
    # marca de seguridad (perimetro de la zona de operacion)
    for i, side in enumerate((1, -1)):
        bpy.ops.mesh.primitive_plane_add(size=1.0, location=(ctr.x + side * (size.x / 2 + 1.5), ctr.y, lo.z + 0.002))
        o = bpy.context.active_object
        o.name = 'ENV_Marca_Seguridad_%d' % (i + 1)
        o.scale = (0.12, size.y + 2.4, 1)
        o.data.materials.append(envm['safety'])
        for c in o.users_collection:
            c.objects.unlink(o)
        env.objects.link(o)
    # luces
    sun_d = bpy.data.lights.new('ENV_Sol', 'SUN')
    sun_d.energy = 3.5
    sun_d.angle = math.radians(3)
    sun = bpy.data.objects.new('ENV_Sol', sun_d)
    sun.rotation_euler = (math.radians(50), math.radians(10), math.radians(35))
    env.objects.link(sun)
    fill_d = bpy.data.lights.new('ENV_Relleno', 'AREA')
    fill_d.energy = 1500
    fill_d.size = 10
    fill = bpy.data.objects.new('ENV_Relleno', fill_d)
    fill.location = (ctr.x - 8, ctr.y, hi.z + 6)
    fill.rotation_euler = (0, math.radians(-35), 0)
    env.objects.link(fill)
    # fondo
    world = bpy.data.worlds.new('ENV_Mundo')
    world.use_nodes = True
    bg = world.node_tree.nodes.get('Background')
    bg.inputs['Color'].default_value = (0.62, 0.66, 0.70, 1.0)
    bg.inputs['Strength'].default_value = 0.8
    sc.world = world
    # camara general (ve todo el mecanismo)
    cam_d = bpy.data.cameras.new('CAM_General')
    cam_d.lens = 35
    cam_d.clip_end = 500
    cam = bpy.data.objects.new('CAM_General', cam_d)
    env.objects.link(cam)
    target = mech_focus if mech_focus is not None else ctr
    d = Vector((1.0, -0.25, 0.45)).normalized()
    dist = max(size.y, size.x) * 0.95
    cam.location = Vector(target) + d * dist
    cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    sc.camera = cam
    # render
    sc.render.engine = 'BLENDER_EEVEE' if 'BLENDER_EEVEE' in {e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items} else sc.render.engine
    sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
    sc.view_settings.view_transform = 'AgX' if 'AgX' in [i.identifier for i in sc.view_settings.bl_rna.properties['view_transform'].enum_items] else 'Filmic'
    log('escena: suelo, marcas, sol + relleno, fondo y CAM_General')
    return env, cam
