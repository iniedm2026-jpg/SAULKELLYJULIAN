# -*- coding: utf-8 -*-
"""
exportar_escala_real.py - Exporta el modelo maestro COMPLETO a escala real 1:1 en STL y OBJ (+MTL y texturas).

Uso:  blender -b Blender/Cerro_Pando_Master.blend --python Scripts/exportar_escala_real.py -- <carpeta> <nombre>
          [--escala 1000] [--solo-stl] [--conservar-texto-caseta]
  --escala N                 unidades por metro (1000 = milímetros, por defecto; 100 = centímetros)
  --solo-stl                 no escribe el OBJ
  --conservar-texto-caseta   no quita el "CANAL DE PANAMÁ" pequeño de los costados de la caseta

Todas las mallas que se renderizan (44 objetos, con interior del puente, vidrios, bandera, barandillas...),
sin engrosar ni simplificar nada. STL binario con Z arriba; OBJ con Y arriba (convención OBJ) y materiales;
proa hacia +X en ambos. Mide las cotas de la ficha oficial sobre el propio modelo y las guarda en
Documentacion/verificacion_escala_real.json. No guarda el .blend.
"""
import bpy, bmesh, sys, os, json, re, shutil
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from cp import params as P

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
pos = [a for a in argv if not a.startswith('--')]
OUTD, BASE = pos[0], pos[1]
ESCALA = float(argv[argv.index('--escala') + 1]) if '--escala' in argv else 1000.0
SOLO_STL = '--solo-stl' in argv
QUITAR_TEXTO = '--conservar-texto-caseta' not in argv
os.makedirs(OUTD, exist_ok=True)
info = {'escala_unidades_por_metro': ESCALA}

# 1) "CANAL DE PANAMÁ" pequeño de los costados de la caseta (tocaba el portillo): se quita con la misma regla
#    de posición que las versiones de impresión; la estrella pequeña de encima se conserva
if QUITAR_TEXTO:
    ob = bpy.data.objects['Rotulos']
    bm = bmesh.new(); bm.from_mesh(ob.data)
    mw = ob.matrix_world
    seen, quitar, n_isl, n_quit = set(), [], 0, 0
    for f0 in bm.faces:
        if f0.index in seen:
            continue
        stack, isl = [f0], []
        seen.add(f0.index)
        while stack:
            f = stack.pop(); isl.append(f)
            for e in f.edges:
                for g in e.link_faces:
                    if g.index not in seen:
                        seen.add(g.index); stack.append(g)
        n_isl += 1
        co = np.array([(mw @ v.co)[:] for f in isl for v in f.verts])
        lo, hi = co.min(0), co.max(0)
        if -1.35 < lo[0] and hi[0] < -0.15 and 4.10 < lo[2] and hi[2] < 4.275 and 4.15 < abs(co[:, 1].mean()) < 4.30:
            quitar.extend(isl)
            n_quit += 1
    vq = {v for f in quitar for v in f.verts}
    bmesh.ops.delete(bm, geom=list(set(quitar)), context='FACES_ONLY')
    bmesh.ops.delete(bm, geom=[v for v in vq if v.is_valid and not v.link_faces], context='VERTS')
    bm.to_mesh(ob.data); bm.free()
    info['texto_caseta_piezas_quitadas'] = n_quit
    print('Rotulos: islas %d, quitadas (texto pequeño de la caseta) %d' % (n_isl, n_quit))

# 2) objetos: todas las mallas que se renderizan
objs = [o for o in bpy.context.scene.objects if o.type == 'MESH' and not o.hide_render and o.visible_get()]
bpy.ops.object.select_all(action='DESELECT')
for o in objs:
    o.select_set(True)
bpy.context.view_layer.objects.active = objs[0]
dg = bpy.context.evaluated_depsgraph_get()


def pts(o):
    ev = o.evaluated_get(dg); me = ev.to_mesh()
    a = np.array([(ev.matrix_world @ v.co)[:] for v in me.vertices]); ev.to_mesh_clear()
    return a


# 3) cotas de la ficha oficial medidas en el modelo (m)
allp = np.concatenate([pts(o) for o in objs])
lo, hi = allp.min(0), allp.max(0)
info['eslora_sobre_defensas_m'] = round(float(hi[0] - lo[0]), 4)
info['manga_sobre_defensas_m'] = round(float(hi[1] - lo[1]), 4)
info['calado_maximo_m'] = round(float(-lo[2]), 4)
info['altura_total_m'] = round(float(hi[2] - lo[2]), 4)
for nm in ('Azimutal_Babor_Helice', 'Azimutal_Estribor_Helice'):
    co = np.array([v.co[:] for v in bpy.data.objects[nm].data.vertices])
    info['helice_D_m_' + nm] = round(float(2 * np.hypot(co[:, 1], co[:, 2]).max()), 5)
    if abs(info['helice_D_m_' + nm] - P.D_HELICE) > 0.0005:
        print('AVISO: diámetro de hélice %.4f m distinto del oficial %.2f m' % (info['helice_D_m_' + nm], P.D_HELICE))
p = pts(bpy.data.objects['Cabestrante_Proa']); c = (p.min(0) + p.max(0)) / 2
r = np.round(np.hypot(p[:, 0] - c[0], p[:, 1] - c[1]), 4)
info['cabestrante_tambor_D_m'] = round(float(2 * r[np.argmin(np.abs(r - P.D_TAMBOR_CABESTRANTE / 2))]), 4)
pc = pts(bpy.data.objects['Casco_Forro']); sel = pc[(np.abs(pc[:, 0]) < 0.6) & (np.abs(pc[:, 1]) < 0.6)]
pk = pts(bpy.data.objects['Cubierta_Principal']); sk = pk[np.abs(pk[:, 0]) < 0.6]
borde = sk[np.abs(sk[:, 1]) > np.abs(sk[:, 1]).max() - 0.05]
info['linea_base_z_m'] = round(float(sel[:, 2].min()), 4)
info['cubierta_costado_z_m'] = round(float(borde[:, 2].min()), 4)
info['puntal_m'] = round(info['cubierta_costado_z_m'] - info['linea_base_z_m'], 4)
info['objetos'] = len(objs)
info['materiales'] = len({s.material.name for o in objs for s in o.material_slots if s.material})
info['triangulos'] = int(sum(sum(len(q.vertices) - 2 for q in o.evaluated_get(dg).data.polygons) for o in objs))

# 4) exportar
stl = os.path.join(OUTD, BASE + '.stl')
bpy.ops.wm.stl_export(filepath=stl, export_selected_objects=True, global_scale=ESCALA, apply_modifiers=True,
                      ascii_format=False, forward_axis='Y', up_axis='Z')
info['archivos'] = [os.path.basename(stl)]
if not SOLO_STL:
    obj = os.path.join(OUTD, BASE + '.obj')
    bpy.ops.wm.obj_export(filepath=obj, export_selected_objects=True, global_scale=ESCALA, apply_modifiers=True,
                          forward_axis='NEGATIVE_Z', up_axis='Y', export_uv=True, export_normals=True,
                          export_materials=True, path_mode='COPY', export_triangulated_mesh=False,
                          export_object_groups=False, export_material_groups=False)
    info['archivos'].append(os.path.basename(obj))
    # las texturas van empaquetadas en el .blend y el exportador no las copia: se copian de Texturas/
    mtl = os.path.splitext(obj)[0] + '.mtl'
    tex_dir = os.path.join(os.path.dirname(HERE), 'Texturas')
    for t in sorted(set(re.findall(r'(CP_[\w]+\.(?:jpg|png))', open(mtl, encoding='utf-8').read()))):
        shutil.copy2(os.path.join(tex_dir, t), os.path.join(OUTD, t))
        info['archivos'].append(t)
    info['archivos'].append(os.path.basename(mtl))
doc = os.path.join(os.path.dirname(HERE), 'Documentacion', 'verificacion_escala_real.json')
with open(doc, 'w', encoding='utf-8') as f:
    json.dump(info, f, ensure_ascii=False, indent=1)
print('INFO', json.dumps(info, ensure_ascii=False))
