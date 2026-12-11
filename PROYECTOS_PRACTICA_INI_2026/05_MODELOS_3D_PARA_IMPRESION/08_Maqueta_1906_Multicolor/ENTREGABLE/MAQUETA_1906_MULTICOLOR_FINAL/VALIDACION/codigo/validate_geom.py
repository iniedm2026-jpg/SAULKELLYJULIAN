# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)
# Validaciones geometricas y de color ejecutadas realmente sobre los archivos entregados.
import sys, os, json, re, zipfile, hashlib, glob, pickle
import numpy as np
sys.path.insert(0, 'scripts')
from stlio import read_stl
from write3mf import read_project, parse_tr12
from produce import names
from colormodel import RED_BANDS, Z0
from paint_codec import decode

R = {}
ZIP = '../MAQUETA 1906 READY FINAL.zip'
ns = names()

# A. inventario
exp = ['piece_c%d_r%d' % (c, r) for c in (1, 2, 3) for r in range(1, 11)]
zn = [os.path.basename(n)[:-4] for n in zipfile.ZipFile(ZIP).namelist() if n.lower().endswith('.stl')]
R['A_inventario'] = dict(en_zip=len(zn), unicos=len(set(zn)), faltan=sorted(set(exp) - set(zn)), sobran=sorted(set(zn) - set(exp)),
                         duplicados=sorted({n for n in zn if zn.count(n) > 1}), ok=sorted(zn) == sorted(exp))

# B. hashes STL: miembro del ZIP original vs copia entregada
os.makedirs('deliver3/STL_ORIGINALES', exist_ok=True)
zf = zipfile.ZipFile(ZIP)
rows = []
for n in zf.namelist():
    if not n.lower().endswith('.stl'): continue
    data = zf.read(n)
    dst = 'deliver3/STL_ORIGINALES/' + os.path.basename(n)
    if not os.path.exists(dst):
        open(dst, 'wb').write(data)
    h0 = hashlib.sha256(data).hexdigest(); h1 = hashlib.sha256(open(dst, 'rb').read()).hexdigest()
    rows.append(dict(pieza=os.path.basename(n)[:-4], sha256_zip=h0, sha256_entregado=h1, bytes=len(data), identico=h0 == h1))
R['B_hashes'] = dict(ok=all(r['identico'] for r in rows), n=len(rows))
json.dump(rows, open('cache/hashes.json', 'w'), indent=1)


# C. geometria 3MF vs STL
def tri_local(o):
    return o['V'][o['F']]


geo = []
for n in ns:
    raw = read_stl('deliver3/STL_ORIGINALES/%s.stl' % n)[2].astype(np.float64)   # (m,3,3) en orden del STL
    objs, items, comps, nm, z = read_project('deliver3/3MF_POR_PIEZA/%s.3mf' % n)
    o = objs[0]; t = tri_local(o).astype(np.float32).astype(np.float64)
    M = items[0][1]
    Lp = M[:3, :3]; sv = np.linalg.svd(Lp, compute_uv=False)
    same_faces = t.shape == raw.shape
    dev = float(np.abs(t - raw).max()) if same_faces else None
    bb_o = (raw.reshape(-1, 3).min(0), raw.reshape(-1, 3).max(0)); bb_n = (t.reshape(-1, 3).min(0), t.reshape(-1, 3).max(0))
    placed = (Lp @ t.reshape(-1, 3).T).T + M[:3, 3]
    back = np.linalg.solve(Lp, (placed - M[:3, 3]).T).T.reshape(t.shape)
    geo.append(dict(pieza=n, caras_stl=int(len(raw)), caras_3mf=int(len(t)), desviacion_max_vertices_mm=dev,
                    orden_y_orientacion_de_caras_identicos=bool(same_faces and dev == 0.0),
                    escala_valores_singulares=[round(float(s), 12) for s in sv], det=round(float(np.linalg.det(Lp)), 12),
                    sin_escala=bool(np.allclose(sv, 1, atol=1e-9) and np.linalg.det(Lp) > 0),
                    traslacion=[round(float(x), 4) for x in M[:3, 3]], rot_z_deg=round(float(np.degrees(np.arctan2(Lp[1, 0], Lp[0, 0]))), 3),
                    z_lift=round(float(M[2, 3]), 6), bbox_igual=bool(np.allclose(bb_o[0], bb_n[0], atol=0) and np.allclose(bb_o[1], bb_n[1], atol=0)),
                    dims_mm=[round(float(x), 3) for x in (bb_o[1] - bb_o[0])], zmin=float(bb_o[0][2]), base_z_valores=sorted({float(x) for x in raw.reshape(-1,3)[:,2] if x < -24.0}), zmax=round(float(bb_o[1][2]), 4),
                    ida_y_vuelta_transformacion_max_mm=float(np.abs(back - t).max()),
                    base_en_cama_mm=round(float(placed[:, 2].min()), 6)))
R['C_geometria'] = dict(ok=all(g['orden_y_orientacion_de_caras_identicos'] and g['sin_escala'] and g['bbox_igual'] for g in geo),
                        max_desv=max(g['desviacion_max_vertices_mm'] for g in geo),
                        max_ida_vuelta=max(g['ida_y_vuelta_transformacion_max_mm'] for g in geo),
                        z_lifts=sorted({g['z_lift'] for g in geo}), zmins=sorted({g['zmin'] for g in geo}))
json.dump(geo, open('cache/geo.json', 'w'), indent=1)

# C2. ensamblaje
objs, items, comps, nm, z = read_project('deliver3/ENSAMBLAJE/MAQUETA_1906_ENSAMBLADA.3mf')
asm = []
for (oid, M), o in zip(items, objs):
    n = nm[oid]
    raw = read_stl('deliver3/STL_ORIGINALES/%s.stl' % n)[2].astype(np.float64)
    t = tri_local(o).astype(np.float32).astype(np.float64)
    asm.append(dict(pieza=n, desv=float(np.abs(t - raw).max()), M_es_solo_Z=bool(np.allclose(M[:3, :3], np.eye(3)) and np.allclose(M[:2, 3], 0)),
                    z=float(M[2, 3])))
R['C2_ensamblaje'] = dict(objetos=len(asm), nombres_unicos=len({a['pieza'] for a in asm}), ok=all(a['desv'] == 0 and a['M_es_solo_Z'] for a in asm),
                          max_desv=max(a['desv'] for a in asm), z=sorted({a['z'] for a in asm}))

# E. franjas compartidas de capa completa (v2): mismos rangos de altura (filamento F2) en los 31 proyectos;
#    la pintura no lleva rojo; cada pieza llega solo hasta su altura real.
d = np.load('cache/leaves_all.npz'); tri = d['tri']; st = d['state']; pc = d['piece']
h = tri[:, :, 2] - Z0


def ranges_of(path):
    x = zipfile.ZipFile(path).read('Metadata/layer_config_ranges.xml').decode()
    out = {}
    for oid, body in re.findall(r'<object id="(\d+)">(.*?)</object>', x, re.S):
        out[int(oid)] = [(float(a), float(b), int(e)) for a, b, e in
                         re.findall(r'<range min_z="([^"]+)" max_z="([^"]+)">\s*<option opt_key="extruder">(\d+)</option>', body)]
    return out


expected = [(float(a), float(b), 2) for a, b in RED_BANDS]
ER = [(a + 0.1, b + 0.1) for a, b in RED_BANDS]     # zona efectiva de pintura roja (h): plano medio de la 1a capa .. plano medio de la siguiente a la franja
band_rows = []
hmin = h.min(1); hmax_l = h.max(1)
def settings_of(path):
    d = json.loads(zipfile.ZipFile(path).read('Metadata/project_settings.config').decode())
    return {k: d.get(k) for k in ('top_color_penetration_layers', 'bottom_color_penetration_layers', 'mmu_segmented_region_max_width', 'enable_prime_tower')}
for k, n in enumerate(ns):
    path = 'deliver3/3MF_POR_PIEZA/%s.3mf' % n
    rr = ranges_of(path)
    sel = pc == k
    hmax = float(h[sel].max())
    red = sel & (st == 2); loc = sel & ((st == 3) | (st == 4))
    in_er = np.zeros(len(st), bool); touch_er = np.zeros(len(st), bool)
    for a_, b_ in ER:
        in_er |= (hmin >= a_ + 0.02 - 1e-6) & (hmax_l <= b_ - 0.02 + 1e-6)     # margen EPS = 0,02 mm en ambos limites
        touch_er |= (hmax_l > a_ + 1e-6) & (hmin < b_ - 1e-6)
    reach = [(a_, b_) for a_, b_ in RED_BANDS if hmax > a_]
    band_rows.append(dict(pieza=n, h_max_mm=round(hmax, 3), rangos_3mf=rr.get(1), rangos_iguales_a_tabla=rr.get(1) == expected,
                          ajustes=settings_of(path), hojas_rojas=int(red.sum()), hojas_rojas_fuera_de_zona_segura=int((red & ~in_er).sum()),
                          hojas_locales=int(loc.sum()), hojas_locales_que_tocan_franja=int((loc & touch_er).sum()),
                          franjas_alcanzables=reach, franjas_truncadas_por_altura=[(a_, b_) for a_, b_ in reach if hmax < b_]))
ra = ranges_of('deliver3/ENSAMBLAJE/MAQUETA_1906_ENSAMBLADA.3mf')
R['E_franjas'] = dict(ok=all(b_['rangos_iguales_a_tabla'] and b_['hojas_rojas_fuera_de_zona_segura'] == 0 and b_['hojas_locales_que_tocan_franja'] == 0
                             and b_['ajustes']['top_color_penetration_layers'] == '1' and b_['ajustes']['bottom_color_penetration_layers'] == '1' for b_ in band_rows)
                      and len(ra) == 30 and all(v == expected for v in ra.values()),
                      tabla=RED_BANDS, espesor_mm=[round(b_ - a_, 6) for a_, b_ in RED_BANDS], ensamblaje_objetos_con_rangos=len(ra),
                      hojas_rojas_total=int(sum(b_['hojas_rojas'] for b_ in band_rows)), hojas_locales_total=int(sum(b_['hojas_locales'] for b_ in band_rows)),
                      modo='capa completa: rangos de altura F2 (laminado) + pintura roja visible en la zona segura [a+0,1; b+0,1) + penetracion de color 1')
json.dump(band_rows, open('cache/bands_per_piece.json', 'w'), indent=1)

# F. continuidad en uniones (vista superior 0.5 mm): pares de pixeles vecinos de piezas distintas
top = np.load('cache/top_0.50.npz'); ib = top['ib']; zb = top['zb']
pid = np.load('cache/top_pid_0.50.npy')
S = np.load('cache/top_state_0.50.npy').astype(int)
pairs = {}
for dy, dx in ((0, 1), (1, 0)):
    a = pid[:pid.shape[0] - dy, :pid.shape[1] - dx]; b = pid[dy:, dx:]
    sa = S[:S.shape[0] - dy, :S.shape[1] - dx]; sb = S[dy:, dx:]
    za = zb[:zb.shape[0] - dy, :zb.shape[1] - dx]; zz = zb[dy:, dx:]
    m = (a != b) & (a >= 0) & (b >= 0)
    for p, q, s1, s2, z1, z2 in zip(a[m], b[m], sa[m], sb[m], za[m], zz[m]):
        key = tuple(sorted((int(p), int(q))))
        e = pairs.setdefault(key, dict(n=0, iguales=0, local=0, local_iguales=0, dz=[]))
        e['n'] += 1; e['iguales'] += int(s1 == s2); e['dz'].append(abs(z1 - z2))
        if s1 != 1 or s2 != 1:
            e['local'] += 1; e['local_iguales'] += int(s1 == s2)
jrows = []
for (p, q), e in sorted(pairs.items()):
    if e['n'] < 20: continue
    dz = np.array(e['dz'])
    jrows.append(dict(union='%s | %s' % (ns[p].replace('piece_', ''), ns[q].replace('piece_', '')), muestras=e['n'],
                      color_igual=round(e['iguales'] / e['n'], 4), muestras_con_color_local=e['local'],
                      color_local_igual=round(e['local_iguales'] / e['local'], 4) if e['local'] else None,
                      salto_altura_p50_mm=round(float(np.median(dz)), 3), salto_altura_p95_mm=round(float(np.percentile(dz, 95)), 3)))
tot = sum(r['muestras'] for r in jrows); eq = sum(r['color_igual'] * r['muestras'] for r in jrows)
tl = sum(r['muestras_con_color_local'] for r in jrows); tle = sum((r['color_local_igual'] or 0) * r['muestras_con_color_local'] for r in jrows)
R['F_uniones'] = dict(uniones=len(jrows), muestras=tot, color_igual=round(eq / tot, 4), muestras_color_local=tl,
                      color_local_igual=round(tle / tl, 4) if tl else None)
json.dump(jrows, open('cache/joints.json', 'w'), indent=1)
json.dump(R, open('cache/validate_geom.json', 'w'), indent=1, default=float)
print(json.dumps(R, indent=1, default=float))
