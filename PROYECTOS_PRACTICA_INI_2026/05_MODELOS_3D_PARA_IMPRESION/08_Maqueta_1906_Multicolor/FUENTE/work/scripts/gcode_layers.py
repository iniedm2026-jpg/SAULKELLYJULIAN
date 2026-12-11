# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)
# Analisis rapido de G-code de VALIDACION: capas en que extruye cada filamento (no entregable).
import sys, json


def tool_layers(path):
    tool = 0; layer = -1; feature = ''; z = 0.0
    zs = []
    used = {}
    with open(path, 'r', errors='ignore') as f:
        for line in f:
            c0 = line[0]
            if c0 == ';':
                if line.startswith('; CHANGE_LAYER'):
                    layer += 1
                elif line.startswith('; Z_HEIGHT:'):
                    zs.append(float(line[11:]))
                elif line.startswith('; FEATURE:'):
                    feature = line[10:].strip()
                continue
            if c0 == 'T':
                t = line[1:].split()[0] if len(line) > 1 else ''
                if t.isdigit() and int(t) < 255:
                    tool = int(t)
                continue
            if c0 == 'G' and (line.startswith('G1 ') or line.startswith('G2 ') or line.startswith('G3 ')) and ' E' in line:
                if layer < 0 or feature in ('Prime tower', 'Flush', 'Custom', 'Wipe tower'):
                    continue
                e = line.split(' E', 1)[1].split()[0]
                try:
                    if float(e) <= 0:
                        continue
                except ValueError:
                    continue
                used.setdefault(tool, set()).add(layer)
    return zs, used


def runs(ls):
    r = []
    for l in sorted(ls):
        if r and l == r[-1][1] + 1: r[-1][1] = l
        else: r.append([l, l])
    return r


if __name__ == '__main__':
    zs, used = tool_layers(sys.argv[1])
    out = {'layers': len(zs), 'z_top': zs}
    for t, ls in sorted(used.items()):
        rr = runs(ls)
        out['F%d' % (t + 1)] = [(a + 1, b + 1, round(zs[a] - (zs[a] - (zs[a - 1] if a else 0)), 3), round(zs[b], 3)) for a, b in rr]
        print('F%d' % (t + 1), 'tramos (capa ini, capa fin, z_inferior, z_superior):',
              [(a + 1, b + 1, round(zs[a - 1] if a else 0.0, 2), round(zs[b], 2)) for a, b in rr])
    if len(sys.argv) > 2:
        json.dump(out, open(sys.argv[2], 'w'))
