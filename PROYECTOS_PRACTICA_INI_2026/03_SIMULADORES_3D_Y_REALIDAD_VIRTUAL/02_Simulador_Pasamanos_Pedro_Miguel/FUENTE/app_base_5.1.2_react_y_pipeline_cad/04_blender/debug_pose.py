# -*- coding: utf-8 -*-
"""debug_pose.py - posa el rig a varias extensiones del cilindro y renderiza (depuracion de topes).
Uso: blender -b PASAMANOS_MASTER.blend -P debug_pose.py -- prefijo e1 e2 ... [--region u0 u1]"""
import os
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402
import render_util as RU  # noqa: E402
import rig  # noqa: E402

argv = sys.argv[sys.argv.index('--') + 1:]
prefix = argv[0]
vals = [float(x) for x in argv[1:] if not x.startswith('c=') and not x.startswith('s=')]
center = [float(x) for x in next((a[2:] for a in argv if a.startswith('c=')), '0,0,0').split(',')]
size = float(next((a[2:] for a in argv if a.startswith('s=')), '6'))
log = common.Logger('blender.log')
K = common.load_json(common.META, 'kinematics.json')
K.setdefault('sim', {'e_model': K['solver']['e0']})
mech, kin, ctrl = rig.build_rig(K, log)
for e in vals:
    mech._last = None
    st = rig.pose(mech, kin, ctrl, e)
    bpy.context.view_layer.update()
    RU.render('%s_e%03d.png' % (prefix, int(round(e * 100))), center, size, (1, 0, 0))
    print('pose', e, st['d1'] if st else None)
