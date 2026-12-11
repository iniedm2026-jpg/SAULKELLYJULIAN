# Render de vista previa a partir de los STL exportados.
# Uso: blender -b --factory-startup --python render.py -- <carpeta_stl> <1,2,3,4> <salida.png> <vista> [completo]
import bpy, sys, os, math, glob
from mathutils import Vector, Matrix

sys.path.insert(0, os.path.dirname(__file__))
import trofeos as T

argv = sys.argv[sys.argv.index('--') + 1:]
SRC, IDS, PNG, VIEW = argv[0], [int(x) for x in argv[1].split(',')], argv[2], argv[3]
MODE = argv[4] if len(argv) > 4 else 'color'

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
SPACING = 135.0
M_place = T.M_FACE @ Matrix.Translation((0, T.PLAQUE_H / 2, -T.PLAQUE_T))


def load(path, color, M):
    bpy.ops.wm.stl_import(filepath=path)
    ob = bpy.context.selected_objects[0]
    ob.data.transform(M)
    ob.color = color
    return ob


for k, idx in enumerate(IDS):
    slug = T.TROPHIES[idx][0]
    off = Matrix.Translation(((k - (len(IDS) - 1) / 2) * SPACING, 0, 0))
    d = os.path.join(SRC, slug)
    if MODE == 'completo':
        load(os.path.join(d, f'{slug}_completo.stl'), (0.55, 0.57, 0.62, 1), off)
        continue
    for f in glob.glob(os.path.join(d, 'multicolor', '*.stl')):
        name = os.path.basename(f)[:-4]
        color = T.COLORS[name.rsplit('_', 1)[1]]
        load(f, color, off @ M_place if '_placa_' in name else off)

scene.render.engine = 'BLENDER_WORKBENCH'
sh = scene.display.shading
sh.light = 'STUDIO'
sh.color_type = 'OBJECT'
sh.show_cavity = True
sh.cavity_type = 'BOTH'
sh.show_shadows = (os.environ.get("SOMBRAS", "1") == "1")
scene.display.shadow_focus = 0.6
scene.render.resolution_x = 1800 if len(IDS) > 1 else 900
scene.render.resolution_y = 1000
scene.render.film_transparent = False
scene.world = bpy.data.worlds.new('w')
scene.world.color = (0.93, 0.93, 0.92)
sh.background_type = 'VIEWPORT'
sh.background_color = (0.96, 0.96, 0.95)

az, el = {'front': (0, 8), 'tres': (-30, 18), 'atras': (150, 20), 'arriba': (-20, 55), 'lado': (90, 10)}[VIEW]
cam_data = bpy.data.cameras.new('cam')
cam_data.type = 'ORTHO'
cam_data.ortho_scale = 230 if len(IDS) == 1 else 140 * len(IDS) + 40
cam = bpy.data.objects.new('cam', cam_data)
scene.collection.objects.link(cam)
target = Vector((0, 0, 100))
a, e = math.radians(az), math.radians(el)
direction = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
cam.location = target + direction * 800
cam.rotation_euler = (-direction).to_track_quat('-Z', 'Y').to_euler()
cam_data.clip_end = 3000
scene.camera = cam
scene.render.filepath = PNG
bpy.ops.render.render(write_still=True)
print('RENDER', PNG)
