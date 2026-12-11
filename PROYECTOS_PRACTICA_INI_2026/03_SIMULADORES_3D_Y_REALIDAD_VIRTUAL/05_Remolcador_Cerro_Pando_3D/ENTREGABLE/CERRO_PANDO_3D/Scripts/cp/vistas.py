# -*- coding: utf-8 -*-
"""vistas.py - Definición de cámaras de presentación y comprobación (compartida por generador y renders)."""
import math

# nombre: (tipo, posición, objetivo o rotación, focal o escala ortográfica, resolución)
R169 = (1920, 1080)
VISTAS = {
    'lateral_estribor': ('ORTHO', (0.0, -80.0, 3.7), ('ROT', (90, 0, 0)), 38.0, (2400, 1350)),
    'lateral_babor': ('ORTHO', (0.0, 80.0, 3.7), ('ROT', (90, 0, 180)), 38.0, (2400, 1350)),
    'proa': ('ORTHO', (80.0, 0.0, 3.7), ('ROT', (90, 0, 90)), 22.0, (1600, 1600)),
    'popa': ('ORTHO', (-80.0, 0.0, 3.7), ('ROT', (90, 0, -90)), 22.0, (1600, 1600)),
    'superior': ('ORTHO', (0.0, 0.0, 80.0), ('ROT', (0, 0, 0)), 32.0, (2400, 1350)),
    'inferior': ('ORTHO', (0.0, 0.0, -80.0), ('ROT', (180, 0, 0)), 32.0, (2400, 1350)),
    'tres_cuartos_proa': ('PERSP', (31.0, -27.0, 15.0), ('LOOK', (0.5, 0.0, 3.2)), 40.0, R169),
    'tres_cuartos_popa': ('PERSP', (-31.0, 27.0, 13.0), ('LOOK', (-0.5, 0.0, 3.0)), 40.0, R169),
    'detalle_puente': ('PERSP', (14.0, -11.5, 11.5), ('LOOK', (2.6, 0.0, 8.0)), 42.0, R169),
    'casco_inferior_propulsion': ('PERSP', (22.0, -17.0, -9.5), ('LOOK', (2.0, 0.0, -3.5)), 35.0, R169),
    'detalle_popa_chigres': ('PERSP', (-21.0, -10.0, 10.0), ('LOOK', (-7.5, 0.0, 2.6)), 40.0, R169),
    'frente_chimeneas': ('PERSP', (95.0, 0.0, 9.0), ('LOOK', (1.0, 0.0, 6.6)), 150.0, (1600, 1600)),
    'tres_cuartos_chimeneas': ('PERSP', (65.0, 74.0, 13.0), ('LOOK', (4.0, 0.0, 8.5)), 150.0, R169),
}


def aplicar(cam, nombre):
    import bpy
    from mathutils import Vector
    tipo, loc, aim, val, res = VISTAS[nombre]
    cam.location = loc
    cd = cam.data
    if tipo == 'ORTHO':
        cd.type = 'ORTHO'
        cd.ortho_scale = val
    else:
        cd.type = 'PERSP'
        cd.lens = val
    if aim[0] == 'ROT':
        cam.rotation_euler = tuple(math.radians(a) for a in aim[1])
    else:
        d = (Vector(aim[1]) - Vector(loc)).normalized()
        cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    cd.clip_start = 0.1
    cd.clip_end = 500
    return res
