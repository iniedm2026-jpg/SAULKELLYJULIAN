# -*- coding: utf-8 -*-
"""
generar_cerro_pando.py - Reconstrucción 3D del remolcador CERRO PANDO (ACP, Armon 2013, casco 723).

Uso (Blender 4.2 LTS o posterior; probado con 5.0.1):
    blender -b --factory-startup --python Scripts/generar_cerro_pando.py -- [--salida <carpeta>] [--sin-lod]

La carpeta de salida por defecto es la carpeta padre de Scripts/ (CERRO_PANDO_3D). Se generan:
    Blender/Cerro_Pando_Master.blend, Blender/Cerro_Pando_Optimizado.blend,
    Export/Cerro_Pando.glb, Export/Cerro_Pando.fbx, Export/Cerro_Pando_LOD{0,1,2}.glb, Export/Cerro_Pando_Colision.glb,
    Texturas/*.jpg, Documentacion/validacion.json, Documentacion/log_generacion.txt
Requiere la carpeta Referencias/ (planos y fotos) junto a Scripts/.
"""
import bpy, sys, os, time, json, math, traceback

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
for k in list(sys.modules):
    if k == 'cp' or k.startswith('cp.'):
        del sys.modules[k]

from cp import params as P
from cp import geo, materiales, casco, defensas, superestructura, equipos, propulsion, detalles, rotulos
from cp import organizar, vistas

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []


def arg(name, default=None):
    if name in argv:
        i = argv.index(name)
        return argv[i + 1] if i + 1 < len(argv) else True
    return default


BASE = os.path.abspath(arg('--salida', os.path.dirname(HERE)))
REF = os.path.join(BASE, 'Referencias')
D_BL = os.path.join(BASE, 'Blender')
D_EX = os.path.join(BASE, 'Export')
D_TX = os.path.join(BASE, 'Texturas')
D_DOC = os.path.join(BASE, 'Documentacion')
for d in (D_BL, D_EX, D_TX, D_DOC):
    os.makedirs(d, exist_ok=True)
LOG = open(os.path.join(D_DOC, 'log_generacion.txt'), 'w', encoding='utf-8')
T0 = time.time()


def log(*a):
    s = ' '.join(str(x) for x in a)
    line = f'[{time.time() - T0:7.1f}s] {s}'
    print(line)
    LOG.write(line + '\n')
    LOG.flush()


def fail(msg):
    log('ERROR CRÍTICO:', msg)
    LOG.close()
    sys.exit(1)


VALID = {'blender_version': bpy.app.version_string, 'fecha': time.strftime('%Y-%m-%d %H:%M:%S')}

# =============================================================================================
# FASE 1 - Inventario de referencias, calibración y orientación
# =============================================================================================
log('Blender', bpy.app.version_string, '| salida:', BASE)
requeridas = [
    os.path.join(REF, '01_Referencias', 'Oficial_ACP', 'Remolcadores-CerroPando.pdf'),
    os.path.join(REF, '01_Referencias', 'Oficial_ACP', 'Plano_lateral_oficial_ACP.png'),
    os.path.join(REF, '01_Referencias', 'Oficial_ACP', 'Foto_oficial_ACP.jpeg'),
]
opcionales = [
    os.path.join(REF, 'Complementarias_gemelo_Cerro_Jefe', 'Plano_lateral_Cerro_Jefe_ACP.png'),
] + [os.path.join(REF, '01_Referencias', 'Fotografias', f) for f in (
    '01_Tres_cuartos_desde_arriba_MarineTraffic.png', '02_Lateral_y_cubierta_VesselFinder.png',
    '03_Operacion_en_esclusas.png', '04_Perfil_lateral_en_navegacion.png')]
falt = [p for p in requeridas if not os.path.exists(p)]
if falt:
    fail('faltan referencias obligatorias: ' + '; '.join(falt))
for p in opcionales:
    log('referencia', 'OK ' if os.path.exists(p) else 'AUSENTE', os.path.relpath(p, BASE))
log('Calibración plano CP:', P.CALIBRACION['CP'], '| plano gemelo CJ:', P.CALIBRACION['CJ'])

bpy.ops.wm.read_factory_settings(use_empty=True)
try:
    bpy.context.preferences.filepaths.save_version = 0      # sin copias .blend1
except Exception:
    pass
sc = bpy.context.scene
sc.unit_settings.system = 'METRIC'
sc.unit_settings.scale_length = 1.0
staging = bpy.data.collections.new('_construccion')
sc.collection.children.link(staging)

try:
    # =========================================================================================
    # FASE 2-3 - Casco, defensas, superestructura, equipos
    # =========================================================================================
    M = materiales.crear(D_TX)
    log('materiales:', len(M), '| texturas en', os.path.relpath(D_TX, BASE))
    cas, cal_log = defensas.calibrar(casco.Casco)
    for it in cal_log:
        log('calibración it%d: X_POPA %.4f X_PROA %.4f B_MAX %.4f -> envolvente x[%.4f, %.4f] |y| %.4f' % it)
    # corrección final medida sobre la malla real de las defensas (teselado y cinchas)
    for paso in range(2):
        tmp = bpy.data.collections.new('_tmp_cal')
        sc.collection.children.link(tmp)
        fobs = defensas.build(cas, M, tmp)
        mn, mx = organizar.bbox(fobs)
        dxp, dxf = -P.ESLORA / 2 - mn.x, P.ESLORA / 2 - mx.x
        dy = P.MANGA / 2 - max(mx.y, -mn.y)
        for o in fobs:
            me = o.data
            bpy.data.objects.remove(o)
            bpy.data.meshes.remove(me)
        bpy.data.collections.remove(tmp)
        log('corrección sobre malla %d: dx_popa %+.4f dx_proa %+.4f dy %+.4f' % (paso, dxp, dxf, dy))
        if max(abs(dxp), abs(dxf), abs(dy)) < 0.001:
            break
        cas = casco.Casco(cas.xp + dxp, cas.xf + dxf, cas.B0 + dy)
    VALID['calibracion_casco'] = {'X_POPA': cas.xp, 'X_PROA': cas.xf, 'B_MAX': cas.B0}
    objs = []
    objs.append(casco.build_hull(cas, M, staging))
    objs.extend(casco.build_bulwark_and_deck(cas, M, staging))
    objs.append(casco.build_skeg(M, staging))
    objs.append(casco.build_bilge_keels(cas, M, staging))
    objs.append(casco.build_skid(M, staging))
    log('casco OK')
    objs.extend(defensas.build(cas, M, staging))
    log('defensas OK')
    caseta, roof_top = superestructura.build_caseta(M, staging)
    objs.append(caseta)
    objs.append(superestructura.build_casings(M, staging))
    objs.append(superestructura.build_pedestal(M, staging))
    puente, vidrios, _ = superestructura.build_puente(M, staging)
    objs.extend([puente, vidrios])
    objs.append(superestructura.build_interior(M, staging))
    log('superestructura y puente OK')
    objs.extend(equipos.build_chimeneas(M, staging))
    objs.extend(equipos.build_chigres(cas, M, staging))
    objs.extend(equipos.build_cubierta_equipos(cas, M, staging))
    objs.extend(propulsion.build(M, staging))
    log('chimeneas, equipos y propulsión OK')
    objs.append(detalles.build_barandillas(cas, M, staging, roof_top))
    mast, radar = detalles.build_mastil_y_techo(M, staging)
    objs.extend([mast, radar])
    objs.append(detalles.build_contraincendios_y_salvamento(cas, M, staging))
    objs.append(detalles.build_detalles_caseta(cas, M, staging))
    rot, placas = rotulos.build(cas, M, staging)
    objs.extend([rot, placas])
    log('detalles y rótulos OK')
    objs = [o for o in objs if o is not None]
    # incluir hijos creados dentro de los módulos (pivotes, hélices...)
    for o in list(staging.objects):
        if o not in objs:
            objs.append(o)

    # =========================================================================================
    # FASE 4 - Organización, raíz, pivotes, propiedades
    # =========================================================================================
    top, C = organizar.crear_colecciones()
    organizar.asignar(objs, C, staging)
    bpy.data.collections.remove(staging)
    root = organizar.crear_raiz(C, objs)
    root['calibracion_X_POPA'] = cas.xp
    root['calibracion_X_PROA'] = cas.xf
    root['calibracion_B_MAX'] = cas.B0
    refs = organizar.referencias(C, REF)
    log('referencias en 00_REFERENCIAS:', len(refs))
    organizar.animacion_demo(root)
    bpy.context.view_layer.update()

    # =========================================================================================
    # FASE 5 - Validación geométrica
    # =========================================================================================
    asset = [o for o in objs]
    meshes = [o for o in asset if o.type == 'MESH']
    defs = [o for o in meshes if o.name.startswith('Defensa_')]
    mn, mx = organizar.bbox(defs)
    hull_mn, hull_mx = organizar.bbox([o for o in meshes if o.name in ('Casco_Forro', 'Amurada', 'Regala')])
    all_mn, all_mx = organizar.bbox(meshes)
    VALID['eslora_sobre_defensas_m'] = round(mx.x - mn.x, 4)
    VALID['manga_sobre_defensas_m'] = round(mx.y - mn.y, 4)
    VALID['eslora_casco_desnudo_m'] = round(hull_mx.x - hull_mn.x, 4)
    VALID['manga_casco_desnudo_m'] = round(hull_mx.y - hull_mn.y, 4)
    VALID['calado_maximo_m (flotación a canto bajo de skeg/patín)'] = round(-all_mn.z, 4)
    VALID['puntal_m (línea base a cubierta en costado, x=0)'] = round(cas.z_deck(0.0) - P.Z_BASE, 4)
    VALID['altura_total_sobre_flotacion_m'] = round(all_mx.z, 3)
    VALID['bbox_total'] = [list(map(lambda v: round(v, 3), all_mn)), list(map(lambda v: round(v, 3), all_mx))]
    integ = organizar.integridad(meshes)
    VALID['triangulos_maestro'] = sum(v['tris'] for v in integ.values())
    VALID['objetos_malla'] = len(meshes)
    VALID['integridad'] = integ
    log('Eslora sobre defensas %.4f m | manga %.4f m | casco desnudo %.3f x %.3f m' %
        (VALID['eslora_sobre_defensas_m'], VALID['manga_sobre_defensas_m'],
         VALID['eslora_casco_desnudo_m'], VALID['manga_casco_desnudo_m']))
    log('Calado (flotación -> canto bajo) %.4f m | puntal %.4f m | altura total %.2f m | tris %d' %
        (-all_mn.z, VALID['puntal_m (línea base a cubierta en costado, x=0)'], all_mx.z,
         VALID['triangulos_maestro']))

    # =========================================================================================
    # Presentación (cámaras, luz, fondo) - colección 90_PRESENTACION, no se exporta
    # =========================================================================================
    pres = C['90_PRESENTACION']
    for nombre in vistas.VISTAS:
        cam = bpy.data.objects.new('CAM_' + nombre, bpy.data.cameras.new('CAM_' + nombre))
        pres.objects.link(cam)
        vistas.aplicar(cam, nombre)
    sun = bpy.data.objects.new('Sol_Estudio', bpy.data.lights.new('Sol_Estudio', 'SUN'))
    sun.data.energy = 3.5
    sun.rotation_euler = (math.radians(40), 0, math.radians(-35))
    pres.objects.link(sun)
    sc.camera = bpy.data.objects['CAM_tres_cuartos_proa']
    world = bpy.data.worlds.new('Estudio_Neutro')
    world.use_nodes = True
    world.node_tree.nodes['Background'].inputs['Color'].default_value = (0.42, 0.44, 0.46, 1)
    world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.8
    sc.world = world

    # =========================================================================================
    # Guardar maestro y exportar
    # =========================================================================================
    export_objs = [o for o in asset] + [root]
    p_glb = os.path.join(D_EX, 'Cerro_Pando.glb')
    p_fbx = os.path.join(D_EX, 'Cerro_Pando.fbx')
    VALID['export_glb'] = organizar.export_glb(p_glb, export_objs)
    VALID['export_fbx'] = organizar.export_fbx(p_fbx, export_objs)
    log('GLB', VALID['export_glb'], '| FBX', VALID['export_fbx'])
    p_master = os.path.join(D_BL, 'Cerro_Pando_Master.blend')
    for fo in list(bpy.data.fonts):          # los rótulos ya son malla: no se guardan tipografías del sistema
        bpy.data.fonts.remove(fo)
    try:
        bpy.ops.file.pack_all()
    except Exception as e:
        log('aviso pack_all:', e)
    bpy.ops.wm.save_as_mainfile(filepath=p_master, compress=True, relative_remap=True)
    try:
        bpy.ops.file.make_paths_relative()
        bpy.ops.wm.save_mainfile(compress=True)
    except Exception as e:
        log('aviso rutas relativas:', e)
    log('guardado', os.path.relpath(p_master, BASE))

    # =========================================================================================
    # LODs y colisión -> Cerro_Pando_Optimizado.blend
    # =========================================================================================
    if not arg('--sin-lod'):
        top_opt = bpy.data.collections.new('CERRO_PANDO_OPTIMIZADO')
        sc.collection.children.link(top_opt)
        VALID['lods'] = {}
        for nivel, objetivo in ((0, 150000), (1, 45000), (2, 14000)):
            coll, r2, nt = organizar.crear_lod(asset, root, nivel, objetivo, top_opt)
            VALID['lods'][f'LOD{nivel}'] = nt
            ok = organizar.export_glb(os.path.join(D_EX, f'Cerro_Pando_LOD{nivel}.glb'), list(coll.objects))
            log(f'LOD{nivel}: {nt} triángulos, GLB {ok}')
        by_name = {o.name: o for o in asset}
        ccol, cr, cobjs = organizar.crear_colision(by_name, top_opt, M['colision'])
        VALID['colision'] = {o.name: organizar.tris(o) for o in cobjs}
        organizar.export_glb(os.path.join(D_EX, 'Cerro_Pando_Colision.glb'), [cr] + cobjs)
        log('colisión:', len(cobjs), 'cascos convexos')
        # optimizado: quitar maestro y referencias
        bpy.data.collections.remove(bpy.data.collections['CERRO_PANDO'])
        for o in list(bpy.data.objects):
            if o.users == 0 or not o.users_collection:
                bpy.data.objects.remove(o)
        bpy.ops.outliner.orphans_purge(do_recursive=True) if hasattr(bpy.ops.outliner, 'orphans_purge') else None
        p_opt = os.path.join(D_BL, 'Cerro_Pando_Optimizado.blend')
        bpy.ops.wm.save_as_mainfile(filepath=p_opt, compress=True, relative_remap=True)
        log('guardado', os.path.relpath(p_opt, BASE))

    # =========================================================================================
    # Pruebas de reapertura y reimportación
    # =========================================================================================
    pruebas = {}
    bpy.ops.wm.open_mainfile(filepath=p_master)
    imgs = [i for i in bpy.data.images if i.source == 'FILE']
    pruebas['master_abre'] = True
    pruebas['master_imagenes_sin_datos'] = [i.name for i in imgs if not (i.packed_file or os.path.exists(
        bpy.path.abspath(i.filepath)))]
    pruebas['master_objetos'] = len(bpy.data.objects)
    pruebas['master_rutas_absolutas'] = [i.filepath for i in bpy.data.images
                                         if i.filepath and not i.filepath.startswith('//')]
    pruebas['master_tipografias_guardadas'] = len(bpy.data.fonts)
    for fmt, path in (('GLB', p_glb), ('FBX', p_fbx)):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        if fmt == 'GLB':
            bpy.ops.import_scene.gltf(filepath=path)
        else:
            bpy.ops.import_scene.fbx(filepath=path)
        ms = [o for o in bpy.context.scene.objects if o.type == 'MESH']
        dmn, dmx = organizar.bbox([o for o in ms if o.name.startswith('Defensa_')])
        amn, amx = organizar.bbox(ms)
        mats = set(m.name for o in ms for m in o.data.materials if m)
        texs = set(n.image.name for m in bpy.data.materials if m.node_tree for n in m.node_tree.nodes
                   if n.type == 'TEX_IMAGE' and n.image)
        bow = None
        try:
            cab = [o for o in ms if o.name.startswith('Cabestrante')][0]
            bmn, bmx = organizar.bbox([cab])
            bow = 'proa en +X' if bmn.x > 5 else 'ORIENTACIÓN INCORRECTA'
        except Exception:
            pass
        pruebas[fmt] = {'mallas': len(ms), 'materiales': len(mats), 'texturas': len(texs),
                        'eslora_defensas': round(dmx.x - dmn.x, 3), 'manga_defensas': round(dmx.y - dmn.y, 3),
                        'z_min': round(amn.z, 3), 'z_max': round(amx.z, 3), 'orientacion': bow}
        log(fmt, 'reimportado:', pruebas[fmt])
    VALID['pruebas'] = pruebas
except SystemExit:
    raise
except Exception:
    log(traceback.format_exc())
    with open(os.path.join(D_DOC, 'validacion.json'), 'w', encoding='utf-8') as f:
        json.dump(VALID, f, ensure_ascii=False, indent=1, default=str)
    LOG.close()
    sys.exit(2)

with open(os.path.join(D_DOC, 'validacion.json'), 'w', encoding='utf-8') as f:
    json.dump(VALID, f, ensure_ascii=False, indent=1, default=str)
log('FIN OK')
LOG.close()
