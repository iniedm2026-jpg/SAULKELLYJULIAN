"""Modelo de color comun para las 30 piezas (Contenido elaborado con apoyo de IA, TD-NCI-013 num. 5.2).
Referencia vertical unica: h = Z_original + 24.39 mm (plano de base comun de los 30 STL)."""
import numpy as np, cv2
Z0=-24.39
# Paleta / identificadores de filamento (fijos en todo el proyecto)
PALETTE={1:('Crema','#F2E3C6'),2:('Rojo','#C6001A'),3:('Azul','#004EA8'),4:('Verde','#2E8B3E')}
# Franjas rojas compartidas: intervalos [h0,h1) en mm sobre la base comun, espesor <=1.0 mm (aclaracion del usuario 2026-10-01)
# v2 (2026-10-01, indicacion del usuario: franjas horizontales que abarcan TODA la capa, como un corte de color).
# Alturas = maximos locales de la proporcion de rojo por altura en toda la referencia registrada con media >= media global.
RED_BANDS=[(17.4,18.4),(20.0,21.0),(23.8,24.8)]
RED_MODE='capa_completa'   # el rojo se aplica con modificadores de rango de altura (toda la seccion de la capa), no con pintura
import os
RED_INSET=float(os.environ.get('RED_INSET','0'))   # mm de margen interior de pintura en cada borde de franja
RED_MIN_NZ=float(os.environ.get('RED_MIN_NZ','-1'))
SKIN=1.0   # mm: los colores locales en paredes solo se aplican en la piel superior (<=1 mm bajo la superficie)
_m=np.load('an/masks.npz'); BLUE=_m['blue']; GREEN=_m['green']; REDEV=_m['red_ev']
_hm=np.load('an/heightmap_0.5.npz'); ZTOP=_hm['z'].copy(); ZTOP[np.isinf(ZTOP)]=np.nan
H,W=BLUE.shape
def mask_idx(X,Y):
    xx=np.rint(2*(2860.25-Y)).astype(int); yy=np.rint(2*(312.25-X)).astype(int)
    return np.clip(yy,0,H-1),np.clip(xx,0,W-1)
def ztop(X,Y):
    r=np.clip(np.rint(Y/0.5-0.5).astype(int),0,ZTOP.shape[0]-1); c=np.clip(np.rint((X+312.5)/0.5-0.5).astype(int),0,ZTOP.shape[1]-1)
    return ZTOP[r,c]
def in_red_band(h):
    m=np.zeros(np.shape(h),bool)
    for a,b in RED_BANDS: m|=(h>=a+RED_INSET)&(h<b-RED_INSET)
    return m
def color(X,Y,Z,is_top=None):
    """state per point: 1 crema, 2 rojo, 3 azul, 4 verde"""
    X=np.asarray(X,float); Y=np.asarray(Y,float); Z=np.asarray(Z,float)
    h=Z-Z0
    i,j=mask_idx(X,Y)
    zt=ztop(X,Y)
    skin=np.nan_to_num(Z>=zt-SKIN,nan=True)
    st=np.ones(X.shape,np.uint8)
    st[BLUE[i,j]&skin]=3
    st[GREEN[i,j]&skin]=4
    return st
