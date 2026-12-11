# -*- coding: utf-8 -*-
"""stage_import.py - Etapa 1: importa el ensamblaje y guarda PASAMANOS_MASTER.blend."""
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402
import import_cad  # noqa: E402

log = common.Logger('blender.log')
import_cad.clean_scene()
res = import_cad.import_assembly(log)
common.save_json(res['records'], common.META, 'blender_objects.json')
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(common.BLEND, 'PASAMANOS_MASTER.blend'))
log('guardado PASAMANOS_MASTER.blend, objetos=%d' % len(bpy.data.objects))
log.flush()
