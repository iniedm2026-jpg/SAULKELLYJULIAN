# -*- coding: utf-8 -*-
"""
kinematics.py - Solver cinematico ANALITICO del pasamanos (FASE 13). Sin dependencias de Blender.

Todos los ejes de giro medidos son paralelos al eje X de Inventor, por lo que el mecanismo es
plano. Coordenadas 2D del plano de movimiento (cm, Inventor):  u = Z,  v = Y (vertical).

Cadena (1 grado de libertad, impulsada por la longitud L del cilindro, pasador a pasador):
  1. Cilindro A-B:    B = interseccion( circ(A, L), circ(O1, r_B) )        -> angulo eje 1 (d1)
  2. Cuadrilatero:    P1 = rot(O1, d1) P1_0 ;  P2 = interseccion( circ(P1, l), circ(O2, r_P2) ) -> d2
  3. Tramos de barandal (A_L, A_R en el eje 1; B_L, B_R en el eje 2):
     traslacion = rot(O, d) H_0 - H_0 (paralelogramo con los brazos auxiliares)
  4. Brazos auxiliares: angulo tal que su cabeza siga al pin del barandal (se reporta el residuo)
  5. Eslabon: movimiento rigido plano que lleva (P1_0, P2_0) a (P1, P2)
  6. Camisa: giro sobre A;  vastago: giro sobre A + traslacion axial (L - L0)
  7. Contrapesos colgantes: siguen a su pasador y conservan la orientacion (pendulo)
Se elige siempre la rama de solucion mas cercana a la configuracion original (continuidad).
"""
import math


def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1])


def _add(a, b):
    return (a[0] + b[0], a[1] + b[1])


def _len(a):
    return math.hypot(a[0], a[1])


def _rot(p, c, ang):
    """Gira el punto p alrededor de c un angulo ang (rad, antihorario en el plano u-v)."""
    x, y = p[0] - c[0], p[1] - c[1]
    cs, sn = math.cos(ang), math.sin(ang)
    return (c[0] + cs * x - sn * y, c[1] + sn * x + cs * y)


def _ang(v):
    return math.atan2(v[1], v[0])


def _wrap(a):
    while a > math.pi:
        a -= 2 * math.pi
    while a < -math.pi:
        a += 2 * math.pi
    return a


def circle_intersections(c0, r0, c1, r1):
    dx, dy = c1[0] - c0[0], c1[1] - c0[1]
    d = math.hypot(dx, dy)
    if d == 0 or d > r0 + r1 + 1e-9 or d < abs(r0 - r1) - 1e-9:
        return []
    a = (r0 * r0 - r1 * r1 + d * d) / (2 * d)
    h = math.sqrt(max(r0 * r0 - a * a, 0.0))
    px, py = c0[0] + a * dx / d, c0[1] + a * dy / d
    return [(px - h * dy / d, py + h * dx / d), (px + h * dy / d, py - h * dx / d)]


class Mechanism(object):
    def __init__(self, K):
        """K = contenido de 03_metadata/kinematics.json (seccion 'solver')."""
        s = K
        self.O1 = tuple(s['O1']); self.O2 = tuple(s['O2']); self.A = tuple(s['A'])
        self.B0 = tuple(s['B0']); self.P1_0 = tuple(s['P1_0']); self.P2_0 = tuple(s['P2_0'])
        self.segments = s['segments']       # {nombre: {arm:'O1'|'O2', pin0:[u,v]}}
        self.aux = s['aux_arms']            # [{pivot:[u,v], pin0:[u,v], segment:nombre}]
        self.cw = s.get('counterweights', [])  # [{pin0, arm:'O1'|'O2'|'aux:i', pivot}]
        self.L_min = s['L_min']; self.L_max = s['L_max']; self.L0 = s['L0']
        self.r_B = _len(_sub(self.B0, self.O1))
        self.r_P2 = _len(_sub(self.P2_0, self.O2))
        self.link = _len(_sub(self.P2_0, self.P1_0))
        # Sincronia del eje 2 (v2, NuevoPrompt FASE 4):
        #  'telescope' (por defecto): la junta pasador-ranura del telescopio del barandal solo permite
        #      deslizamiento a lo largo de la ranura (eje Z). El giro del eje 2 se obtiene de esa condicion
        #      (mismo desplazamiento vertical de los tramos A y B). El telescopio es RIGIDO (sin deformacion).
        #  'link' (v1): el eje 2 se obtenia del eslabon P1-P2 con las manivelas del modelo (16,10 / 19,14 cm);
        #      los tramos se desfasaban hasta 10 cm en altura y el telescopio se "doblaba" (defecto visible).
        self.sync = s.get('sync', 'telescope')
        self.telescopes = s.get('telescopes', [])
        self.m0 = ((self.P1_0[0] + self.P2_0[0]) / 2.0, (self.P1_0[1] + self.P2_0[1]) / 2.0)
        self._last = None

    def length(self, e):
        e = max(0.0, min(1.0, e))
        return self.L_min + e * (self.L_max - self.L_min)

    def extension_of(self, L):
        return (L - self.L_min) / (self.L_max - self.L_min)

    def solve(self, e, prev=None):
        """Devuelve un dict con el estado para la extension normalizada e (0..1)."""
        L = self.length(e)
        prev = prev or self._last
        # 1) cilindro -> manivela del eje 1
        sols = circle_intersections(self.A, L, self.O1, self.r_B)
        if not sols:
            return None
        ref = prev['B'] if prev else self.B0
        B = min(sols, key=lambda p: _len(_sub(p, ref)))
        d1 = _wrap(_ang(_sub(B, self.O1)) - _ang(_sub(self.B0, self.O1)))
        # 2) eje 2
        P1 = _rot(self.P1_0, self.O1, d1)
        if self.sync == 'telescope' and self.telescopes:
            d2 = self.d2_from_telescope(d1, prev['d2'] if prev else 0.0)
            P2 = _rot(self.P2_0, self.O2, d2)
        else:
            sols2 = circle_intersections(P1, self.link, self.O2, self.r_P2)
            if not sols2:
                return None
            ref2 = prev['P2'] if prev else self.P2_0
            P2 = min(sols2, key=lambda p: _len(_sub(p, ref2)))
            d2 = _wrap(_ang(_sub(P2, self.O2)) - _ang(_sub(self.P2_0, self.O2)))
        # holgura que tendria que absorber el eslabon (tensor) entre sus pasadores (cm, + = mas largo)
        link_residual = _len(_sub(P2, P1)) - self.link
        # 3) barandales (traslacion pura: paralelogramos)
        seg_t = {}
        for nm, sg in self.segments.items():
            c, dd = (self.O1, d1) if sg['arm'] == 'O1' else (self.O2, d2)
            p0 = tuple(sg['pin0'])
            seg_t[nm] = _sub(_rot(p0, c, dd), p0)
        # 4) brazos auxiliares
        aux = []
        for a in self.aux:
            t = seg_t[a['segment']]
            pin = _add(tuple(a['pin0']), t)
            piv = tuple(a['pivot'])
            da = _wrap(_ang(_sub(pin, piv)) - _ang(_sub(tuple(a['pin0']), piv)))
            resid = _len(_sub(pin, piv)) - _len(_sub(tuple(a['pin0']), piv))
            aux.append({'angle': da, 'residual_cm': resid})
        # 5) eslabon (movimiento rigido plano): orientado de P1 a P2 y centrado en el punto medio, de modo que
        #    la holgura residual se reparte por igual entre sus dos pasadores
        dl = _wrap(_ang(_sub(P2, P1)) - _ang(_sub(self.P2_0, self.P1_0)))
        m = ((P1[0] + P2[0]) / 2.0, (P1[1] + P2[1]) / 2.0)
        link_t = _sub(_sub(m, self.P1_0), _sub(_rot(self.m0, self.P1_0, dl), self.P1_0))
        # 6) cilindro
        phi = _wrap(_ang(_sub(B, self.A)) - _ang(_sub(self.B0, self.A)))
        st = {'e': e, 'L': L, 'B': B, 'P1': P1, 'P2': P2, 'd1': d1, 'd2': d2, 'seg': seg_t, 'aux': aux,
              'link_angle': dl, 'link_P1': P1, 'link_t': link_t, 'link_residual_cm': link_residual,
              'cyl_angle': phi, 'rod_slide': L - self.L0}
        # desfase perpendicular a la ranura de cada telescopio (0 con sincronia 'telescope')
        st['telescope_dy_cm'] = {t['key']: seg_t[t['sliding_segment']][1] - seg_t[t['fixed_segment']][1]
                                 for t in self.telescopes}
        st['telescope_dz_cm'] = {t['key']: seg_t[t['sliding_segment']][0] - seg_t[t['fixed_segment']][0]
                                 for t in self.telescopes}
        # 7) contrapesos (pendulo): traslacion del pasador
        cws = []
        for c in self.cw:
            if c['arm'] == 'O1':
                ang, piv = d1, self.O1
            elif c['arm'] == 'O2':
                ang, piv = d2, self.O2
            else:
                angs = [a['angle'] for a, d in zip(aux, self.aux) if d['id'] == c['arm']]
                ang = sum(angs) / len(angs)
                piv = [tuple(d['pivot']) for d in self.aux if d['id'] == c['arm']][0]
            p = _rot(tuple(c['pin0']), piv, ang)
            cws.append({'t': _sub(p, tuple(c['pin0']))})
        st['cw'] = cws
        self._last = st
        return st

    def body_motion(self, st, body):
        """Movimiento rigido plano de un cuerpo: p' = R(ang)(p - c) + c + t  (coordenadas u-v, cm)."""
        if body in ('FIXED', None):
            return 0.0, (0.0, 0.0), (0.0, 0.0)
        if body == 'SHAFT1':
            return st['d1'], self.O1, (0.0, 0.0)
        if body == 'SHAFT2':
            return st['d2'], self.O2, (0.0, 0.0)
        if body.startswith('OA'):
            angs = [a['angle'] for a, d in zip(st['aux'], self.aux) if d['id'] == body]
            piv = [tuple(d['pivot']) for d in self.aux if d['id'] == body][0]
            return sum(angs) / len(angs), piv, (0.0, 0.0)
        if body.startswith('SEG_'):
            return 0.0, (0.0, 0.0), st['seg'][body]
        if body == 'LINK':
            return st['link_angle'], self.P1_0, st['link_t']
        if body == 'CYL_BODY':
            return st['cyl_angle'], self.A, (0.0, 0.0)
        if body == 'CYL_ROD':
            ang = st['cyl_angle']
            d = _sub(st['B'], self.A)
            ln = _len(d)
            return ang, self.A, (d[0] / ln * st['rod_slide'], d[1] / ln * st['rod_slide'])
        if body.startswith('CW_'):
            for c, s in zip(self.cw, st['cw']):
                if c['id'] == body:
                    return 0.0, (0.0, 0.0), s['t']
        return 0.0, (0.0, 0.0), (0.0, 0.0)

    def _dy(self, seg, d):
        sg = self.segments[seg]
        c = self.O1 if sg['arm'] == 'O1' else self.O2
        p0 = tuple(sg['pin0'])
        return _rot(p0, c, d)[1] - p0[1]

    def d2_from_telescope(self, d1, guess=0.0):
        """Giro del eje 2 tal que cada tramo fijo al telescopio sube lo mismo que el tramo que desliza en su
        ranura (minimos cuadrados si hay varios telescopios; Newton sobre la derivada analitica)."""
        pairs = []
        for t in self.telescopes:
            fx, sl = t['fixed_segment'], t['sliding_segment']
            a_f = self.segments[fx]['arm']
            a_s = self.segments[sl]['arm']
            if a_f == 'O2' and a_s == 'O1':
                pairs.append((fx, self._dy(sl, d1)))
            elif a_f == 'O1' and a_s == 'O2':
                pairs.append((sl, self._dy(fx, d1)))
        if not pairs:
            return guess
        d = guess
        for _ in range(60):
            f = 0.0
            df = 0.0
            for seg, target in pairs:
                sg = self.segments[seg]
                p0 = tuple(sg['pin0'])
                v = _sub(p0, self.O2)
                r = _len(v)
                a0 = _ang(v)
                f += r * (math.sin(a0 + d) - math.sin(a0)) - target
                df += r * math.cos(a0 + d)
            step = f / df
            d -= step
            if abs(step) < 1e-12:
                break
        return d

    def sweep(self, n=21):
        self._last = None
        e0 = self.extension_of(self.L0)
        # recorrer desde la configuracion original hacia ambos extremos (continuidad de rama)
        out = {}
        self._last = None
        s0 = self.solve(e0)
        steps = [i / (n - 1) for i in range(n)]
        up = sorted([x for x in steps if x >= e0])
        dn = sorted([x for x in steps if x < e0], reverse=True)
        self._last = s0
        for x in up:
            out[x] = self.solve(x)
        self._last = s0
        for x in dn:
            out[x] = self.solve(x)
        self._last = None
        return [(x, out[x]) for x in steps]
