# Grupos rígidos de la escalera y su matriz (marco del CAD, metros) para un giro phi de la columna
import os, sys, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cinematica import J, pose

def grupo(ruta):
    r0 = ruta[0]; todo = ' / '.join(ruta)
    if r0.startswith('Base Escalera') or r0.startswith('CM_UKP317') or r0.startswith('S_UKF210') or r0.startswith('Clevis Bracket') \
       or r0.startswith('Pedestal de Abordaje') or r0.startswith('Eje de Pedestal') or r0.startswith('Buje de Plataforma'):
        return 'fijo'
    if r0.startswith('Plataforma'): return 'plataforma'
    if r0.startswith('Brazo Principal') or r0.startswith('Eje Elevador') or r0.startswith('Brazo Accionador 21') \
       or r0.startswith('Brazo Delantero') or r0.startswith('Eje de Pivote'):
        return 'columna'
    if r0.startswith('ensamble escaleras') or r0.startswith('UCFX13') or r0.startswith('Eje de Brazos_MIR:2') \
       or r0.startswith('UCFH209') or r0.startswith('UCFH206'):
        return 'tramo'
    if r0.startswith('Eje de Balanc') or r0.startswith('Balancin') or r0.startswith('Rodillo') or r0.startswith('Retenedora') \
       or r0.startswith('Buje de Balanc'):
        return 'carro'
    if r0.startswith('Poste Articulado') or r0.startswith('Eje de Brazos_MIR:1') or r0.startswith('Brazo Trasero'):
        return 'postePie'
    if r0.startswith('Sub-Ensamble 8-9'): return 'posteSup'
    if r0.startswith('Baranda Larga') or r0.startswith('Baranda Corta') or r0.startswith('Pivote 28'): return 'baranda'
    if r0.startswith('Assy Gu') and 'Baranda' in r0: return 'guiaBaranda'
    if r0.startswith('Assy Gu') and 'Horizontal' in r0: return 'guiaHorizontal'
    if r0.startswith('Assy Pasamano'): return 'pasamano'
    if r0.startswith('SINCRONIZADORA'): return 'sincronizadora'
    if r0.startswith('Ensamble Cilindro'): return 'cilindro'
    if r0.startswith('Ensamble Vastago'): return 'vastago'
    return 'otro'

def rotx(a, c):
    """giro a en el plano (y, z) alrededor del punto c=(y, z): matriz 4x4 en (x, y, z)"""
    C, S = np.cos(a), np.sin(a)
    M = np.eye(4); M[1, 1] = C; M[1, 2] = -S; M[2, 1] = S; M[2, 2] = C
    T1 = np.eye(4); T1[1, 3], T1[2, 3] = c[0], c[1]
    T0 = np.eye(4); T0[1, 3], T0[2, 3] = -c[0], -c[1]
    return T1 @ M @ T0

def tras(v):
    M = np.eye(4); M[1, 3], M[2, 3] = v[0], v[1]; return M

def matrices(p):
    A = J['A']
    Mcol = rotx(p['phi'], A)
    Mtr = tras(p['P'] - J['P']) @ rotx(p['th'], J['P'])
    Mpp = rotx(p['chi'], J['D'])
    Msup = rotx(p['psi'], p['G'] * 0 + (Mtr @ np.r_[0, J['F'], 1])[1:3]) @ Mtr
    Mbar = tras(p['T'] - J['T']) @ rotx(p['gb'], J['T'])
    Mgb = tras(p['S'] - J['S']) @ rotx(p['gb'], J['S'])
    Mpas = tras(p['K'] - J['K']) @ rotx(p['gh'], J['K'])
    Mgh = tras(p['Jg'] - J['Jg']) @ rotx(p['gh'], J['Jg'])
    Msin = tras(p['E'] - J['E']) @ rotx(p['ang_sin'], J['E'])
    Mcil = rotx(p['ang_cil'], J['B'])
    u = (p['Rv'] - J['B']); u = u / np.linalg.norm(u); dL = p['Lcil'] - np.linalg.norm(J['Rv'] - J['B'])
    Mvas = tras(u * dL) @ Mcil
    Mcar = tras(p['Qn'] - J['Q'])
    return dict(fijo=np.eye(4), plataforma=np.eye(4), columna=Mcol, tramo=Mtr, carro=Mcar, postePie=Mpp, posteSup=Msup,
                baranda=Mbar, guiaBaranda=Mgb, pasamano=Mpas, guiaHorizontal=Mgh, sincronizadora=Msin, cilindro=Mcil, vastago=Mvas,
                barra=tras(p['B1'] - J['B1']) @ rotx(p['ang_bar'], J['B1']), otro=np.eye(4))
