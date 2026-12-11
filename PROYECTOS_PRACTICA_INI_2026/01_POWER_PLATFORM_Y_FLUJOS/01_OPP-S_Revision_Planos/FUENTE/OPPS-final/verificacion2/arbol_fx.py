"""Analiza la estructura de llamadas de una fórmula Power Fx (solo lectura).

Uso: python arbol_fx.py <archivo.pa.yaml> <Control> <Propiedad> [profundidad]
Imprime cada llamada a función con su número de argumentos (separados por ',' de nivel superior)
y el inicio de cada argumento, para comprobar que los paréntesis cierran donde se espera.
"""
import sys
sys.path.insert(0, r"D:\ClaudeTemp\OPPS-final\scripts")
import yaml_utils as yu


def tokens(f):
    """Devuelve lista de (tipo, texto, pos) quitando comentarios; las cadenas se conservan como un token."""
    out = []
    i, n = 0, len(f)
    while i < n:
        c = f[i]
        if f.startswith("//", i):
            j = f.find("\n", i)
            i = n if j < 0 else j
            continue
        if f.startswith("/*", i):
            j = f.find("*/", i + 2)
            i = n if j < 0 else j + 2
            continue
        if c == '"':
            j = i + 1
            while j < n:
                if f[j] == '"' and j + 1 < n and f[j + 1] == '"':
                    j += 2
                    continue
                if f[j] == '"':
                    break
                j += 1
            out.append(("str", f[i:j + 1], i))
            i = j + 1
            continue
        if c == "'":
            j = f.find("'", i + 1)
            out.append(("id", f[i:j + 1], i))
            i = j + 1
            continue
        if c.isalnum() or c == "_":
            j = i
            while j < n and (f[j].isalnum() or f[j] in "_."):
                j += 1
            out.append(("id", f[i:j], i))
            i = j
            continue
        if c in "()[]{},;":
            out.append((c, c, i))
            i += 1
            continue
        if c.isspace():
            i += 1
            continue
        out.append(("op", c, i))
        i += 1
    return out


def analizar(f, prof_max=99):
    toks = tokens(f)
    pila = []  # (nombre_funcion, pos, args)
    salida = []
    prev = None
    for k, (t, s, p) in enumerate(toks):
        if t in "([{":
            nombre = prev[1] if (t == "(" and prev and prev[0] == "id") else t
            pila.append({"nombre": nombre, "pos": p, "args": 1, "comas": [p], "abre": t})
        elif t in ")]}":
            if not pila:
                salida.append(f"!! cierre sin apertura en {p}")
                prev = (t, s, p)
                continue
            top = pila.pop()
            esperado = {"(": ")", "[": "]", "{": "}"}[top["abre"]]
            if esperado != t:
                salida.append(f"!! cierre '{t}' no corresponde a '{top['abre']}' abierto en {top['pos']}")
            if len(pila) < prof_max:
                vacio = toks[k - 1][0] == top["abre"]
                salida.append((len(pila), top["nombre"], 0 if vacio else top["args"], top["pos"], top["comas"], p))
        elif t == "," and pila:
            pila[-1]["args"] += 1
            pila[-1]["comas"].append(p)
        prev = (t, s, p)
    if pila:
        salida.append(f"!! quedan abiertos: {[x['nombre'] for x in pila]}")
    return salida


def main():
    ruta, control, prop = sys.argv[1:4]
    prof = int(sys.argv[4]) if len(sys.argv) > 4 else 99
    filtro = sys.argv[5].split(",") if len(sys.argv) > 5 else None
    doc = yu.cargar(open(ruta, encoding="utf-8").read())
    for c, p, v in yu.formulas(doc):
        if c == control and p == prop:
            f = v[1:]
            res = analizar(f, prof)
            for r in sorted([x for x in res if not isinstance(x, str)], key=lambda x: x[3]):
                nivel, nombre, nargs, ini, comas, fin = r
                if filtro and nombre not in filtro:
                    continue
                linea = f.count("\n", 0, ini) + 1
                inicios = []
                for q in comas:
                    frag = f[q + 1: q + 60].strip().replace("\n", " ")
                    inicios.append(frag[:40])
                print(f"{'  ' * nivel}{nombre} L{linea} args={nargs}")
                if filtro:
                    for a in inicios:
                        print(f"{'  ' * nivel}   - {a}")
            for x in res:
                if isinstance(x, str):
                    print(x)


if __name__ == "__main__":
    main()
