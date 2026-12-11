"""Lectura de PDF reales frente a su verdad (pruebas/verdad/*.json): qué lee la aplicación de cada parte del plano.

La verdad se transcribió a mano del texto y de recortes ampliados de cada PDF (ver pruebas/verdad/LEEME.md), sin revisión
del senior. Para cada PDF se mide, parte por parte:
- cajetín: campos iguales (número, título por palabras, escala, fecha, nombres, hoja, tamaño, revisión);
- revisiones, lista de partes, tablas y notas (número y texto);
- tolerancia general, vistas (título y escala), cotas (las de la verdad que la aplicación leyó igual, y las que leyó
  de más), globos, zonas del marco, símbolos (proyección y falsos marcos o soldaduras) y unidades.
Uso: py -3.12 pruebas\\probar_reales.py [filtro] [--detalle] [--json salida.json] [--verdad carpeta [--reales carpeta]]
  Cada PDF de la verdad sin su JSON se omite. Se miden también los responsables de cada revisión, las subnotas y, en
  los planos cuya verdad no trae cotas, las cotas que se leyeron de más.
"""
import difflib
import json
import re
import sys
import tempfile
from collections import Counter
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from rvp import documento, reglas_dm  # noqa: E402
from rvp.documento import normalizar  # noqa: E402
from rvp.rutas import CONFIG_PREDETERMINADA  # noqa: E402

REALES = RAIZ / "pruebas" / "reales"
VERDAD = RAIZ / "pruebas" / "verdad"
PERSONAS = ("disenado", "dibujado", "revisado", "presentado", "aprobado")
PARTES = ("cajetin", "revisiones", "responsables", "lista_partes", "tablas", "notas", "tolerancia", "vistas", "escalas",
          "cotas", "globos", "zonas", "simbolos", "unidades")
# escala de una vista que dice que no está a escala, escrita de cualquiera de estas formas (normalizada con n())
SIN_ESCALA = {"SINESCALA", "N.T.S", "NTS", "NOTTOSCALE", "NONE", "N/A", "NA", "S/E", "SE"}


def n(v):
    """Normaliza para comparar: mayúsculas sin tildes, sin espacios ni puntuación suelta; ⌀ y Ø iguales."""
    v = normalizar(str(v or "")).replace("Ø", "⌀").replace("∅", "⌀").replace("+/-", "±").replace("''", '"')
    v = re.sub(r"[\s_]+", "", v).strip(".,;:")
    # tolerancia apilada: «+0.008/-0.003» (aplicación) y «+0.008 -0.003» (verdad) son el mismo dato
    return re.sub(r"(?<=\d)/(?=[+-]\d|[+-]\.\d)", "", v)


def palabras(v):
    return set(re.findall(r"[A-Z0-9]{2,}", normalizar(str(v or ""))))


def parecido(a, b):
    return difflib.SequenceMatcher(None, n(a), n(b)).ratio()


def escala(v):
    """Escala normalizada sin el rótulo del principio («SCALE: 1:5» → «1:5»; «SIN ESCALA» queda igual)."""
    return re.sub(r"^(SCALE|ESCALA):?", "", n(v))


def sin_escala(v):
    return escala(v) in SIN_ESCALA


def emparejar(verdad, leidas, puntaje):
    """Empareja uno a uno cada elemento de la verdad con una lectura distinta, de mayor a menor puntaje (None = no
    empareja). Así dos vistas de título parecido no cuentan con la misma lectura."""
    pares = sorted(((s, i, j) for i, v in enumerate(verdad) for j, x in enumerate(leidas)
                    if (s := puntaje(v, x)) is not None), key=lambda t: (-t[0], t[1], t[2]))
    asignadas, usadas = {}, set()
    for _, i, j in pares:
        if i not in asignadas and j not in usadas:
            asignadas[i] = j
            usadas.add(j)
    return asignadas


def nombres(v):
    """Nombres de personas de un texto o una lista («A.GERDES, M. CARNEY» → {AGERDES, MCARNEY})."""
    partes = v if isinstance(v, (list, tuple)) else re.split(r"[,;/]", str(v or ""))
    return {n(p) for p in partes if n(p)}


def leer(pdf, config, numero_hoja=1):
    """Lee la hoja «numero_hoja» (1 = la primera) del PDF; un PDF de varias hojas tiene una verdad por hoja, con la clave
    «hoja» («25119 Yoke Panquiaco hoja 2.json»)."""
    tmp = Path(tempfile.mkdtemp(prefix="rvp_reales_"))
    doc = documento.cargar(pdf, tmp, config, lambda t: None)
    ctx = reglas_dm.ContextoDM(doc, {}, config)
    hoja = doc.hojas[numero_hoja - 1]
    reglas_dm.preparar_hoja(ctx, hoja)
    zonas = reglas_dm.rotulos_zona(hoja) if hasattr(reglas_dm, "rotulos_zona") else (set(), set())
    return doc, ctx, hoja, zonas


def puntuar(verdad, doc, ctx, hoja, zonas, detalle):
    p, notas_det = {}, []

    def anotar(parte, texto):
        if detalle:
            notas_det.append(f"      [{parte}] {texto}")

    # ---------------- cajetín
    caj = verdad.get("cajetin", {})
    leido = {k: (v or {}).get("valor", "") for k, v in hoja.datos_rotulo.items()}
    total = ok = 0
    for k in ("numero_plano", "escala", "fecha", "hoja", "tamano", "revision", "proyecto") + PERSONAS:
        esperado = caj.get(k) or ""
        if not esperado or esperado in ("(firma)",):
            continue
        total += 1
        bien = n(esperado) == n(leido.get(k)) or (k == "proyecto" and palabras(esperado) <= palabras(leido.get(k, "")))
        ok += bien
        if not bien:
            anotar("cajetín", f"{k}: verdad {esperado!r} · leído {leido.get(k, '')!r}")
    verificados = [v for v in (caj.get("verificado") or []) if v and v != "(firma)"]
    if verificados:
        total += 1
        bien = n(leido.get("verificado")) in {n(v) for v in verificados}
        ok += bien
        if not bien:
            anotar("cajetín", f"verificado: verdad {verificados} · leído {leido.get('verificado', '')!r}")
    titulo = " ".join(caj.get("titulo") or [])
    if titulo:
        pv, pl = palabras(titulo), palabras(leido.get("titulo", ""))
        validas = pv | palabras(caj.get("proyecto", ""))  # el renglón del proyecto puede ir o no en el título
        total += 1
        frac = len(pv & pl) / max(1, len(pv))
        extra = len(pl - validas) / max(1, len(pl))
        ok += max(0.0, frac - 0.5 * extra)
        if frac < 1 or extra:
            anotar("cajetín", f"título: verdad {titulo!r} · leído {leido.get('titulo', '')!r}")
    p["cajetin"] = (ok, total)

    # ---------------- revisiones
    filas = verdad.get("revisiones") or []
    if filas:
        leidas = hoja.revisiones or []
        ok = ok_resp = total_resp = 0
        for f in filas:
            m = next((r for r in leidas if n(r.get("revision")) == n(f.get("rev"))
                      and (not f.get("fecha") or n(r.get("fecha")) == n(f.get("fecha")))), None)
            ok += bool(m)
            if not m:
                anotar("revisiones", f"fila {f.get('rev')!r} {f.get('fecha')!r} {f.get('descripcion', '')[:40]!r} no leída")
            esperados = nombres(f.get("responsables"))
            if esperados:  # los responsables de cada revisión (iniciales o nombres de la fila)
                total_resp += 1
                leidos = nombres((m or {}).get("responsables"))
                ok_resp += len(esperados & leidos) / len(esperados)
                if esperados - leidos:
                    anotar("responsables", f"revisión {f.get('rev')!r}: verdad {sorted(esperados)} · leídos {sorted(leidos)}")
        p["revisiones"] = (ok, len(filas))
        if total_resp:
            p["responsables"] = (ok_resp, total_resp)

    # ---------------- lista de partes
    items = verdad.get("lista_partes") or []
    if items:
        leidos = [f for t in hoja.tablas if t["tipo"] == "lista_partes" for f in t.get("filas", [])]
        ok = 0
        for it in items:
            m = next((f for f in leidos if n(f.get("item")) == n(it.get("item")) and
                      (not it.get("descripcion") or parecido(f.get("descripcion", ""), it["descripcion"]) > 0.6)), None)
            ok += bool(m)
            if not m:
                anotar("lista_partes", f"ítem {it.get('item')!r} {it.get('descripcion', '')[:40]!r} no leído")
        p["lista_partes"] = (ok, len(items))

    # ---------------- otras tablas
    tablas = verdad.get("tablas") or []
    if tablas:
        leidas = [t for t in hoja.tablas if t["tipo"] not in ("revisiones",)]
        ok = 0
        for t in tablas:
            filas_v = len(t.get("filas") or [])
            m = max(leidas, key=lambda x: len(palabras(t.get("titulo", "")) & palabras(x.get("titulo", ""))) + 0.01 * len(x.get("filas", [])),
                    default=None)
            bien = bool(m) and abs(len(m.get("filas", [])) - filas_v) <= max(1, filas_v // 5)
            ok += bien
            if not bien:
                anotar("tablas", f"tabla {t.get('titulo', '')[:50]!r} ({filas_v} filas) no leída como tabla")
        p["tablas"] = (ok, len(tablas))

    # ---------------- notas
    notas = verdad.get("notas") or []
    if notas:
        leidas = [(i["numero"], i["texto"]) for b in hoja.notas for i in b.get("items", [])]
        leidas += [(s["numero"], s["texto"]) for b in hoja.notas for i in b.get("items", []) for s in i.get("subnotas", [])]
        ok = 0
        for nt in notas:
            numero = str(nt.get("numero")).strip(" .")  # «1», «1.1»: numeración simple o jerárquica
            m = next((t for num, t in leidas if str(num).strip(" .") == numero and parecido(t, nt.get("texto", "")) >= 0.8), None)
            ok += bool(m)
            if not m:
                cerca = next((t for num, t in leidas if str(num).strip(" .") == numero), "")
                anotar("notas", f"nota {nt.get('numero')}: verdad {nt.get('texto', '')[:60]!r} · leída {cerca[:60]!r}")
        p["notas"] = (ok, len(notas))

    # ---------------- tolerancia general
    tol = verdad.get("tolerancia_general") or ""
    if tol:
        leida = (hoja.tolerancias or {}).get("texto", "")
        frac = len(palabras(tol) & palabras(leida)) / max(1, len(palabras(tol)))
        p["tolerancia"] = (frac, 1)
        if frac < 1:
            anotar("tolerancia", f"verdad {tol[:80]!r} · leída {leida[:80]!r}")

    # ---------------- vistas y escalas
    vistas = [v for v in (verdad.get("vistas") or []) if v.get("titulo")]
    if vistas:
        leidas = [v for v in hoja.vistas if not v.get("fuera")]

        def puntaje_vista(v, x):
            pv = palabras(v["titulo"])
            pl = palabras(" ".join(x.get("etiqueta") or [x.get("nombre", "")]))
            comun = len(pv & pl)
            if not pv or comun < 0.8 * len(pv):
                return None
            # mejor la lectura sin palabras de más; con el mismo título (dos «Filler Ring B: Vista Frontal»), la que
            # tiene la misma escala
            misma_escala = bool(v.get("escala")) and escala(x.get("escala_texto")) == escala(v["escala"])
            return comun / len(pv) - 0.01 * len(pl - pv) + 0.001 * misma_escala

        pares = emparejar(vistas, leidas, puntaje_vista)
        ok = ok_esc = total_esc = 0
        for i, v in enumerate(vistas):
            m = leidas[pares[i]] if i in pares else None
            ok += bool(m)
            if not m:
                anotar("vistas", f"vista {v['titulo']!r} no reconocida")
            if v.get("escala"):
                total_esc += 1
                bien = bool(m) and (escala(m.get("escala_texto")) == escala(v["escala"]) or
                                    (sin_escala(v["escala"]) and (m.get("sin_escala") or sin_escala(m.get("escala_texto")))))
                ok_esc += bien
                if m and not bien:
                    anotar("escalas", f"vista {v['titulo']!r}: escala verdad {v['escala']!r} · leída {m.get('escala_texto')!r}")
        p["vistas"] = (ok, len(vistas))
        if total_esc:
            p["escalas"] = (ok_esc, total_esc)

    # ---------------- cotas
    cotas = Counter(n(c["texto"]) for c in (verdad.get("cotas") or []) if c.get("texto"))
    if cotas or "cotas" in verdad:  # una verdad sin cotas (diagrama, plano de ubicación) mide solo las de más
        leidas = Counter(n(c["texto"]) for c in hoja.cotas if not c.get("fuera"))
        bien = sum((cotas & leidas).values())
        if cotas:
            p["cotas"] = (bien, sum(cotas.values()))
        p["cotas_de_mas"] = (sum((leidas - cotas).values()), max(1, sum(leidas.values())))
        faltan, sobran = cotas - leidas, leidas - cotas
        if faltan:
            anotar("cotas", f"faltan {sum(faltan.values())}: {sorted(faltan.elements())[:20]}")
        if sobran:
            anotar("cotas", f"de más {sum(sobran.values())}: {sorted(sobran.elements())[:20]}")

    # ---------------- globos
    globos = Counter(n(g.get("numero")) for g in (verdad.get("globos") or []) if g.get("numero"))
    if globos:
        leidos = Counter(n(g.get("numero")) for g in hoja.globos)
        p["globos"] = (sum((globos & leidos).values()), sum(globos.values()))
        if globos - leidos:
            anotar("globos", f"faltan {sorted((globos - leidos).elements())}; leídos {sorted(leidos.elements())}")

    # ---------------- zonas
    z = verdad.get("zonas") or {}
    if z.get("letras") or z.get("numeros"):
        letras_v = set(z.get("letras", "").replace(",", "").replace(" ", ""))
        numeros_v = set(re.findall(r"\d+", z.get("numeros", "")))
        letras_l, numeros_l = zonas
        total = len(letras_v) + len(numeros_v)
        p["zonas"] = (len(letras_v & set(letras_l)) + len(numeros_v & set(numeros_l)), total)
        if (letras_v - set(letras_l)) or (numeros_v - set(numeros_l)):
            anotar("zonas", f"verdad {sorted(letras_v)} {sorted(numeros_v, key=int)} · leídas {sorted(letras_l)} {sorted(numeros_l)}")

    # ---------------- símbolos: proyección y falsos marcos GD&T o soldaduras
    s = verdad.get("simbolos") or {}
    tipos = Counter(x["tipo"] for x in hoja.simbolos)
    proy = next((x.get("angulo") for x in hoja.simbolos if x["tipo"] == "proyeccion"), None) or "ninguno"
    esperado = (s.get("proyeccion") or "ninguno").split("|")[0].strip()
    puntos, total = 0, 0
    total += 1
    puntos += proy == esperado
    if proy != esperado:
        anotar("símbolos", f"proyección verdad {esperado} · leída {proy}")
    for clave, tipo in (("marcos_gdt", "marco_gdt"), ("soldaduras", "soldadura"), ("simbolos_dato", "simbolo_dato")):
        v, l = int(s.get(clave) or 0), tipos.get(tipo, 0)
        total += 1
        puntos += (v == 0 and l == 0) or (v > 0 and l > 0 and abs(v - l) <= max(1, v // 3))
        if (v == 0) != (l == 0) or (v and abs(v - l) > max(1, v // 3)):
            anotar("símbolos", f"{clave}: verdad {v} · leídos {l}")
    p["simbolos"] = (puntos, total)

    # ---------------- unidades
    u = (verdad.get("unidades") or "").split("|")[0].strip()
    if u in ("mm", "in"):
        leida = ctx.unidades.get(hoja.numero) or ""
        p["unidades"] = (int(leida == u), 1)
        if leida != u:
            anotar("unidades", f"verdad {u} · leídas {leida or 'sin determinar'}")
    return p, notas_det


def _opcion(nombre):
    return sys.argv[sys.argv.index(nombre) + 1] if nombre in sys.argv[:-1] else None


def main():
    global REALES, VERDAD
    detalle = "--detalle" in sys.argv
    salida_json = _opcion("--json")
    if _opcion("--verdad"):  # otra carpeta de verdad y PDF (por ejemplo un juego de control que no se usa para ajustar)
        VERDAD = Path(_opcion("--verdad")).resolve()
        REALES = Path(_opcion("--reales") or VERDAD.parent / "reales").resolve()
    valores = {salida_json, _opcion("--verdad"), _opcion("--reales")}
    args = [a for a in sys.argv[1:] if not a.startswith("--") and a not in valores]
    filtro = args[0] if args else ""
    config = json.loads(json.dumps(CONFIG_PREDETERMINADA))
    config.update({"dpi_render": 150})
    tot = {k: [0.0, 0] for k in PARTES + ("cotas_de_mas",)}
    informe = {}
    for ruta_verdad in sorted(VERDAD.glob("*.json")):
        if ruta_verdad.name == "PLANTILLA.json" or filtro.lower() not in ruta_verdad.stem.lower():
            continue
        verdad = json.loads(ruta_verdad.read_text(encoding="utf-8"))
        pdf = REALES / verdad.get("archivo", ruta_verdad.stem + ".pdf")
        if not pdf.exists():
            pdf = REALES / (ruta_verdad.stem + ".pdf")
        if not pdf.exists():
            print(f"{ruta_verdad.stem}: falta el PDF")
            continue
        doc, ctx, hoja, zonas = leer(pdf, config, int(verdad.get("hoja") or 1))
        p, det = puntuar(verdad, doc, ctx, hoja, zonas, detalle)
        nombre = ruta_verdad.stem if verdad.get("hoja") else pdf.stem  # una verdad por hoja del mismo PDF
        informe[nombre] = {k: list(v) for k, v in p.items()}
        partes = "  ".join(f"{k} {v[0]:g}/{v[1]}" for k, v in p.items() if k != "cotas_de_mas")
        de_mas = p.get("cotas_de_mas", (0, 0))[0]
        print(f"{nombre[:34]:34} {partes}" + (f"  (cotas de más {de_mas:g})" if de_mas else ""), flush=True)
        for linea in det:
            print(linea)
        for k, (a, b) in p.items():
            tot[k][0] += a
            tot[k][1] += b
    print("\nTOTAL por parte (lo leído igual que la verdad):")
    for k in PARTES:
        a, b = tot[k]
        if b:
            print(f"  {k:13} {a:6.1f}/{b:<5} {a / b:6.1%}")
    a, b = tot["cotas_de_mas"]
    if b:
        print(f"  cotas de más  {a:6.0f}/{b:<5} {a / b:6.1%} de las leídas")
    if salida_json:
        Path(salida_json).write_text(json.dumps({"por_pdf": informe, "total": tot}, ensure_ascii=False, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
