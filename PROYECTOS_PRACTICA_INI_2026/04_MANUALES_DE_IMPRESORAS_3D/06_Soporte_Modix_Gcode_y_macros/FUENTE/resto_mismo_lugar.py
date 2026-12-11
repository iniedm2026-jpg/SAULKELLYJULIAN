"""Toma las capas >= START de un G-code de Cura (RepRap, M83) y las imprime como
pieza nueva apoyada en la cama, en la MISMA posición X/Y del original (Modix BIG-METER V4)."""
import re
import sys

src, dst = sys.argv[1], sys.argv[2]
START = 420                 # ;LAYER:420 de Cura = capa 421 en pantalla
FIRST_Z = 0.2               # altura de la primera capa sobre la cama
LAYER_H = 0.15
PRIME_Y = 58.0              # línea de purga delante de la pieza
FIRST_F_CAP = {0: 1200.0, 1: 2400.0}   # velocidad máx. de extrusión capas 1 y 2
FAN = {0: None, 1: 85, 2: 170, 3: 255} # ventilador como en el arranque original

def fmtE(v):
    s = f'{v:.5f}'.rstrip('0').rstrip('.')
    return s if s not in ('-0', '') else '0'

def fmt(v):
    s = f'{v:.3f}'.rstrip('0').rstrip('.')
    return s if s not in ('-0', '') else '0'

with open(src, 'r', encoding='utf-8', newline='') as f:
    lines = f.read().split('\r\n')
start = lines.index(f';LAYER:{START}')
body = lines[start:]

z_old = next(float(m.group(1)) for l in body[:10] if (m := re.match(r'^G1 F\d+ Z([\d.]+)$', l)))
dz = z_old - FIRST_Z

elapsed0 = float(lines[start - 1].split(':')[1])
total_time = float(re.match(r';TIME:([\d.]+)', lines[1]).group(1))
layer_count = int(next(l for l in lines if l.startswith(';LAYER_COUNT:')).split(':')[1]) - START

out = []
new_layer = -1
modal_f = 15000.0
e_total = 0.0
first_xy = None
f_restored = False
nb = [1e9, -1e9, 1e9, -1e9]
zmax = 0.0
for l in body:
    if l.startswith(';LAYER:'):
        new_layer = int(l[7:]) - START
        out.append(f';LAYER:{new_layer}')
        if new_layer in FAN:
            out.append('M107' if FAN[new_layer] is None else f'M106 S{FAN[new_layer]}')
        continue
    if l.startswith(';TIME_ELAPSED:'):
        out.append(f';TIME_ELAPSED:{float(l.split(":")[1]) - elapsed0:.6f}')
        continue
    m = re.match(r'^(G[01])((?: [A-Z]-?[\d.]+)+)(.*)$', l)
    if not m:
        out.append(l)
        continue
    g, params, rest = m.group(1), m.group(2), m.group(3)
    p = dict((t[0], float(t[1:])) for t in params.split())
    if 'F' in p:
        modal_f = p['F']
    has_xy = 'X' in p or 'Y' in p
    is_extr = has_xy and p.get('E', 0) > 0
    if 'Z' in p:
        p['Z'] = round(p['Z'] - dz, 3)
    if new_layer in FIRST_F_CAP:
        p['F'] = min(modal_f, FIRST_F_CAP[new_layer]) if is_extr else modal_f
    elif not f_restored:
        p.setdefault('F', modal_f)
        f_restored = True
    if new_layer == 0 and is_extr:
        p['E'] *= FIRST_Z / LAYER_H      # primera capa de 0.2 en vez de 0.15
    if 'E' in p:
        e_total += p['E']
    if has_xy:
        if first_xy is None:
            first_xy = (p.get('X'), p.get('Y'))
        if 'X' in p: nb[0] = min(nb[0], p['X']); nb[1] = max(nb[1], p['X'])
        if 'Y' in p: nb[2] = min(nb[2], p['Y']); nb[3] = max(nb[3], p['Y'])
    if 'Z' in p:
        zmax = max(zmax, p['Z'])
    order = [k for k in 'FXYZE' if k in p]
    out.append(g + ''.join(f' {k}{fmtE(p[k]) if k == "E" else fmt(p[k])}' for k in order) + rest)

assert first_xy and None not in first_xy
assert nb[2] > PRIME_Y + 10, 'la línea de purga queda demasiado cerca de la pieza'
first_travel_z = next(float(mm.group(1)) for l in out if (mm := re.match(r'^G0 .*Z([\d.]+)', l)))

px0, px1 = round(nb[0]) + 10, round(nb[0]) + 130
remaining = int(round(total_time - elapsed0)) + 300
fil_m = (e_total + 26) / 1000

header = f""";FLAVOR:RepRap
;TIME:{remaining}
;Filament used: {fil_m:.4f}m, 0m
;Layer height: {LAYER_H}
;MINX:{fmt(nb[0])}
;MINY:{fmt(nb[2])}
;MINZ:{FIRST_Z}
;MAXX:{fmt(nb[1])}
;MAXY:{fmt(nb[3])}
;MAXZ:{fmt(zmax)}
;TARGET_MACHINE.NAME:Modix BIG-METER V4
;Generated with Cura_SteamEngine 5.8.1
;LAYER_COUNT:{layer_count}
; =====================================================================
; RESTO de MV4BIGM_Cajon_V8.gcode desde la capa 421 de pantalla (;LAYER:{START} de Cura)
; impreso como pieza nueva apoyada en la cama, en la MISMA posicion X/Y del original.
; Traslado: solo Z{-dz:+.2f}  ->  pieza en X{fmt(nb[0])}-{fmt(nb[1])} Y{fmt(nb[2])}-{fmt(nb[3])}
; 1a capa: 0.20 mm, 20 mm/s, ventilador apagado. Ventilador 33/67/100 % en capas 2/3/4.
; Requiere la cama libre (pieza vieja retirada).
; =====================================================================
M140 S60 ; empezar a calentar la cama
G91 ; relativo
G1 H2 Z10 F600 ; subir 10 mm desde donde este la boquilla
G90 ; absoluto
M190 S60 ; esperar cama
M82 ; Modo de extrusion absoluta
G28 ; Home de todos los ejes (igual que el inicio original)
T0 P0 ; herramienta 0 sin macros de cambio de herramienta
G90
G1 Z10 F600 ; subir antes de mover X/Y
G0 F15000 X{px0 - 20} Y{PRIME_Y:.0f} ; ir a la zona de purga, delante de la pieza
M104 S200 ; Iniciar calentamiento
M109 S200 ; Esperar temperatura
M291 P"Resto de la pieza (capa 421 en adelante) en la posicion original. Verifica: cama libre y limpia en esa zona, filamento suficiente (~{fil_m:.1f} m), quita el hilo de la boquilla. OK para imprimir." R"Resto de la pieza" S3
M83 ; extrusion relativa
G92 E0 ; Reiniciar contador del extrusor
; --- linea de purga ---
G0 F15000 X{px0} Y{PRIME_Y:.0f}
G1 Z0.3 F600
G1 F600 X{px0 + 20} E6
G1 F1200 X{px1} E9
G1 Y{PRIME_Y - 1:.0f} E0.2
G1 X{px0 + 20} E6
G1 F6000 X{px0} ; limpiar sin extruir
G1 F2400 E-1 ; retraer 1 mm (estado esperado al inicio de la capa)
G1 Z{first_travel_z} F600 ; altura de viaje de la primera capa
G0 F15000 X{fmt(first_xy[0])} Y{fmt(first_xy[1])} ; sobre el inicio de la pieza
; --- G-code original (solo bajado en Z) ---
"""

with open(dst, 'w', encoding='utf-8', newline='') as f:
    f.write(header.replace('\n', '\r\n') + '\r\n'.join(out))

print(f'dz=-{dz:.2f}  bounds X {nb[0]:.2f}-{nb[1]:.2f} Y {nb[2]:.2f}-{nb[3]:.2f}  zmax {zmax}')
print(f'capas {layer_count}  tiempo~{remaining/3600:.2f} h  filamento~{fil_m:.2f} m  primera XY {first_xy}  purga X{px0}-{px1} Y{PRIME_Y}')
