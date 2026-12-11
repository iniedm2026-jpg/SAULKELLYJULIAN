# -*- coding: utf-8 -*-
"""debug_limits.py - topes por contacto con BVH (depuracion)."""
import json
import os
import sys
import time

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402
import rig  # noqa: E402
import validation as V  # noqa: E402

log = common.Logger('kinematics.log')
K = common.load_json(common.META, 'kinematics.json')
K.setdefault('sim', {'e_model': K['solver']['e0']})
mech, kin, ctrl = rig.build_rig(K, log)
bpy.context.view_layer.update()
t0 = time.time()
chk = V.Checker(log)
mech._last = None
rig.pose(mech, kin, ctrl, K['solver']['e0'])
base = chk.set_baseline()
log('contactos base (intencionales) en la pose del modelo: %d pares (%.1fs)' % (len(base), time.time() - t0))
res = V.find_contact_limits(mech, kin, ctrl, chk, K['solver']['e0'], step=float(os.environ.get('STEP', '0.02')), log=log)
common.save_json({'baseline_pairs': [[a, b, n] for (a, b), n in base.items()], 'limits': res},
                 common.TESTS, '_debug_limits.json')
log('tiempo %.1fs' % (time.time() - t0))
log.flush()
