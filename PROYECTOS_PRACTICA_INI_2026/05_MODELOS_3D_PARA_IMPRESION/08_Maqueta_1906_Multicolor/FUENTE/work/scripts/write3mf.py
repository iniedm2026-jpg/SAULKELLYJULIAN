# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)
# Escritor/lector de proyectos 3MF de Bambu Studio con pintura multicolor (atributo paint_color).
# La geometria se escribe con los vertices float32 originales del STL, sin modificar; la colocacion va en la transformacion del build.
import zipfile, json, re
import numpy as np
from settings4 import make_settings


def f9(x):
    return '%.9g' % x


def mesh_xml(V, F, paint):
    vs = '\n'.join('     <vertex x="%s" y="%s" z="%s"/>' % (f9(a), f9(b), f9(c)) for a, b, c in V)
    ts = []
    for (a, b, c), p in zip(F, paint):
        ts.append('     <triangle v1="%d" v2="%d" v3="%d"%s/>' % (a, b, c, (' paint_color="%s"' % p) if p else ''))
    return ('   <mesh>\n    <vertices>\n' + vs + '\n    </vertices>\n    <triangles>\n' + '\n'.join(ts)
            + '\n    </triangles>\n   </mesh>\n')


def tr12(M):
    """4x4 -> transform de 3MF (12 numeros: columnas de la parte lineal y traslacion)."""
    return ' '.join(f9(x) for x in [M[0, 0], M[1, 0], M[2, 0], M[0, 1], M[1, 1], M[2, 1],
                                    M[0, 2], M[1, 2], M[2, 2], M[0, 3], M[1, 3], M[2, 3]])


def parse_tr12(s):
    a = [float(t) for t in s.split()]
    M = np.eye(4)
    M[:3, 0] = a[0:3]; M[:3, 1] = a[3:6]; M[:3, 2] = a[6:9]; M[:3, 3] = a[9:12]
    return M


def write_project(path, objects, app_version='02.08.02.61', settings_overrides=None, thumbnail_png=None, title='', ranges=None, range_id_mode='cid'):
    """objects: lista de dict(name, V float32 (n,3), F (m,3), paint list[str], M 4x4 transform de colocacion)."""
    res, build, ms, inst, asm = [], [], [], [], []
    oid = 1
    for k, o in enumerate(objects):
        mid, cid = oid, oid + 1
        oid += 2
        res.append('  <object id="%d" type="model">\n%s  </object>\n' % (mid, mesh_xml(o['V'], o['F'], o['paint'])))
        res.append('  <object id="%d" type="model">\n   <components>\n    <component objectid="%d" '
                   'transform="1 0 0 0 1 0 0 0 1 0 0 0"/>\n   </components>\n  </object>\n' % (cid, mid))
        build.append('  <item objectid="%d" transform="%s" printable="1"/>' % (cid, tr12(o['M'])))
        nf = len(o['F'])
        ms.append(
            '  <object id="%d">\n'
            '    <metadata key="name" value="%s"/>\n'
            '    <metadata key="extruder" value="1"/>\n'
            '    <metadata face_count="%d"/>\n'
            '    <part id="%d" subtype="normal_part">\n'
            '      <metadata key="name" value="%s"/>\n'
            '      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>\n'
            '      <metadata key="source_file" value="%s.stl"/>\n'
            '      <metadata key="source_object_id" value="%d"/>\n'
            '      <metadata key="source_volume_id" value="0"/>\n'
            '      <metadata key="source_offset_x" value="0"/>\n'
            '      <metadata key="source_offset_y" value="0"/>\n'
            '      <metadata key="source_offset_z" value="0"/>\n'
            '      <mesh_stat face_count="%d" edges_fixed="0" degenerate_facets="0" facets_removed="0" '
            'facets_reversed="0" backwards_edges="0"/>\n'
            '    </part>\n'
            '  </object>' % (cid, o['name'], nf, mid, o['name'], o['name'], k, nf))
        inst.append('    <model_instance>\n      <metadata key="object_id" value="%d"/>\n'
                    '      <metadata key="instance_id" value="0"/>\n      <metadata key="identify_id" value="%d"/>\n'
                    '    </model_instance>' % (cid, 100 + k))
        asm.append('   <assemble_item object_id="%d" instance_id="0" transform="%s" offset="0 0 0" />'
                   % (cid, tr12(o.get('A', o['M']))))
    model = ('<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" '
             'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" '
             'xmlns:BambuStudio="http://schemas.bambulab.com/package/2021">\n'
             ' <metadata name="Application">BambuStudio-%s</metadata>\n'
             ' <metadata name="BambuStudio:3mfVersion">1</metadata>\n'
             ' <metadata name="Title">%s</metadata>\n'
             ' <metadata name="Description">Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2). '
             'Geometria original sin modificar; colores por pintura (paint_color).</metadata>\n'
             ' <resources>\n' % (app_version, title)
             + ''.join(res) + ' </resources>\n <build>\n' + '\n'.join(build) + '\n </build>\n</model>\n')
    cfg = ('<?xml version="1.0" encoding="UTF-8"?>\n<config>\n' + '\n'.join(ms)
           + '\n  <plate>\n    <metadata key="plater_id" value="1"/>\n    <metadata key="plater_name" value=""/>\n'
           '    <metadata key="locked" value="false"/>\n'
           + ('    <metadata key="thumbnail_file" value="Metadata/plate_1.png"/>\n' if thumbnail_png else '')
           + '\n'.join(inst) + '\n  </plate>\n  <assemble>\n' + '\n'.join(asm) + '\n  </assemble>\n</config>\n')
    rels = ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
            ' <Relationship Target="/3D/3dmodel.model" Id="rel-1" '
            'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n'
            + (' <Relationship Target="/Metadata/plate_1.png" Id="rel-2" '
               'Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/thumbnail"/>\n'
               if thumbnail_png else '')
            + '</Relationships>\n')
    ct = ('<?xml version="1.0" encoding="UTF-8"?>\n'
          '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">\n'
          ' <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>\n'
          ' <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>\n'
          ' <Default Extension="png" ContentType="image/png"/>\n'
          ' <Default Extension="gcode" ContentType="text/x.gcode"/>\n</Types>\n')
    si = ('<?xml version="1.0" encoding="UTF-8"?>\n<config>\n  <header>\n'
          '    <header_item key="X-BBL-Client-Type" value="slicer"/>\n'
          '    <header_item key="X-BBL-Client-Version" value="%s"/>\n  </header>\n</config>\n' % app_version)
    lcr = None
    if ranges:
        NL = chr(10)
        parts = ['<?xml version="1.0" encoding="utf-8"?>' + NL + '<objects>' + NL]
        for k in range(len(objects)):
            oid_x = (2 * k + 2) if range_id_mode == 'cid' else (k + 1)
            parts.append(' <object id="%d">' % oid_x + NL)
            for rg in ranges:
                z0, z1, ext, lh = rg[:4]
                extra = rg[4] if len(rg) > 4 else {}
                parts.append('  <range min_z="%s" max_z="%s">' % (f9(z0), f9(z1)) + NL
                             + ('   <option opt_key="extruder">%d</option>' % ext + NL if ext else '')
                             + '   <option opt_key="layer_height">%s</option>' % f9(lh) + NL
                             + ''.join('   <option opt_key="%s">%s</option>' % (k, v) + NL for k, v in extra.items())
                             + '  </range>' + NL)
            parts.append(' </object>' + NL)
        parts.append('</objects>' + NL)
        lcr = ''.join(parts)
    st = make_settings(overrides=settings_overrides)
    st['version'] = app_version
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        z.writestr('[Content_Types].xml', ct)
        z.writestr('_rels/.rels', rels)
        z.writestr('3D/3dmodel.model', model)
        z.writestr('Metadata/model_settings.config', cfg)
        z.writestr('Metadata/project_settings.config', json.dumps(st, indent=4, ensure_ascii=False))
        z.writestr('Metadata/slice_info.config', si)
        if thumbnail_png:
            z.writestr('Metadata/plate_1.png', thumbnail_png)
        if lcr:
            z.writestr('Metadata/layer_config_ranges.xml', lcr)


def read_project(path):
    """Lee cualquier 3MF de Bambu (malla en linea o en 3D/Objects/*.model)."""
    z = zipfile.ZipFile(path)
    objs = []
    for name in z.namelist():
        if not name.endswith('.model'):
            continue
        x = z.read(name).decode('utf-8')
        for m in re.finditer(r'<object id="(\d+)"[^>]*>\s*<mesh>(.*?)</mesh>', x, re.S):
            body = m.group(2)
            V = np.array(re.findall(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"', body), dtype=np.float64)
            T = re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"([^/]*)/>', body)
            F = np.array([[int(a), int(b), int(c)] for a, b, c, _ in T])
            P = []
            for *_, rest in T:
                mm = re.search(r'paint_color="([0-9A-F]+)"', rest)
                P.append(mm.group(1) if mm else '')
            objs.append(dict(file=name, id=int(m.group(1)), V=V, F=F, paint=P))
    main = z.read('3D/3dmodel.model').decode('utf-8')
    items = [(int(a), parse_tr12(b)) for a, b in re.findall(r'<item objectid="(\d+)"[^>]*?transform="([^"]+)"', main)]
    comps = re.findall(r'<object id="(\d+)"[^>]*>\s*<components>\s*<component (?:p:path="([^"]+)" )?objectid="(\d+)"[^>]*transform="([^"]+)"', main)
    names = re.findall(r'<object id="(\d+)">\s*<metadata key="name" value="([^"]+)"', z.read('Metadata/model_settings.config').decode('utf-8'))
    return objs, items, comps, dict((int(a), b) for a, b in names), z
