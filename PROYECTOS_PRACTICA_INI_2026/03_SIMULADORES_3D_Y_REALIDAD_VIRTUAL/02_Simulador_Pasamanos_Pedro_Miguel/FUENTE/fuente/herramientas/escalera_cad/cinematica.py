# Cinemática plana (y, z) de la escalera: un grado de libertad, el giro phi de la columna sobre el eje elevador
import numpy as np
from math import atan2, cos, sin, hypot, acos

def R(a):
    c, s = cos(a), sin(a); return np.array([[c, -s], [s, c]])

J = dict(
    A=np.array([0.2652, -1.1325]),     # eje elevador (columna, palanca 21 y palanca delantera)
    P=np.array([1.2710, -1.2440]),     # eje de pivote 27 (columna - tramo)
    Q=np.array([0.3820, 0.3170]),      # eje de balancín (rodillos de apoyo del pie del tramo)
    Rv=np.array([0.0890, -0.9520]),    # horquilla del vástago en la palanca 21
    B=np.array([0.0975, -0.2885]),     # rótula trasera del cilindro (soporte en la base)
    B1=np.array([0.1527, -0.9920]),    # palanca delantera: ojo de la barra de baranda
    D=np.array([0.2000, 0.9000]),      # eje de brazos 1 (postes del pie)
    C1=np.array([0.0068, 1.0277]),     # palanca trasera: ojo de la barra de baranda
    E=np.array([0.9855, -1.1325]),     # barra de 50,8 de la columna: ojo inferior de la sincronizadora
    F=np.array([1.8550, -1.8070]),     # eje de brazos 2 (postes superiores, en el tramo)
    G=np.array([1.5117, -1.7086]),     # palanca 8: ojo superior de la sincronizadora
    K=np.array([1.3376, 1.1139]),      # pasador del pasamanos horizontal en el poste del pie
    S=np.array([0.9400, 1.0400]),      # pivote 28 de la guía de baranda en el poste del pie
    Jg=np.array([1.3370, 0.4450]),     # pivote 28 superior de la guía (guía horizontal)
    T=np.array([2.6760, -1.5580]),     # pivote 28 de la baranda en el poste superior
)
d0 = np.array([0.1765, -0.2555]); d0 /= np.linalg.norm(d0)   # dirección del tramo (hacia arriba)
cr = lambda a, b: a[0] * b[1] - a[1] * b[0]
h0 = cr(d0, J['P'] - J['Q'])                 # distancia del pivote a la recta de apoyo que pasa por Q
Lbar = np.linalg.norm(J['C1'] - J['B1'])
Lsin = np.linalg.norm(J['G'] - J['E'])
Lcil0 = np.linalg.norm(J['Rv'] - J['B'])

def circ(c1, r1, c2, r2, ref):
    d = np.linalg.norm(c2 - c1); a = (r1 * r1 - r2 * r2 + d * d) / (2 * d); h = np.sqrt(max(r1 * r1 - a * a, 0))
    m = c1 + a * (c2 - c1) / d; p = np.array([-(c2 - c1)[1], (c2 - c1)[0]]) / d
    s1, s2 = m + h * p, m - h * p
    return s1 if np.linalg.norm(s1 - ref) < np.linalg.norm(s2 - ref) else s2

def pose(phi, prev=None):
    A = J['A']
    rot = lambda p, c, a: c + R(a) @ (p - c)
    P = rot(J['P'], A, phi)
    # giro del tramo: la recta de apoyo (por Q en la posición del CAD) sigue pasando por Q
    # pie del tramo: el eje del balancín (con sus ruedas) rueda por los angulares de la base (y constante)
    Lt = np.linalg.norm(J['P'] - J['Q']); dy = P[0] - J['Q'][0]
    Qz = P[1] + np.sqrt(max(Lt * Lt - dy * dy, 0))
    Qn = np.array([J['Q'][0], Qz])
    th = np.arctan2(*(P - Qn)[::-1]) - np.arctan2(*(J['P'] - J['Q'])[::-1])
    tramo = lambda p: P + R(th) @ (p - J['P'])
    # postes del pie: cuadrilátero A-B1-C1-D
    B1 = rot(J['B1'], A, phi)
    C1 = circ(B1, Lbar, J['D'], np.linalg.norm(J['C1'] - J['D']), J['C1'] if prev is None else prev['C1'])
    chi = atan2(*(C1 - J['D'])[::-1]) - atan2(*(J['C1'] - J['D'])[::-1])
    # postes superiores: cuadrilátero E (columna) - G (palanca 8, gira en F del tramo)
    E = rot(J['E'], A, phi); F = tramo(J['F']); G0 = tramo(J['G'])
    G = circ(E, Lsin, F, np.linalg.norm(J['G'] - J['F']), G0 if prev is None else prev['G'])
    psi = atan2(*(G - F)[::-1]) - atan2(*(G0 - F)[::-1])
    poste = lambda p: J['D'] + R(chi) @ (p - J['D'])
    sup = lambda p: F + R(psi) @ (tramo(p) - F)
    S = poste(J['S']); K = poste(J['K']); T = sup(J['T'])
    gb = np.arctan2(*(S - T)[::-1]) - np.arctan2(*(J['S'] - J['T'])[::-1])      # giro de la baranda y de su guía
    Jg = S + R(gb) @ (J['Jg'] - J['S'])
    gh = np.arctan2(*(Jg - K)[::-1]) - np.arctan2(*(J['Jg'] - J['K'])[::-1])    # giro del pasamanos horizontal
    Rv = rot(J['Rv'], A, phi)
    return dict(Qn=Qn, phi=phi, th=th, P=P, chi=chi, psi=psi, gb=gb, gh=gh, C1=C1, G=G, E=E, S=S, K=K, T=T, Jg=Jg, Rv=Rv,
                Lcil=np.linalg.norm(Rv - J['B']), tope=tramo(np.array([2.103, -2.3])), pie=tramo(np.array([0.32, 0.40])),
                ang_cil=np.arctan2(*(Rv - J['B'])[::-1]) - np.arctan2(*(J['Rv'] - J['B'])[::-1]),
                ang_sin=np.arctan2(*(G - E)[::-1]) - np.arctan2(*(J['G'] - J['E'])[::-1]),
                ang_bar=np.arctan2(*(C1 - B1)[::-1]) - np.arctan2(*(J['C1'] - J['B1'])[::-1]), B1=B1)

if __name__ == '__main__':
    print('h0 %.4f  barra %.4f  sincronizadora %.4f  cilindro %.4f' % (h0, Lbar, Lsin, Lcil0))
    prev = None
    for deg in range(0, 121):
        p = pose(np.radians(deg), prev); prev = p
        if deg % 5: continue
        print('pieQ z %.3f ' % p['Qn'][1], end=''); print('phi %4d  th %7.2f  chi %7.2f  psi %7.2f  gb %7.2f gh %7.2f  cil %.3f  tope y %.3f z %.3f  pie y %.3f z %.3f' % (
            deg, np.degrees(p['th']), np.degrees(p['chi']), np.degrees(p['psi']), np.degrees(p['gb']), np.degrees(p['gh']), p['Lcil'], p['tope'][0], p['tope'][1], p['pie'][0], p['pie'][1]))
