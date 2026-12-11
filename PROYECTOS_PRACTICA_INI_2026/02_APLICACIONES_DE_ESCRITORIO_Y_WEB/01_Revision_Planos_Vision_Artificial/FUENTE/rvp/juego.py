"""Análisis de un juego de planos (puntos M-01 a M-08): cruces entre planos que no se ven plano por plano.

Trabaja sobre los modelos guardados (modelo.json) de los planos ya analizados, así que no reprocesa archivos.
Cada hallazgo indica el plano al que se refiere («plano») y la hoja del juego donde se marca (una hoja por plano).
"""
from __future__ import annotations

import json
import re
from collections import Counter, defaultdict

from . import ortografia
from .documento import normalizar
from .rutas import recurso
from .vision import union

DESIGNACION = r"\b(ASTM|AISI|SAE|ASME|ANSI|JIS|DIN|ISO|MONEL|QQ)\s*-?\s*((?:[A-Z]{0,2}\s*\d[\w.]*)(?:\s*/\s*[A-Z]?\d[\w.]*)*)"
UNS = r"\bUNS\s*(?:N[°O]\s*(?=\d)|NO\.?\s*(?=[A-Z]\d))?([A-Z])?\s*[°O]?\s*(\d{4,5})\b"
# número de plano: «5029-201», «E101-3», «5807-420A» y el de la Guía ACP 2025, raíz-consecutivo-disciplina-hoja
# («4005-0040-M-0003»). Sin la disciplina y la hoja, todos los planos de un juego nuevo quedaban como «4005-0040».
# Termina donde no sigue una letra o una cifra: en «5029-201_RevB.pdf» el «_» separa (con \b no se leía el número)
NUMERO_PLANO = r"[A-Z]?\d{3,5}-\d{1,4}(?:-[A-Z]{1,2}-\d{1,4})?[A-Z]?(?![A-Z0-9])"
# referencia escrita a otro plano: «SEE DRAWING 5029-201», «VER PLANO 4005-0040-M-0003.», «DWG. NO. E101-3»; también
# la escrita sin la disciplina («VER PLANO 4005-0040-0003.»), que se toma completa para decir que está mal formada
REFERENCIA_PLANO = (r"\b(?:SEE\s+(?:DRAWING|DWG\.?)|VER\s+PLANO|DWG\.?\s*N?[O°.]*|DRAWING)\s*"
                    r"([A-Z]?\s?\d{3,5}-\d{1,4}(?:-[A-Z]{1,2}-\d{1,4}|-\d{1,4})?[A-Z]?)\b")


# ------------------------------------------------------------------ utilidades sobre modelos
def numero(modelo):
    for h in modelo.get("hojas", []):
        v = h.get("datos_rotulo", {}).get("numero_plano", {}).get("valor")
        if v:
            return normalizar(v).replace(" ", "")
    m = re.search(NUMERO_PLANO, normalizar(modelo.get("nombre", "")))
    return m.group(0) if m else ""


def titulo(modelo):
    for h in modelo.get("hojas", []):
        v = h.get("datos_rotulo", {}).get("titulo", {}).get("valor")
        if v:
            return v
    return ""


def familia(num):
    """Prefijo común de la numeración y largo del consecutivo: («5029-», 3) para 5029-201 y, con la estructura de la
    Guía ACP 2025, («4005-0040-M-», 4) para 4005-0040-M-0003 (la hoja es lo que cambia dentro del juego)."""
    m = re.match(r"^(\d{3,5}-\d{1,4}-[A-Z]{1,2}-)(\d+)$", num or "") or re.match(r"^([A-Z]?\d{3,5}-)(\d+)", num or "")
    return (m.group(1), len(m.group(2))) if m else ("", 0)


def textos(modelo):
    for h in modelo.get("hojas", []):
        for t in h.get("textos", []):
            if not (len(t) > 6 and t[6]):
                yield h, t


def _es_material(texto):
    return bool(re.search(r"\bMATERIAL\b", texto) or (re.search(DESIGNACION, texto) and re.search(
        r"\b(STEEL|IRON|BRONZE|COPPER|RUBBER|ALLOY|CASTING|ACERO|HIERRO|BRONCE|COBRE|ALEACION|CAUCHO)\b", texto)))


def notas_material(modelo):
    """[(texto, caja, hoja)] de las notas de material. Una subnota («1.1 PLATES: ASTM A36») cuenta si ella o su nota
    lo son («1. MATERIALS:»): la designación suele ir en la subnota y la palabra «material» en la nota."""
    salida = []
    for h in modelo.get("hojas", []):
        for n in h.get("notas", []):
            if n.get("caja") and n["caja"][0] >= 1.0:
                continue
            for i in n.get("items", []):
                texto = normalizar(i.get("texto", ""))
                if _es_material(texto):
                    salida.append((texto, i.get("caja"), h["numero"]))
                de_material = _es_material(texto) or re.search(r"\bMATERIAL(?:ES|S)?\b", texto)
                for s in i.get("subnotas") or []:
                    sub = normalizar(s.get("texto", ""))
                    if sub and (_es_material(sub) or (de_material and re.search(DESIGNACION, sub))):
                        salida.append((sub, s.get("caja") or i.get("caja"), h["numero"]))
    return salida


def designaciones(texto):
    """{'ASTM B505', 'ASTM B584', 'AISI 4140', ...} con las listas «B505/584» separadas."""
    salida = set()
    for m in re.finditer(DESIGNACION, normalizar(texto)):
        norma = m.group(1)
        partes = [x.strip() for x in m.group(2).split("/") if x.strip()]
        letra = re.match(r"([A-Z]{0,2})", partes[0]).group(1) if partes else ""
        for x in partes:
            x = x.rstrip(".,;:")
            if not re.match(r"[A-Z]", x) and letra:
                x = letra + x
            salida.add(f"{norma} {x.replace(' ', '')}")
        if norma == "MONEL" and m.group(2):
            salida.add(f"MONEL {m.group(2).split()[0]}")
    t = normalizar(texto)
    for m in re.finditer(UNS, t):
        # «UNS N°4400» se escribe a veces por N04400: letra de la serie y cinco dígitos
        letra = m.group(1) or ("N" if re.search(r"UNS\s*N[°O]", m.group(0)) else "")
        salida.add(f"UNS {letra}{m.group(2).zfill(5)}")
    for m in re.finditer(r"\bGRADE\s+([\w-]+)", normalizar(texto)):
        salida.add(f"GRADE {m.group(1).rstrip('.,;:')}")
    for m in re.finditer(r"\bCLASS\s+([A-Z0-9]+)\b", normalizar(texto)):
        salida.add(f"CLASS {m.group(1)}")
    return salida


def _equivalencias():
    try:
        datos = json.loads(recurso("equivalencias_materiales.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    mapa = {}
    for g in datos.get("grupos", []):
        canonico = g["designaciones"][0]
        for d in g["designaciones"]:
            mapa[normalizar(d).replace(" ", "")] = normalizar(canonico).replace(" ", "")
    return mapa


def canonicas(conjunto, equiv):
    return {equiv.get(d.replace(" ", ""), d.replace(" ", "")) for d in conjunto}


# ------------------------------------------------------------------ verificaciones
class Juego:
    def __init__(self, miembros):
        """miembros: [{"nombre", "modelo", "analisis_id", "indice"}] (índice = hoja del juego, desde 1)."""
        self.miembros = miembros
        self.por_numero = {}
        for m in miembros:
            n = numero(m["modelo"])
            if n:
                self.por_numero.setdefault(n, m)
        nums = list(self.por_numero)
        conteo = Counter(familia(n) for n in nums)
        self.familia = conteo.most_common(1)[0][0] if conteo else ("", 0)
        self.equiv = _equivalencias()

    def de_familia(self, num):
        f, largo = familia(num)
        return f == self.familia[0] and largo == self.familia[1]

    def listas_planos(self):
        for m in self.miembros:
            for h in m["modelo"].get("hojas", []):
                for t in h.get("tablas", []):
                    if t.get("tipo") == "lista_planos":
                        yield m, h, t


def _h(fabrica, crit, resultado, miembro, evidencia, caja=None, **kw):
    return fabrica(crit, resultado, miembro["indice"] if miembro else 0, evidencia, caja, plano=miembro["nombre"] if miembro else "", **kw)


def m_lista_planos(j, crit, h):
    salida = []
    listas = list(j.listas_planos())
    if not listas:
        return [h(crit, "No verificable", 0, "Ninguno de los planos del juego tiene lista de planos.", certeza="No verificable")]
    # una lista puede continuar en otra tabla del mismo plano: se evalúan juntas
    por_plano = {}
    for m, hoja, t in listas:
        if m["nombre"] in por_plano:
            unida = por_plano[m["nombre"]][2]
            unida["filas"] = unida["filas"] + t["filas"]
            unida["caja"] = union([unida["caja"], t["caja"]])
        else:
            por_plano[m["nombre"]] = (m, hoja, dict(t))
    for m, hoja, t in por_plano.values():
        listados = {}
        for f in t["filas"]:
            num = normalizar(f.get("parte", "")).replace(" ", "")
            if num:
                listados[num] = f
        esperados = {n: f for n, f in listados.items() if j.de_familia(n)}
        faltan = sorted(n for n in esperados if n not in j.por_numero)
        sobran = sorted(n for n in j.por_numero if n not in listados)
        if faltan:
            salida.append(_h(h, crit, "Hallazgo", m, f"Planos de la lista que no están en el juego analizado: {', '.join(faltan)}.",
                             union([esperados[n].get("_caja") for n in faltan]), recomendacion="Agregue los planos faltantes al análisis "
                             "o confirme que no existen.", certeza="Observable"))
        if sobran:
            salida.append(_h(h, crit, "Hallazgo", m, f"Planos del juego que no aparecen en la lista: {', '.join(sobran)}.", t.get("caja"),
                             recomendacion="Actualice la lista de planos."))
        otros = sorted(n for n in listados if not j.de_familia(n))
        diferencias = []
        for n, f in esperados.items():
            miembro = j.por_numero.get(n)
            if not miembro:
                continue
            desc = normalizar(f.get("descripcion", ""))
            tit = normalizar(titulo(miembro["modelo"]))
            palabras = set(re.findall(r"[A-Z]{3,}", desc)) - {"AND", "THE", "CON", "DEL"}
            if palabras and not palabras <= set(re.findall(r"[A-Z]{3,}", tit)):
                diferencias.append((n, f.get("descripcion", ""), titulo(miembro["modelo"]), f.get("_caja"), miembro))
        for n, desc, tit, caja, miembro in diferencias:
            salida.append(_h(h, crit, "Hallazgo", m, f"{n}: la lista dice «{desc}» y el cajetín del plano «{tit}».", caja,
                             recomendacion="Unifique el título del plano en la lista y en el cajetín.", certeza="Inferencia",
                             prioridad="Baja"))
        resumen = (f"Lista «{t.get('titulo') or 'de planos'}» con {len(listados)} filas: {len(esperados)} del juego "
                   f"({j.familia[0]}…), {len(otros)} de otros planos ({', '.join(otros[:6])}{'…' if len(otros) > 6 else ''}).")
        if not (faltan or sobran or diferencias):
            salida.append(_h(h, crit, "Cumple", m, resumen + " Coincide con los planos del juego.", t.get("caja")))
        else:
            salida.append(_h(h, crit, "No verificable", m, resumen + " Los planos de otras familias no se pueden comprobar con este juego.",
                             t.get("caja"), certeza="No verificable"))
    return salida


def m_materiales(j, crit, h):
    salida = []
    revisados = 0
    for m, hoja, t in j.listas_planos():
        for f in t["filas"]:
            num = normalizar(f.get("parte", "")).replace(" ", "")
            miembro = j.por_numero.get(num)
            texto_lista = " ".join(f.get(k, "") for k in ("material", "especificacion", "observaciones"))
            de_lista = designaciones(texto_lista)
            if not miembro or not de_lista:
                continue
            notas = notas_material(miembro["modelo"])
            if not notas:
                salida.append(_h(h, crit, "No verificable", miembro, f"{num}: la lista indica «{texto_lista.strip()}» y el plano no tiene nota "
                                 "de material.", certeza="No verificable"))
                continue
            revisados += 1
            del_plano = set().union(*(designaciones(x) for x, *_ in notas))
            a, b = canonicas(de_lista, j.equiv), canonicas(del_plano, j.equiv)
            faltan = sorted(a - b)
            if not faltan:
                continue
            # números que difieren en una unidad: posible error al copiar (D2000 → D2001)
            casi = [x for x in faltan for y in b if re.sub(r"\d+$", "", x) == re.sub(r"\d+$", "", y)
                    and re.search(r"\d+$", x) and re.search(r"\d+$", y)
                    and abs(int(re.search(r"\d+$", x).group(0)) - int(re.search(r"\d+$", y).group(0))) == 1]
            texto_plano = notas[0][0][:120]
            evidencia = (f"{num}: la lista de planos indica «{texto_lista.strip()}» y el plano dice «{texto_plano}». "
                         f"No coinciden: {', '.join(faltan)}" + (" (difieren en una unidad: posible error de copia)." if casi else "."))
            salida.append(_h(h, crit, "Hallazgo", m, evidencia, f.get("_caja"),
                             recomendacion="Confirme el material correcto y corrija la lista o el plano.",
                             certeza="Observable" if casi else "Inferencia",
                             consecuencia="Compras y taller pueden recibir especificaciones distintas del mismo material.",
                             aprendizaje="La lista de planos y la nota de material deben salir de la misma fuente; si se copian "
                                         "filas, revisar que los números no se autoincrementen."))
            salida.append(_h(h, crit, "Hallazgo", miembro, f"La nota de material no coincide con la lista de planos ({j.por_numero and m['nombre']}): "
                             f"lista «{texto_lista.strip()}».", notas[0][1], recomendacion="Verifique el material.",
                             certeza="Observable" if casi else "Inferencia"))
    if not salida:
        salida.append(h(crit, "Cumple" if revisados else "No verificable", 0, f"Materiales de la lista coherentes con {revisados} plano(s) "
                        "(se usó la tabla de equivalencias, pendiente de validar)." if revisados else
                        "No hay pares lista-plano con material para comparar.",
                        certeza="Inferencia" if revisados else "No verificable"))
    return salida


def textos_con_referencias(modelo):
    """(texto, caja, leído con OCR) de cada texto de la hoja y de cada fila de tabla, nota, subnota y rótulo de vista ya
    leídos. Un PDF de Inventor escribe cada palabra aparte («VER», «PLANO», «4005-0040-M-0003.»): la referencia completa
    solo está en la fila o en la nota. Lo leído con OCR puede tener una cifra o una letra cambiada."""
    for h in modelo.get("hojas", []):
        ocr_hoja = not h.get("texto_vectorial", True)
        for t in h.get("textos", []):
            if not (len(t) > 6 and t[6]):  # [texto, caja, …, fuera, origen]: el origen desde la versión 2 del modelo
                yield t[0], t[1], (t[7] == "ocr") if len(t) > 7 and t[7] else ocr_hoja
        for tabla in h.get("tablas", []):
            for f in tabla.get("filas", []):
                yield (" ".join(str(v) for k, v in f.items() if not str(k).startswith("_")), f.get("_caja") or tabla.get("caja"),
                       ocr_hoja)
        for n in h.get("notas", []):
            if n.get("caja") and n["caja"][0] >= 1.0:
                continue  # bloque fuera de la hoja
            for i in n.get("items", []):
                yield i.get("texto", ""), i.get("caja"), ocr_hoja
                for s in i.get("subnotas") or []:
                    yield s.get("texto", ""), s.get("caja"), ocr_hoja
        for v in h.get("vistas", []):
            if not v.get("fuera"):
                yield " ".join(str(x) for x in v.get("etiqueta") or []), v.get("caja_etiqueta") or v.get("caja"), ocr_hoja


def numero_referido(r, raiz=""):
    """Número de plano de una referencia leída. Con tres grupos de cifras («5029-201-1»), en un juego numerado con la
    estructura de la Guía (``raiz`` = «4005-0040-») es un número escrito sin la disciplina y se deja entero para
    decirlo; en otro juego la última cifra es la hoja y el número es «5029-201», como se leía antes."""
    r = r.replace(" ", "")
    tres = re.fullmatch(r"([A-Z]?\d{3,5}-\d{1,4})-\d{1,4}[A-Z]?", r)
    if tres and not (raiz and r.startswith(raiz)):
        return tres.group(1)
    return r


def m_referencias(j, crit, h):
    salida, externos, internas = [], set(), set()
    # raíz y consecutivo del juego con la estructura de la Guía («4005-0040-» de «4005-0040-M-»): una referencia que los
    # comparte sin la disciplina («4005-0040-0003») está mal escrita
    raiz = re.match(r"^(\d{3,5}-\d{1,4}-)[A-Z]{1,2}-$", j.familia[0] or "")
    raiz = raiz.group(1) if raiz else ""
    for m in j.miembros:
        faltan, mal_formadas = defaultdict(list), defaultdict(list)
        for texto, caja, ocr in textos_con_referencias(m["modelo"]):
            for r in re.findall(REFERENCIA_PLANO, normalizar(texto)):
                r = numero_referido(r, raiz)
                if r in j.por_numero:
                    internas.add(r)
                    continue
                if j.de_familia(r):
                    faltan[r].append((caja, ocr))
                elif raiz and r.startswith(raiz) and re.fullmatch(r"\d{3,5}-\d{1,4}-\d{1,4}", r):
                    mal_formadas[r].append((caja, ocr))
                else:
                    externos.add(r)

        def certeza(lecturas):  # leída solo con OCR, una cifra o letra cambiada daría el mismo hallazgo
            return "Inferencia" if all(ocr for _, ocr in lecturas) else "Observable"
        for r, lecturas in faltan.items():
            salida.append(_h(h, crit, "Hallazgo", m, f"Referencia al plano {r}, que no está en el juego analizado.",
                             union([c for c, _ in lecturas]), recomendacion="Verifique el número o agregue el plano al juego.",
                             certeza=certeza(lecturas)))
        for r, lecturas in mal_formadas.items():
            salida.append(_h(h, crit, "Hallazgo", m, f"Referencia al plano «{r}», sin la disciplina: los planos del juego se numeran "
                             f"{j.familia[0]}… (raíz-consecutivo-disciplina-hoja).", union([c for c, _ in lecturas]),
                             recomendacion="Corrija el número del plano referenciado.", certeza=certeza(lecturas), prioridad="Baja"))
    if externos:
        salida.append(h(crit, "No verificable", 0, f"Referencias a planos fuera del juego (no comprobables): "
                        f"{', '.join(sorted(externos)[:20])}.", certeza="No verificable"))
    elif internas and not salida:  # con referencias faltantes o mal escritas no se dice que las referencias cumplen
        salida.append(h(crit, "Cumple", 0, f"Las referencias a otros planos apuntan a planos del juego ({', '.join(sorted(internas)[:20])}).",
                        certeza="Observable"))
    elif not salida:  # sin referencias leídas no se comprobó nada: no se dice que cumple
        salida.append(h(crit, "No verificable", 0, "No se leyeron referencias a otros planos («VER PLANO …», «SEE DRAWING …»).",
                        certeza="No verificable"))
    return salida


def _rev_nombre(nombre):
    from .reglas_dm import revision_en_nombre
    return revision_en_nombre(nombre)


def m_revisiones(j, crit, h):
    salida = []
    vacias = []
    con_dato = 0  # planos con revisión en el nombre o en la tabla: sin ninguno no hay nada que comparar
    for m in j.miembros:
        en_nombre = _rev_nombre(m["nombre"])
        revs = [r.get("revision") for hoja in m["modelo"].get("hojas", []) for r in hoja.get("revisiones", [])]
        con_dato += bool(en_nombre or revs)
        if en_nombre and not revs:
            vacias.append(f"{numero(m['modelo']) or m['nombre']} (rev. {en_nombre})")
        elif en_nombre and revs and en_nombre.lstrip("0") != str(revs[-1]).lstrip("0"):
            salida.append(_h(h, crit, "Hallazgo", m, f"Nombre del archivo con revisión {en_nombre} y última revisión de la tabla {revs[-1]}."))
    if vacias:
        salida.append(h(crit, "Hallazgo", 0, f"{len(vacias)} plano(s) con revisión en el nombre del archivo y tabla de revisiones vacía: "
                        f"{', '.join(vacias)}.", recomendacion="Registre las revisiones en la tabla o aclare qué indica el sufijo.",
                        certeza="Inferencia"))
    if not salida and not con_dato:
        return [h(crit, "No verificable", 0, "Ningún plano trae la revisión en el nombre del archivo ni filas en su tabla de "
                  "revisiones: no hay nada que comparar.", certeza="No verificable")]
    return salida or [h(crit, "Cumple", 0, "Revisiones coherentes entre nombre de archivo y tabla.")]


def m_cajetin(j, crit, h):
    """Las palabras del título comunes a casi todo el juego (el nombre del proyecto) deben estar en cada plano."""
    salida = []
    palabras = {}
    for m in j.miembros:
        t = titulo(m["modelo"])
        if t:  # el proyecto va en las primeras líneas del título
            palabras[m["nombre"]] = set(re.findall(r"[A-Z0-9]{3,}", normalizar(" ".join(t.split(" / ")[:2]))))
    if len(palabras) < 3:
        return [h(crit, "No verificable", 0, "Pocos planos para comparar el cajetín.", certeza="No verificable")]
    conteo = Counter(p for ps in palabras.values() for p in ps)
    comunes = {p for p, n in conteo.items() if n >= 0.8 * len(palabras)}
    if not comunes:  # títulos sin palabras comunes (mal leídos o de proyectos distintos): no hay proyecto que comparar
        return [h(crit, "No verificable", 0, f"Los títulos leídos de {len(palabras)} planos no comparten un nombre de proyecto: "
                  "no se puede comparar el cajetín.", certeza="No verificable")]
    for m in j.miembros:
        ps = palabras.get(m["nombre"])
        if ps is None:
            continue
        faltan = sorted(comunes - ps)
        if faltan:
            caja = next((hh.get("datos_rotulo", {}).get("titulo", {}).get("caja") for hh in m["modelo"]["hojas"]), None)
            salida.append(_h(h, crit, "Hallazgo", m, f"El cajetín dice «{titulo(m['modelo'])}» y no incluye {', '.join(faltan)}, "
                             f"que está en el resto del juego.", caja, recomendacion="Unifique el nombre del proyecto en el cajetín.",
                             certeza="Observable"))
    return salida or [h(crit, "Cumple", 0, f"Nombre de proyecto coherente en {len(palabras)} plano(s): {' '.join(sorted(comunes))}.")]


def m_autoincremento(j, crit, h):
    salida = []
    columnas = ("material", "especificacion", "observaciones")
    pares = 0  # filas vecinas con material, especificación u observaciones en las dos: sin ninguna no se dice que cumple
    for m in j.miembros:
        for hoja in m["modelo"].get("hojas", []):
            for t in hoja.get("tablas", []):
                filas = t.get("filas", [])
                for a, b in zip(filas, filas[1:]):
                    hallados = []
                    for k in columnas:
                        va, vb = normalizar(a.get(k, "")), normalizar(b.get(k, ""))
                        if not va or not vb:
                            continue
                        pares += 1
                        if va == vb:
                            continue
                        if re.search(r"\b(SEE|VER|NOTE|NOTA|ASSEMBLY|ENSAMBLE|DRAWING|DWG|PLANO|HOJA|SHEET|WT|PESO|LB)\b", va):
                            continue  # referencias y pesos: los números consecutivos son normales
                        ta, tb = re.split(r"(\d+)", va), re.split(r"(\d+)", vb)
                        if len(ta) != len(tb):
                            continue
                        dif = [(x, y) for x, y in zip(ta, tb) if x != y]
                        if dif and all(x.isdigit() and y.isdigit() and int(y) - int(x) == 1 for x, y in dif):
                            hallados.append(f"«{a.get(k)}» → «{b.get(k)}»")
                    if hallados:
                        salida.append(_h(h, crit, "Hallazgo", m, f"Ítems {a.get('item', '?')} y {b.get('item', '?')}: " + "; ".join(hallados) +
                                         ". Valores consecutivos que difieren en una unidad: posible arrastre de celdas al copiar.",
                                         union([a.get("_caja"), b.get("_caja")]), recomendacion="Verifique la especificación correcta "
                                         "de cada fila.", certeza="Inferencia",
                                         consecuencia="Una especificación inexistente o equivocada llega a compras."))
    if not salida and not pares:
        return [h(crit, "No verificable", 0, "No se leyeron tablas con material, especificación u observaciones en filas vecinas "
                  "para comparar.", certeza="No verificable")]
    return salida or [h(crit, "Cumple", 0, f"Sin valores autoincrementados en las tablas ({pares} pares de valores vecinos "
                        "comparados).", certeza="Inferencia")]


def muestra_item(modelo, item):
    """El plano referenciado muestra el ítem en una vista con su número delante del título («24. MARCO», «6A. y 7A.
    POSTE») o detalla sus piezas en su propia lista con subítems de ese número («24A», «24B»). Así se reconoce un plano
    de detalle de varias piezas (formato ACP 2025: un título general para varios ítems) aunque su título no repita el
    nombre de cada una."""
    from .partes import pieza_de_vista
    item = normalizar(str(item or "")).strip(" .")
    if not item:
        return False
    for h in modelo.get("hojas", []):
        for v in h.get("vistas", []):
            pieza = v["pieza"] if "pieza" in v else pieza_de_vista(v)  # modelos anteriores: del título guardado
            if item in normalizar(pieza or "").split(" Y "):
                return True
        for t in h.get("tablas", []):
            if t.get("tipo") == "lista_partes" and any(re.fullmatch(rf"{re.escape(item)}[A-Z]{{1,2}}", normalizar(str(f.get("item") or "")))
                                                       for f in t.get("filas", [])):
                return True
    return False


def m_partes(j, crit, h):
    salida = []
    comparadas = []  # ítems que remiten a un plano del juego: sin ninguno no se dice que las listas coinciden
    for m in j.miembros:
        for hoja in m["modelo"].get("hojas", []):
            for t in hoja.get("tablas", []):
                if t.get("tipo") != "lista_partes":
                    continue
                for f in t.get("filas", []):
                    texto = normalizar(" ".join(str(v) for k, v in f.items() if k != "_caja"))
                    r = re.search(r"\b(?:SEE\s+DRAWING|VER\s+PLANO)\s+([A-Z]?\s?\d{3,5}-\d{1,4}(?:-[A-Z]{1,2}-\d{1,4})?[A-Z]?)\b",
                                  texto)
                    if not r:
                        continue
                    miembro = j.por_numero.get(r.group(1).replace(" ", ""))
                    if not miembro:
                        continue
                    comparadas.append(f.get("item") or "?")
                    if muestra_item(miembro["modelo"], f.get("item")):
                        continue  # el plano tiene la vista o la lista de esa pieza
                    nombre = normalizar(f.get("parte", ""))
                    tit = normalizar(titulo(miembro["modelo"]))
                    palabras = set(re.findall(r"[A-Z]{3,}", nombre)) - {"AND", "THE"}
                    if palabras and not palabras <= set(re.findall(r"[A-Z]{3,}", tit)):
                        salida.append(_h(h, crit, "Hallazgo", m, f"Ítem {f.get('item')}: «{f.get('parte')}» remite a {r.group(1)}, cuyo cajetín "
                                         f"dice «{titulo(miembro['modelo'])}».", f.get("_caja"), recomendacion="Unifique la denominación.",
                                         certeza="Inferencia", prioridad="Baja"))
    if not salida and not comparadas:
        return [h(crit, "No verificable", 0, "Ninguna fila de las listas de partes remite a otro plano del juego analizado "
                  "(«VER PLANO …», «SEE DRAWING …»).", certeza="No verificable")]
    return salida or [h(crit, "Cumple", 0, f"Las listas de partes coinciden con los planos referenciados ({len(comparadas)} ítems "
                        "comparados).", certeza="Inferencia")]


def m_ortografia(j, crit, h):
    if not ortografia.disponible():
        return [h(crit, "No verificable", 0, "Diccionarios no disponibles.", certeza="No verificable")]
    por_palabra = defaultdict(set)
    nombres = {w for m in j.miembros for hh in m["modelo"].get("hojas", [])
               for k in ("disenado", "dibujado", "verificado", "revisado", "presentado", "aprobado")
               for w in re.findall(r"[A-Za-zÁÉÍÓÚÑ]+", hh.get("datos_rotulo", {}).get(k, {}).get("valor", ""))}
    for m in j.miembros:
        for hoja, t in textos(m["modelo"]):
            for palabra, sugerida in ortografia.errores(t[0], nombres):
                por_palabra[(palabra.upper(), sugerida.upper())].add(numero(m["modelo"]) or m["nombre"])
    repetidos = {k: v for k, v in por_palabra.items() if len(v) >= 2}
    if not repetidos:
        return [h(crit, "Cumple", 0, "Sin errores ortográficos repetidos entre planos.", certeza="Inferencia")]
    return [h(crit, "Hallazgo", 0, f"«{p}» → ¿«{s}»? en {len(v)} planos ({', '.join(sorted(v)[:12])}{'…' if len(v) > 12 else ''}). "
              "Un error repetido suele venir de la plantilla.", recomendacion="Corrija la plantilla y los planos afectados.",
              certeza="Inferencia") for (p, s), v in sorted(repetidos.items(), key=lambda x: -len(x[1]))]


VERIFICACIONES = {
    "juego_lista_planos": m_lista_planos, "juego_materiales": m_materiales, "juego_referencias": m_referencias,
    "juego_revisiones": m_revisiones, "juego_cajetin": m_cajetin, "juego_autoincremento": m_autoincremento,
    "juego_partes": m_partes, "juego_ortografia": m_ortografia,
}


def ejecutar(miembros, criterios, fabrica):
    j = Juego(miembros)
    salida = []
    for c in criterios:
        fn = VERIFICACIONES.get(c["tipo"])
        if fn:
            try:
                salida += fn(j, c, fabrica)
            except Exception as exc:
                salida.append(fabrica(c, "No verificable", 0, f"Error interno en la verificación: {exc}", certeza="No verificable"))
    return salida, j
