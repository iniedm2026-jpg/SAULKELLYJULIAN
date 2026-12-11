# Dibuja en PDF la hoja de un .idw a partir del volcado JSON de fc_idw_dump.py.
# Segmento DL: marco, cuadro de rotulo, geometria de vistas (coordenadas de modelo) y rayados.
# Segmento SM: anotaciones (cotas, notas, ejes) en coordenadas de hoja; nodos 8A6D1381 = vistas.
# Unidades internas: cm de hoja; origen abajo a la izquierda.
import json, sys, math, os, re, collections
import fitz

FONTS_DIR = os.path.join(os.environ.get('WINDIR', r'C:\Windows'), 'Fonts')
FONT_FILES = {
    ('arial', False): 'arial.ttf', ('arial', True): 'arialbd.ttf',
    ('tahoma', False): 'tahoma.ttf', ('tahoma', True): 'tahomabd.ttf',
    ('times new roman', False): 'times.ttf', ('times new roman', True): 'timesbd.ttf',
}
# AIGDT (simbolos GD&T) trae solo tabla de simbolos; se usa una copia con tabla Unicode
AIGDT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts', 'AIGDT_unicode.ttf')
CAP = 0.716          # altura de mayusculas / em (la altura de Inventor es de mayusculas)
PT = 72 / 2.54       # puntos por cm
I4 = [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]
PRIMS = {'A79EACC7', 'A79EACCB', 'A79EACD2', 'A79EACCC', 'A79EACCD', 'A79EACD5',
         'AFD5CEEB', '87E26131', 'D3A55701', 'D3A55702'}


def matmul(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(4)) for j in range(4)] for i in range(4)]


def xf(m, p):
    x, y, z = p[0], p[1], (p[2] if len(p) > 2 else 0.0)
    w = m[3][0] * x + m[3][1] * y + m[3][2] * z + m[3][3]
    return ((m[0][0] * x + m[0][1] * y + m[0][2] * z + m[0][3]) / w,
            (m[1][0] * x + m[1][1] * y + m[1][2] * z + m[1][3]) / w)


def xf_dir(m, v):
    return (m[0][0] * v[0] + m[0][1] * v[1] + m[0][2] * v[2],
            m[1][0] * v[0] + m[1][1] * v[1] + m[1][2] * v[2])


def scale_of(m):
    return math.sqrt(abs(m[0][0] * m[1][1] - m[0][1] * m[1][0])) / (m[3][3] or 1)


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def norm(a):
    l = math.sqrt(sum(c * c for c in a)) or 1.0
    return tuple(c / l for c in a)


def perp(n):
    n = norm(n)
    t = (1.0, 0.0, 0.0) if abs(n[0]) < 0.9 else (0.0, 1.0, 0.0)
    return norm(cross(n, t))


def sweep(a0, a1):
    return max(8, min(720, int(abs(a1 - a0) / (math.pi / 90)) + 1))


def conic_pts(c, u, v, r1, r2, a0, a1):
    n = sweep(a0, a1)
    return [tuple(c[j] + r1 * math.cos(a0 + (a1 - a0) * k / n) * u[j] + r2 * math.sin(a0 + (a1 - a0) * k / n) * v[j]
                  for j in range(3)) for k in range(n + 1)]


def bspline_pts(knots, ctrl, deg, weights=None, n=120):
    dim = len(ctrl[0])
    w = weights if weights and len(weights) == len(ctrl) else [1.0] * len(ctrl)
    lo, hi = knots[deg], knots[len(knots) - deg - 1]
    out = []
    for s in range(n + 1):
        t = lo + (hi - lo) * s / n
        k = deg
        while k < len(ctrl) - 1 and t >= knots[k + 1]:
            k += 1
        d = [[ctrl[j][c] * w[j] for c in range(dim)] + [w[j]] for j in range(k - deg, k + 1)]
        for r in range(1, deg + 1):
            for j in range(deg, r - 1, -1):
                i = j + k - deg
                den = knots[i + deg - r + 1] - knots[i]
                a = 0.0 if den == 0 else (t - knots[i]) / den
                d[j] = [(1 - a) * d[j - 1][c] + a * d[j][c] for c in range(dim + 1)]
        out.append(tuple(d[deg][c] / (d[deg][dim] or 1) for c in range(dim)))
    return out


def inside(pt, poly):
    x, y = pt
    c = False
    j = len(poly) - 1
    for i in range(len(poly)):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / ((yj - yi) or 1e-300) + xi:
            c = not c
        j = i
    return c


def clip_polyline(pts, poly):
    """Devuelve los tramos de la polilinea que quedan dentro del poligono."""
    out, cur = [], []
    n = len(poly)
    for a, b in zip(pts, pts[1:]):
        ts = [0.0, 1.0]
        dx, dy = b[0] - a[0], b[1] - a[1]
        for i in range(n):
            p, q = poly[i], poly[(i + 1) % n]
            ex, ey = q[0] - p[0], q[1] - p[1]
            den = dx * ey - dy * ex
            if abs(den) < 1e-15:
                continue
            t = ((p[0] - a[0]) * ey - (p[1] - a[1]) * ex) / den
            u = ((p[0] - a[0]) * dy - (p[1] - a[1]) * dx) / den
            if 0 < t < 1 and 0 <= u <= 1:
                ts.append(t)
        ts.sort()
        for t0, t1 in zip(ts, ts[1:]):
            if t1 - t0 < 1e-12:
                continue
            tm = (t0 + t1) / 2
            p0 = (a[0] + dx * t0, a[1] + dy * t0)
            p1 = (a[0] + dx * t1, a[1] + dy * t1)
            if inside((a[0] + dx * tm, a[1] + dy * tm), poly):
                if cur and math.dist(cur[-1], p0) < 1e-9:
                    cur.append(p1)
                else:
                    if len(cur) > 1:
                        out.append(cur)
                    cur = [p0, p1]
            elif len(cur) > 1:
                out.append(cur)
                cur = []
            else:
                cur = []
    if len(cur) > 1:
        out.append(cur)
    return out


class Hoja:
    def __init__(self, d):
        self.d = d
        sh = sorted(k[:-len('DLSegment')] for k in d if k.startswith('DLSheet') and k.endswith('DLSegment'))
        self.sheet = sh[0]
        self.dl = {int(k): v for k, v in d[self.sheet + 'DLSegment'].items()}
        self.sm = {int(k): v for k, v in d.get(self.sheet + 'SMSegment', {}).items()}
        self.fonts = {}
        for n in d.get('DlDirectorySegment', {}).values():
            for f in n['p'].get('lst0', []) if isinstance(n['p'].get('lst0'), list) else []:
                if isinstance(f, list) and len(f) >= 6 and isinstance(f[5], str):
                    self.fonts[f[0]] = {'weight': f[2], 'h': f[3], 'wf': f[4] or 1.0, 'name': f[5]}
        self.ops = []        # (tipo, datos, estilo)
        self.avisos = []

    # ---------- estilos ----------
    def style_of(self, nodes, ref):
        st = {}
        if not isinstance(ref, dict) or ref.get('ref') not in nodes:
            return st
        for a in nodes[ref['ref']]['p'].get('lst0', []) or []:
            a = nodes.get(a['ref']) if isinstance(a, dict) else None
            if not a:
                continue
            p = a['p']
            if a['t'] == 'B32BF6AC':
                f0 = p.get('f0')
                if isinstance(f0, (int, float)) and 0 < f0 < 0.5:
                    st['w'] = f0
                dash = [abs(x) for x in p.get('a1') or [] if isinstance(x, (int, float))]
                if dash and any(dash):
                    st['dash'] = dash
            elif a['t'] == '48EB8608':
                for k, v in p.items():
                    if k.endswith('c0') and isinstance(v, str):
                        st['color'] = v
        return st

    # ---------- arbol DL ----------
    def dl_tree(self):
        kids = collections.defaultdict(list)
        for i, n in self.dl.items():
            par = n['p'].get('parent')
            if isinstance(par, dict) and par.get('ref') is not None:
                kids[par['ref']].append(i)
        for v in kids.values():
            v.sort()
        roots = sorted(i for i, n in self.dl.items()
                       if n['t'] == 'A79EACCF' and not (isinstance(n['p'].get('parent'), dict) and n['p']['parent'].get('ref') is not None))
        return kids, roots

    def sm_views(self):
        root = next((i for i, n in self.sm.items() if n['t'] == 'F4A2F948'), None)
        if root is None:
            return []
        out = []
        for r in self.sm[root]['p'].get('objects', []):
            n = self.sm.get(r['ref']) if isinstance(r, dict) else None
            if n and n['t'] == '8A6D1381' and 'transformation' in n['p']:
                out.append((r['ref'], n['p'].get('txt_0'), n['p']['transformation']['mat']))
        return out

    def local_bbox(self, kids, i, m=I4, acc=None):
        acc = acc if acc is not None else []
        n = self.dl[i]
        tr = n['p'].get('transformation')
        if isinstance(tr, dict):
            m = matmul(m, tr['mat'])
        p = n['p']
        if n['t'] == 'A79EACC7':
            acc += [xf(m, p['a1']), xf(m, p['a2'])]
        elif n['t'] == 'A79EACCB' and p.get('s32_0', 0) >= 0:
            acc += [xf(m, q) for q in p.get('lst0', [])]
        for k in kids.get(i, []):
            self.local_bbox(kids, k, m, acc)
        return acc

    def build_dl(self):
        kids, roots = self.dl_tree()
        views = self.sm_views()
        vi = 0
        cur = None          # (matriz SM, bbox del borde de vista)
        self.sheet_size = None
        for r in roots:
            n = self.dl[r]
            ch = kids.get(r, [])
            for k in ch:
                if self.dl[k]['t'] == 'A79EACCB' and self.dl[k]['p'].get('s32_0') == -2:
                    pts = self.dl[k]['p']['lst0']
                    self.sheet_size = (max(q[0] for q in pts), max(q[1] for q in pts))
            own_t = 'transformation' in n['p']
            label = any(self.dl[k]['t'] == 'A79EACCF' and self.dl[k]['p'].get('s32_0') == -555 for k in ch)
            bnd = [k for k in ch if self.dl[k]['t'] == 'A79EACCB' and self.dl[k]['p'].get('s32_0') == -1]
            m = I4
            cat = None
            clip = None
            if n['p'].get('s32_0') == -5 and own_t and cur is not None:
                # etiqueta de la vista guardada como raiz propia (coordenadas de la vista actual)
                k_s = scale_of(n['p']['transformation']['mat'])
                if abs(k_s * scale_of(cur[0]) - 1) > 1e-3:
                    self.avisos.append('escala de etiqueta DL %d no coincide con la vista' % r)
                m = cur[0]
            elif own_t or label:
                pass
            elif bnd:
                if vi < len(views):
                    vid, vname, vm = views[vi]
                    vi += 1
                    self.check_scale(kids, r, vm, vname)
                    pts = self.dl[bnd[0]]['p']['lst0']
                    bb = (min(q[0] for q in pts), min(q[1] for q in pts), max(q[0] for q in pts), max(q[1] for q in pts))
                    cur = (vm, bb, [xf(vm, q) for q in pts])
                    m = vm
                    cat = 'vista'
                    clip = cur[2]
                else:
                    self.avisos.append('vista DL %d sin vista SM' % r)
                    cur = None
                    continue
            elif cur is not None and ch:
                pts = self.local_bbox(kids, r)
                bb = cur[1]
                mx = 0.05 * max(bb[2] - bb[0], bb[3] - bb[1])
                if pts and all(bb[0] - mx <= x <= bb[2] + mx and bb[1] - mx <= y <= bb[3] + mx for x, y in pts):
                    m = cur[0]
                    clip = cur[2]
            if m is I4 and self.unplaced_label(kids, r):
                self.avisos.append('etiqueta sin posicion omitida (DL %d)' % r)
                continue
            base = {'src': 'DL%d' % r}
            if clip:
                base['clip'] = clip
            if cat:
                base['cat'] = cat
            self.walk_dl(kids, r, m, base)
        if vi != len(views):
            self.avisos.append('vistas SM sin geometria DL: %d de %d' % (len(views) - vi, len(views)))

    def unplaced_label(self, kids, r):
        # Plantilla de etiqueta oculta: raiz solo con textos, sin traslacion propia
        # y con posiciones locales junto al origen (luego escaladas por 1/escala de vista).
        tr = self.dl[r]['p'].get('transformation')
        if isinstance(tr, dict) and (abs(tr['mat'][0][3]) > 1e-6 or abs(tr['mat'][1][3]) > 1e-6):
            return False
        pos = []

        def walk(i):
            n = self.dl[i]
            if n['t'] == 'A79EACD5':
                pos.append(n['p'].get('a1') or [99, 99, 0])
            elif n['t'] in PRIMS:
                return False
            elif n['t'] == 'A79EACCF' and i != r and 'transformation' in n['p']:
                return False
            return all(walk(k) is not False for k in kids.get(i, []))

        if walk(r) is False or not pos:
            return False
        return all(abs(q[0]) < 5 and abs(q[1]) < 5 for q in pos)

    def check_scale(self, kids, r, vm, vname):
        s = scale_of(vm)
        for k in kids.get(r, []):
            p = self.dl[k]['p']
            if self.dl[k]['t'] == 'A79EACCF' and p.get('s32_0') == -5 and 'transformation' in p:
                k_s = scale_of(p['transformation']['mat'])
                if abs(k_s * s - 1) > 1e-3:
                    self.avisos.append('escala no coincide en vista %s (%.4g x %.4g)' % (vname, s, k_s))

    def walk_dl(self, kids, i, m, st):
        n = self.dl[i]
        p = n['p']
        tr = p.get('transformation')
        if isinstance(tr, dict):
            m = matmul(m, tr['mat'])
        st = dict(st, **self.style_of(self.dl, p.get('ref_0')))
        if n['t'] == 'A79EACCF' and p.get('s32_0') == -5:
            st.pop('cat', None)          # etiqueta de la vista (texto a escala de hoja)
            st.pop('clip', None)
        if n['t'] in PRIMS:
            self.prim(n['t'], self.norm_dl(n['t'], p), m, st)
        for k in kids.get(i, []):
            self.walk_dl(kids, k, m, st)

    @staticmethod
    def norm_dl(t, p):
        q = dict(p)
        if t in ('A79EACC7', 'A79EACD5'):
            q['a0'], q['a1'] = p.get('a1'), p.get('a2')
            if t == 'A79EACD5':
                q['font'] = p.get('u32_1')
        elif t == 'A79EACCD':
            a = p.get('a1') or []
            if len(a) >= 7:
                q['a0'], q['a1'], q['f'] = a[0:3], a[3:6], a[6]
        return q

    # ---------- arbol SM ----------
    def build_sm(self):
        root = next((i for i, n in self.sm.items() if n['t'] == 'F4A2F948'), None)
        if root is None:
            return
        seen = set()

        def walk(i, m, st, depth=0):
            if i in seen or i not in self.sm or depth > 60:
                return
            seen.add(i)
            n = self.sm[i]
            p = n['p']
            tr = p.get('transformation')
            if isinstance(tr, dict) and n['t'] != '8A6D1381':
                m = matmul(m, tr['mat'])
            st = dict(st, **self.style_of(self.sm, p.get('ref_0')))
            if depth == 1:
                st['src'] = 'SM%d:%s' % (i, n['t'])
            if n['t'] in PRIMS:
                q = dict(p)
                if n['t'] == 'A79EACD5':
                    q['font'] = p.get('u32_2')
                self.prim(n['t'], q, m, st)
                return
            for key in ('ref_1', 'lst0', 'objects'):
                v = p.get(key)
                for r in (v if isinstance(v, list) else [v]):
                    if isinstance(r, dict) and r.get('ref') is not None:
                        walk(r['ref'], m, st, depth + 1)

        walk(root, I4, {})

    def add(self, kind, data, st):
        poly = st.get('clip')
        if poly and kind == 'line':
            for part in clip_polyline(data, poly):
                self.ops.append((kind, part, st))
            return
        if poly and kind == 'fill' and not inside((sum(q[0] for q in data) / 3, sum(q[1] for q in data) / 3), poly):
            return
        if poly and kind == 'text' and not inside(data[0], poly):
            return
        self.ops.append((kind, data, st))

    # ---------- primitivas ----------
    def prim(self, t, p, m, st):
        try:
            if t == 'A79EACC7':
                self.add('line', [xf(m, p['a0']), xf(m, p['a1'])], st)
            elif t == '87E26131':
                dash = [abs(x) for x in p.get('a3') or []]
                self.add('line', [xf(m, p['a1']), xf(m, p['a2'])], dict(st, dash=dash or [0.3175, 0.15875], cat='oculta' if st.get('cat') else None))
            elif t == 'A79EACCB':
                if p.get('s32_0', 0) < 0:
                    return
                pts = [xf(m, q) for q in p.get('lst0', [])]
                if len(pts) > 1:
                    self.add('line', pts, st)
            elif t == 'A79EACD2':
                v = p.get('lst0') or []
                idx = p.get('indices') if isinstance(p.get('indices'), list) and p.get('indices') else p.get('lst1')
                if not idx and len(v) == 3:
                    idx = [0, 1, 2]
                for k in range(0, len(idx or []) - 2, 3):
                    tri = [xf(m, v[idx[k + j]]) for j in range(3)]
                    self.add('fill', tri, st)
            elif t == 'A79EACCC':
                a = p['a1']
                c, nrm, u, r, a0, a1 = a[0:3], a[3:6], norm(a[6:9]), a[9], a[10], a[11]
                v = norm(cross(nrm, u))
                self.add('line', [xf(m, q) for q in conic_pts(c, u, v, r, r, a0, a1)], st)
            elif t == 'A79EACCD':
                c, nrm, r = p['a0'], p['a1'], p['f']
                u = perp(nrm)
                v = norm(cross(nrm, u))
                self.add('line', [xf(m, q) for q in conic_pts(c, u, v, r, r, 0, 2 * math.pi)], st)
            elif t == 'AFD5CEEB':
                a = p['a1']
                c, r1, r2, u, nrm, a0, a1 = a[0:3], a[3], a[4], norm(a[5:8]), a[8:11], a[11], a[12]
                v = norm(cross(nrm, u))
                self.add('line', [xf(m, q) for q in conic_pts(c, u, v, r1, r2, a0, a1)], st)
            elif t in ('D3A55701', 'D3A55702'):
                ctrl = p.get('knots') or []
                kn = p.get('a4') or []
                deg = (p.get('a1') or [0, 0, 3])[2]
                if ctrl and kn and len(kn) == len(ctrl) + deg + 1:
                    pts = bspline_pts(kn, ctrl, deg, p.get('a6'))
                    self.add('line', [xf(m, q) for q in pts], st)
                elif ctrl:
                    self.add('line', [xf(m, q) for q in ctrl], st)
            elif t == 'A79EACD5':
                txt = p.get('txt_0') or ''
                if txt.strip():
                    pos = xf(m, p['a0'])
                    d = xf_dir(m, p['a1'] or (1, 0, 0))
                    sc = math.hypot(*d) or 1.0
                    self.add('text', (pos, math.atan2(d[1], d[0]), txt, p.get('font'), sc), st)
        except (KeyError, IndexError, TypeError, ValueError, ZeroDivisionError) as e:
            self.avisos.append('%s: %s' % (t, e))

    def build(self):
        self.build_dl()
        self.build_sm()
        return self


class Pdf:
    def __init__(self):
        self.doc = fitz.open()
        self.fontcache = {}

    def font(self, page, name, bold):
        fn = FONT_FILES.get((name.lower(), bold)) or FONT_FILES[('arial', bold)]
        path = AIGDT if name.lower() == 'aigdt' and os.path.exists(AIGDT) else os.path.join(FONTS_DIR, fn)
        if not os.path.exists(path):
            path = os.path.join(FONTS_DIR, FONT_FILES[('arial', bold)])
        alias = 'F' + os.path.splitext(os.path.basename(path))[0].replace('_', '')
        if alias not in self.fontcache:
            self.fontcache[alias] = fitz.Font(fontfile=path)
        return alias, path, self.fontcache[alias]

    def page(self, hoja, titulo=None):
        W, H = hoja.sheet_size or (27.94, 21.59)
        page = self.doc.new_page(width=W * PT, height=H * PT)
        P = lambda x, y: fitz.Point(x * PT, (H - y) * PT)
        # trazos: flujo de contenido PDF escrito directamente (coordenadas nativas, y hacia arriba)
        groups = collections.OrderedDict()
        for kind, data, st in hoja.ops:
            if kind == 'text':
                continue
            w = st.get('w', {'vista': 0.04, 'oculta': 0.025}.get(st.get('cat'), 0.018))
            dash = tuple(round(x * PT, 2) for x in st.get('dash', ()) if x > 0)
            groups.setdefault((kind, round(w, 4), dash), []).append(data)
        buf = ['q 1 J 1 j 0 0 0 RG 0 0 0 rg']
        f = lambda v: ('%.3f' % (v * PT)).rstrip('0').rstrip('.')
        for (kind, w, dash), items in groups.items():
            if kind == 'fill':
                buf.append('0 w [] 0 d')
            else:
                buf.append('%s w [%s] 0 d' % (('%.3f' % max(w * PT, 0.25)), ' '.join('%g' % x for x in dash)))
            for pts in items:
                path = '%s %s m ' % (f(pts[0][0]), f(pts[0][1])) + ' '.join('%s %s l' % (f(x), f(y)) for x, y in pts[1:])
                buf.append(path + (' h f' if kind == 'fill' else ' S'))
        buf.append('Q')
        xref = self.doc.get_new_xref()
        self.doc.update_object(xref, '<<>>')
        self.doc.update_stream(xref, '\n'.join(buf).encode('latin-1'))
        old = page.get_contents()
        self.doc.xref_set_key(page.xref, 'Contents', '[%s]' % ' '.join('%d 0 R' % x for x in old + [xref]))
        for kind, data, st in hoja.ops:
            if kind != 'text':
                continue
            pos, ang, txt, fidx, sc = data
            f = hoja.fonts.get(fidx) or {'h': 0.3048, 'weight': 400, 'wf': 1.0, 'name': 'Arial'}
            bold = (f['weight'] & 0xFFFF) >= 600
            alias, path, fo = self.font(page, f['name'], bold)
            size = f['h'] / CAP * PT * sc
            tw = fitz.TextWriter(page.rect)
            o = P(*pos)
            try:
                tw.append(o, txt, font=fo, fontsize=size)
            except Exception:
                tw.append(o, txt, font=self.font(page, 'arial', bold)[2], fontsize=size)
            mat = fitz.Matrix(f['wf'] or 1.0, 0, 0, 1, 0, 0) * fitz.Matrix(math.degrees(ang))
            tw.write_text(page, color=(0, 0, 0), morph=(o, mat))
        if titulo:
            self.doc.set_toc(self.doc.get_toc() + [[1, titulo, self.doc.page_count]])
        return page

    def fix_tounicode(self):
        # Arial comparte glifo entre espacio/no-break space y guion/guion blando; MuPDF elige
        # U+00A0 y U+00AD y el texto no se puede buscar. Se fuerza U+0020 y U+002D.
        rx = re.compile(rb'^(<[0-9A-Fa-f]{4}>)\s*<00(?:a0|A0)>$', re.M)
        rh = re.compile(rb'^(<[0-9A-Fa-f]{4}>)\s*<00(?:ad|AD)>$', re.M)
        for x in range(1, self.doc.xref_length()):
            v = self.doc.xref_get_key(x, 'ToUnicode')
            if v[0] != 'xref':
                continue
            tu = int(v[1].split()[0])
            s = self.doc.xref_stream(tu)
            s2 = rh.sub(rb'\1 <002d>', rx.sub(rb'\1 <0020>', s))
            if s2 != s:
                self.doc.update_stream(tu, s2)

    def save(self, path):
        try:
            self.doc.subset_fonts()
        except Exception:
            pass
        self.fix_tounicode()
        self.doc.save(path, garbage=3, deflate=True)


def render(json_path, pdf_path, titulo=None):
    d = json.load(open(json_path, encoding='utf-8'))
    h = Hoja(d).build()
    pdf = Pdf()
    pdf.page(h, titulo)
    pdf.save(pdf_path)
    return h


if __name__ == '__main__':
    h = render(sys.argv[1], sys.argv[2])
    for a in h.avisos[:20]:
        print('AVISO', a)
    print('ops', collections.Counter(o[0] for o in h.ops), 'hoja', h.sheet_size)
    if len(sys.argv) > 3:
        fitz.open(sys.argv[2])[0].get_pixmap(dpi=int(sys.argv[3])).save(sys.argv[2][:-4] + '.png')
