# -*- coding: utf-8 -*-
"""
Sistema de coordenadas local de la recámara (sección 2 del requerimiento).

Transformación rígida en planta (la elevación Z se conserva sin cambios para mantener el datum):

    X_local = (E - E0)·sin(φ) − (N - N0)·cos(φ)        (transversal, + hacia la pared derecha)
    Y_local = (E - E0)·cos(φ) + (N - N0)·sin(φ)        (longitudinal, eje de la recámara)
    Z_local = Z                                        (elevación original)

donde φ es el ángulo matemático (desde +E, antihorario) del eje +Y. El sistema es dextrógiro
(X × Y = Z). La inversa es exacta:

    E = E0 + X·sin(φ) + Y·cos(φ)
    N = N0 − X·cos(φ) + Y·sin(φ)

Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).
"""
from __future__ import annotations

import math
from dataclasses import dataclass, asdict

import numpy as np


@dataclass
class Frame:
    phi: float        # rad, ángulo matemático del eje +Y local
    E0: float         # origen (coordenadas originales) del punto X=0, Y=0
    N0: float

    @property
    def ex(self):
        return np.array([math.sin(self.phi), -math.cos(self.phi)])

    @property
    def ey(self):
        return np.array([math.cos(self.phi), math.sin(self.phi)])

    def to_local(self, E, N):
        dE = np.asarray(E, np.float64) - self.E0
        dN = np.asarray(N, np.float64) - self.N0
        s, c = math.sin(self.phi), math.cos(self.phi)
        return dE * s - dN * c, dE * c + dN * s

    def to_original(self, X, Y):
        X = np.asarray(X, np.float64)
        Y = np.asarray(Y, np.float64)
        s, c = math.sin(self.phi), math.cos(self.phi)
        return self.E0 + X * s + Y * c, self.N0 - X * c + Y * s

    def azimuth_y_deg(self) -> float:
        """Azimut geográfico (desde el norte, horario) del eje +Y."""
        return (90.0 - math.degrees(self.phi)) % 360.0

    def azimuth_x_deg(self) -> float:
        return (self.azimuth_y_deg() + 90.0) % 360.0

    def compose(self, alpha: float, dx: float, dy: float) -> "Frame":
        """Nuevo marco = este marco rotado alpha (rad, antihorario) con origen en (dx, dy) locales."""
        E0, N0 = self.to_original(dx, dy)
        return Frame(phi=self.phi + alpha, E0=float(E0), N0=float(N0))

    def as_dict(self):
        d = asdict(self)
        d["phi_deg"] = math.degrees(self.phi)
        d["azimuth_Y_deg"] = self.azimuth_y_deg()
        d["azimuth_X_deg"] = self.azimuth_x_deg()
        d["ex"] = self.ex.tolist()
        d["ey"] = self.ey.tolist()
        return d


@dataclass
class Rigid2D:
    """Transformación rígida en planta dentro de un marco local (rotación alpha + traslación).

        X' =  (X − dx)·cos α + (Y − dy)·sin α
        Y' = −(X − dx)·sin α + (Y − dy)·cos α

    Equivale a Frame.compose(alpha, dx, dy) aplicada a puntos del marco de trabajo.
    """
    alpha: float
    dx: float
    dy: float

    def forward(self, X, Y):
        c, s = math.cos(self.alpha), math.sin(self.alpha)
        X = np.asarray(X, np.float64) - self.dx
        Y = np.asarray(Y, np.float64) - self.dy
        return X * c + Y * s, -X * s + Y * c

    def inverse(self, Xp, Yp):
        c, s = math.cos(self.alpha), math.sin(self.alpha)
        Xp = np.asarray(Xp, np.float64)
        Yp = np.asarray(Yp, np.float64)
        return Xp * c - Yp * s + self.dx, Xp * s + Yp * c + self.dy


def choose_axis_sign(phi: float, y_direction: str = "S") -> float:
    """Elige el sentido del eje +Y según la convención solicitada (S, N, E, W)."""
    ey = np.array([math.cos(phi), math.sin(phi)])
    want = {"S": np.array([0.0, -1.0]), "N": np.array([0.0, 1.0]),
            "E": np.array([1.0, 0.0]), "W": np.array([-1.0, 0.0])}[y_direction.upper()]
    if np.dot(ey, want) < 0:
        phi += math.pi
    return (phi + math.pi) % (2 * math.pi) - math.pi


def initial_orientation(pc, ideal_width: float, log, chunk: int = 10_000_000,
                        sample_step: int = 3, y_direction: str = "S") -> dict:
    """Orientación inicial sin suponer el sistema de coordenadas.

    1) Histograma de azimut de normales horizontales (superficies verticales).
    2) Para cada azimut candidato, histograma de la coordenada transversal: se buscan dos picos
       separados aproximadamente el ancho ideal (las dos caras de muro enfrentadas). Se elige el
       par con más soporte (mín. de ambos picos).
    Las normales del archivo pueden estar cuantizadas: es solo una estimación inicial; la geometría
    final se ajusta con XYZ.
    """
    E_ref = float(np.asarray(pc["x"][:: max(1, pc.n // 1000)]).mean())
    N_ref = float(np.asarray(pc["y"][:: max(1, pc.n // 1000)]).mean())
    edges = np.linspace(0.0, 180.0, 1801)
    hist = np.zeros(1800)
    for a0, a1 in pc.chunks(chunk):
        nz = pc["nz"][a0:a1:sample_step]
        m = np.abs(nz) < 0.15
        az = np.degrees(np.arctan2(pc["ny"][a0:a1:sample_step][m], pc["nx"][a0:a1:sample_step][m])) % 180.0
        hist += np.histogram(az, edges)[0]
    k = np.ones(21) / 21.0
    hs = np.convolve(np.r_[hist[-10:], hist, hist[:10]], k, mode="same")[10:-10]
    cand = np.argsort(hs)[::-1]
    tried = []
    best = None
    for ci in cand[:400]:
        a = 0.5 * (edges[ci] + edges[ci + 1])
        if any(abs(((a - t + 90) % 180) - 90) < 5.0 for t in tried):
            continue
        tried.append(a)
        if len(tried) > 6:
            break
        th = math.radians(a)
        nvec = np.array([math.cos(th), math.sin(th)])
        e2 = np.arange(-600, 600, 0.05)
        hh = np.zeros(len(e2) - 1)
        for a0, a1 in pc.chunks(chunk):
            nz = pc["nz"][a0:a1:sample_step]
            m = np.abs(nz) < 0.15
            s = ((pc["x"][a0:a1:sample_step][m] - E_ref) * nvec[0] +
                 (pc["y"][a0:a1:sample_step][m] - N_ref) * nvec[1])
            hh += np.histogram(s, e2)[0]
        c2 = 0.5 * (e2[1:] + e2[:-1])
        hsm = np.convolve(hh, np.ones(9), mode="same")
        order = np.argsort(hsm)[::-1][:60]
        pair = None
        for i in order:
            for j in order:
                sep = c2[j] - c2[i]
                if 0.85 * ideal_width < sep < 1.15 * ideal_width:
                    score = min(hsm[i], hsm[j])
                    if pair is None or score > pair[0]:
                        pair = (score, c2[i], c2[j])
        if pair is not None and (best is None or pair[0] > best["score"]):
            best = {"score": float(pair[0]), "normal_az_math_deg": float(a), "s1": float(pair[1]),
                    "s2": float(pair[2]), "sep": float(pair[2] - pair[1]), "nvec": nvec}
    if best is None:
        raise RuntimeError("No se encontraron dos caras verticales enfrentadas separadas ~ el ancho ideal. "
                           "Verifique que la nube contenga ambas paredes.")
    phi = math.radians(best["normal_az_math_deg"] + 90.0)
    phi = choose_axis_sign(phi, y_direction)
    mid = 0.5 * (best["s1"] + best["s2"])
    Ec = E_ref + mid * best["nvec"][0]
    Nc = N_ref + mid * best["nvec"][1]
    fr = Frame(phi=phi, E0=Ec, N0=Nc)
    log(f"  Orientación inicial: normal de pared a {best['normal_az_math_deg']:.2f}° (matemático); "
        f"separación de picos {best['sep']:.3f} m; azimut +Y = {fr.azimuth_y_deg():.3f}°")
    best["frame"] = fr
    best["hist_az"] = hist
    return best
