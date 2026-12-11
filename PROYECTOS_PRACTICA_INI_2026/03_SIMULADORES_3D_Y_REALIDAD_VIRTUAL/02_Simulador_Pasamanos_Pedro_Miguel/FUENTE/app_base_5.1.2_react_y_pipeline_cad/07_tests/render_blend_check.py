# Render de verificacion del .blend del simulador (camara, luces y animacion propias del archivo)
import bpy
sc = bpy.context.scene
sc.frame_set(150)
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
sc.render.resolution_percentage = 100
if sc.render.engine.startswith('BLENDER_EEVEE'):
    try:
        sc.eevee.taa_render_samples = 16
    except Exception:
        pass
sc.render.filepath = 'D:/project_pasamanos/07_tests/screens/blend_frame150.png'
bpy.ops.render.render(write_still=True)
c = bpy.data.objects['MECHANISM']
print('extension@150 =', c['extension'], 'engine', sc.render.engine)
