import re, sys, zipfile, pickle, numpy as np

TRI_RE = re.compile(rb'<triangle v1="\d+" v2="\d+" v3="\d+"(?: paint_color="([0-9A-Fa-f]*)")?')
NSTATE = 5  # 0 = sin pintar (filamento 1), 1..4 = filamento n


def decode(s):
    """Pesos por estado (área relativa) de un triángulo pintado de Bambu/Prusa TriangleSelector."""
    nib = [int(c, 16) for c in reversed(s)]
    acc = [0.0] * NSTATE
    stack = [1.0]
    pos = 0
    while stack and pos < len(nib):
        w = stack.pop()
        code = nib[pos]; pos += 1
        split = code & 3
        if split:
            stack.extend([w / (split + 1)] * (split + 1))
        else:
            state = code >> 2
            if state == 3:
                while pos < len(nib):
                    n = nib[pos]; pos += 1
                    state += n
                    if n != 15:
                        break
            acc[min(state, NSTATE - 1)] += w
    return acc


def face_weights(data):
    out = []
    for m in TRI_RE.finditer(data):
        s = m.group(1)
        if s:
            out.append(decode(s.decode()))
        else:
            out.append([1.0, 0, 0, 0, 0])
    return np.array(out)


if __name__ == '__main__':
    src, comps_order, dst = sys.argv[1], sys.argv[2], sys.argv[3]
    z = zipfile.ZipFile(src)
    paths = comps_order.split(',')
    res = {}
    for p in paths:
        res[p] = face_weights(z.read(p))
    pickle.dump(res, open(dst, 'wb'))
