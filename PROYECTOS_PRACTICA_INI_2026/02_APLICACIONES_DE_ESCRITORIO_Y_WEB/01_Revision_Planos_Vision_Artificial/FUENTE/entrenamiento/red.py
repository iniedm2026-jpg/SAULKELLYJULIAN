"""Red del detector de símbolos: codificador convolucional con pirámide de rasgos y cabezas de detección por centros.

Salida cada 4 px: mapa de calor por clase, log-tamaño (ancho y alto en unidades de 4 px) y desplazamiento del centro.
Solo usa operaciones que OpenCV DNN ejecuta (Conv, BatchNorm, ReLU, Resize vecino, Add, Sigmoid, Concat).
"""
import torch
import torch.nn as nn
import torch.nn.functional as F

STRIDE = 4


def cbr(ci, co, s=1):
    return nn.Sequential(nn.Conv2d(ci, co, 3, s, 1, bias=False), nn.BatchNorm2d(co), nn.ReLU(inplace=True))


class Detector(nn.Module):
    def __init__(self, n_clases):
        super().__init__()
        self.n = n_clases
        self.e1 = nn.Sequential(cbr(1, 16, 2), cbr(16, 16))
        self.e2 = nn.Sequential(cbr(16, 32, 2), cbr(32, 32))
        self.e3 = nn.Sequential(cbr(32, 64, 2), cbr(64, 64))
        self.e4 = nn.Sequential(cbr(64, 96, 2), cbr(96, 96))
        self.e5 = nn.Sequential(cbr(96, 128, 2), cbr(128, 128), cbr(128, 128))
        self.l5, self.l4, self.l3, self.l2 = nn.Conv2d(128, 64, 1), nn.Conv2d(96, 64, 1), nn.Conv2d(64, 64, 1), nn.Conv2d(32, 64, 1)
        self.s4, self.s3, self.s2 = cbr(64, 64), cbr(64, 64), cbr(64, 64)
        self.subir = nn.Upsample(scale_factor=2, mode="nearest")
        self.calor = nn.Sequential(cbr(64, 64), nn.Conv2d(64, n_clases, 1))
        self.tam = nn.Sequential(cbr(64, 64), nn.Conv2d(64, 2, 1))
        self.desp = nn.Sequential(cbr(64, 64), nn.Conv2d(64, 2, 1))
        nn.init.constant_(self.calor[-1].bias, -2.19)

    def forward(self, x):
        c2 = self.e2(self.e1(x))
        c3 = self.e3(c2)
        c4 = self.e4(c3)
        c5 = self.e5(c4)
        p = self.s4(self.subir(self.l5(c5)) + self.l4(c4))
        p = self.s3(self.subir(p) + self.l3(c3))
        p = self.s2(self.subir(p) + self.l2(c2))
        return self.calor(p), self.tam(p), self.desp(p)


class Exportable(nn.Module):
    """Una sola salida [1, C+4, H/4, W/4] con el mapa de calor ya en 0..1."""

    def __init__(self, red):
        super().__init__()
        self.red = red

    def forward(self, x):
        calor, tam, desp = self.red(x)
        return torch.cat([torch.sigmoid(calor), tam, desp], 1)


# ------------------------------------------------------------------ pérdida (objetivos en muestras.codificar)
def perdida(salida, objetivo):
    calor, tam, desp = salida
    o_calor, o_tam, o_desp, mascara, peso = objetivo
    p = torch.sigmoid(calor.float()).clamp(1e-4, 1 - 1e-4)
    pos = o_calor.eq(1).float()
    neg = (1 - pos) * peso.unsqueeze(1)
    l_pos = (torch.log(p) * (1 - p) ** 2 * pos).sum()
    l_neg = (torch.log(1 - p) * p ** 2 * (1 - o_calor) ** 4 * neg).sum()
    n_pos = pos.sum().clamp(min=1)
    l_calor = -(l_pos + l_neg) / n_pos
    m = mascara.unsqueeze(1)
    n = mascara.sum().clamp(min=1)
    l_tam = (F.l1_loss(tam.float(), o_tam, reduction="none") * m).sum() / n
    l_desp = (F.l1_loss(desp.float(), o_desp, reduction="none") * m).sum() / n
    return l_calor + 1.0 * l_tam + 1.0 * l_desp, (l_calor.item(), l_tam.item(), l_desp.item())
