"""Utilidades para editar y validar pantallas YAML de Power Apps sin reformatearlas."""
import re
import sys

import yaml


class Cargador(yaml.SafeLoader):
    """SafeLoader que acepta '=' como texto (YAML 1.1 lo trata como etiqueta 'value')."""


Cargador.add_constructor("tag:yaml.org,2002:value", lambda l, n: l.construct_scalar(n))


def cargar(texto):
    return yaml.load(texto, Loader=Cargador)


def reemplazar(texto, cambios, nombre="archivo"):
    """Aplica (viejo, nuevo) en orden; cada 'viejo' debe aparecer exactamente una vez."""
    for i, (viejo, nuevo) in enumerate(cambios, 1):
        n = texto.count(viejo)
        if n != 1:
            raise SystemExit(f"[{nombre}] cambio {i}: el texto a reemplazar aparece {n} veces:\n{viejo[:300]}")
        texto = texto.replace(viejo, nuevo)
    return texto


def controles(doc):
    """Devuelve lista (nombre, tipo, ruta) de todos los controles de un documento Screens:."""
    salida = []

    def rec(nodos, ruta):
        for item in nodos or []:
            for nombre, cuerpo in item.items():
                salida.append((nombre, (cuerpo or {}).get("Control"), ruta + [nombre]))
                rec((cuerpo or {}).get("Children"), ruta + [nombre])

    for pantalla, cuerpo in (doc.get("Screens") or {}).items():
        salida.append((pantalla, "Screen", [pantalla]))
        rec(cuerpo.get("Children"), [pantalla])
    return salida


def formulas(doc):
    """Itera (control, propiedad, formula) de todas las propiedades."""
    def rec(nodos):
        for item in nodos or []:
            for nombre, cuerpo in item.items():
                for p, v in ((cuerpo or {}).get("Properties") or {}).items():
                    yield nombre, p, v
                yield from rec((cuerpo or {}).get("Children"))

    for pantalla, cuerpo in (doc.get("Screens") or {}).items():
        for p, v in (cuerpo.get("Properties") or {}).items():
            yield pantalla, p, v
        yield from rec(cuerpo.get("Children"))


def quitar_comentarios_y_cadenas(f):
    """Quita cadenas "..." y comentarios // y /* */ de una fórmula para contar paréntesis."""
    out, i, n = [], 0, len(f)
    while i < n:
        c = f[i]
        if c == '"':
            i += 1
            while i < n:
                if f[i] == '"' and i + 1 < n and f[i + 1] == '"':
                    i += 2
                    continue
                if f[i] == '"':
                    break
                i += 1
            out.append('""')
            i += 1
            continue
        if c == "'":
            j = f.find("'", i + 1)
            out.append("'x'")
            i = (j + 1) if j > 0 else n
            continue
        if f.startswith("//", i):
            j = f.find("\n", i)
            i = n if j < 0 else j
            continue
        if f.startswith("/*", i):
            j = f.find("*/", i + 2)
            i = n if j < 0 else j + 2
            continue
        out.append(c)
        i += 1
    return "".join(out)


def validar(texto, nombre="archivo", nombres_externos=()):
    """Valida sintaxis YAML, nombres únicos, '=' inicial y balance de paréntesis/llaves/corchetes."""
    problemas = []
    doc = cargar(texto)
    ctr = controles(doc)
    vistos = {}
    for n, t, r in ctr:
        if n in vistos:
            problemas.append(f"Nombre de control duplicado: {n}")
        vistos[n] = t
    for c, p, v in formulas(doc):
        if not isinstance(v, str):
            problemas.append(f"{c}.{p}: valor no es texto ({type(v).__name__})")
            continue
        if not v.startswith("="):
            problemas.append(f"{c}.{p}: no empieza con '='")
            continue
        s = quitar_comentarios_y_cadenas(v[1:])
        for a, b in ("()", "{}", "[]"):
            if s.count(a) != s.count(b):
                problemas.append(f"{c}.{p}: '{a}' {s.count(a)} vs '{b}' {s.count(b)}")
    return doc, ctr, problemas


if __name__ == "__main__":
    for ruta in sys.argv[1:]:
        t = open(ruta, encoding="utf-8").read()
        _, ctr, prob = validar(t, ruta)
        print(f"{ruta}: {len(ctr)} controles, {len(prob)} problemas")
        for p in prob:
            print("   -", p)


def validar_esquema(doc, ruta_esquema="D:/ClaudeTemp/OPPS-final/esquema/pa_schema.json"):
    """Valida el documento contra el esquema oficial pa.yaml v3.0. Devuelve lista de errores."""
    import jsonschema
    esquema = cargar(open(ruta_esquema, encoding="utf-8").read())
    v = jsonschema.Draft7Validator(esquema)
    return [f"{'/'.join(str(x) for x in e.absolute_path)}: {e.message[:200]}" for e in v.iter_errors(doc)]
