"""Orquestación del análisis: carga, modelo del plano, verificaciones, IA opcional, registro y análisis de juegos."""
from __future__ import annotations

import json
import shutil
import time
from dataclasses import asdict
from pathlib import Path

from . import criterios as cr
from . import contraste, documento, ia, juego, marcas, modelo_plano, referencia, reglas_dm, simbolos, verificacion, vision
from . import partes as partes_plano
from .datos import BaseDatos, ahora
from .extraccion import CAMPOS
from .modelos import PRIORIDADES, resumen
from .rutas import carpeta_datos, usuario_actual

ORDEN_RESULTADO = {"Hallazgo": 0, "No verificable": 1, "No aplica": 2, "Cumple": 3}


class Cancelado(Exception):
    pass


def _ordenar_y_numerar(hallazgos):
    hallazgos.sort(key=lambda h: (ORDEN_RESULTADO.get(h["resultado"], 4), PRIORIDADES.index(h["prioridad"])
                                  if h["prioridad"] in PRIORIDADES else 9, h["hoja"], h["criterio_codigo"]))
    for i, h in enumerate(hallazgos, 1):
        h["numero"] = i
    return hallazgos


def es_lista_dm(criterios):
    return any(c["tipo"] in reglas_dm.VERIFICACIONES or c["tipo"].startswith("juego_") for c in criterios)


def _anotar(carpeta, imagenes, hallazgos):
    (carpeta / "anotadas").mkdir(exist_ok=True)
    primera = min((numero for numero, _ in imagenes), default=1)
    for numero, imagen in imagenes:  # cada número de la lista en la hoja, como en el visor (marcas.py)
        # en el reporte se señalan solo los hallazgos (errores), como en la lista de la aplicación
        de_hoja = [h for h in marcas.de_la_hoja(hallazgos, numero, primera=numero == primera, resultados=("Hallazgo",))
                   if h.get("validacion") != "Descartado"]
        vision.anotar(imagen, de_hoja, carpeta / "anotadas" / f"hoja_{numero:03d}.jpg")


# ------------------------------------------------------------------ lo leído de cada hoja, con su origen
def _caja(caja):
    return [round(float(v), 5) for v in caja] if caja else None


def _lectura_hoja(ctx, h):
    """Zonas del marco, unidades con su origen y orientación de la hoja (se guardan en el modelo y en el análisis)."""
    idx = partes_plano.Origenes(h)
    letras, numeros, origen_zonas = partes_plano.zonas_de(h, idx)
    unidad, de_donde = partes_plano.unidades_de(h, ctx.unidades.get(h.numero), ctx.unidades_origen.get(h.numero, ""))
    lectura = h.lectura or {}
    orientacion = {}
    if "orientacion" in lectura:  # solo en las hojas leídas con OCR (orientacion.py): inferida con muestras del OCR
        orientacion = {"giro": lectura.get("orientacion") or 0, "puntajes": lectura.get("orientacion_puntajes") or {},
                       "origen": partes_plano.VISION}
    return {"idx": idx, "zonas": {"letras": letras, "numeros": numeros, "origen": origen_zonas},
            "unidades": {"valor": unidad or "", "origen": de_donde, "lectura": partes_plano.origen_unidades(h, de_donde)},
            "orientacion": orientacion}


def _campo_cajetin(h, d, idx):
    origen, como = partes_plano.origen_campo(h, d, idx)
    return {"valor": d.get("valor", ""), "valores": list(d.get("valores") or []), "etiqueta": d.get("etiqueta", ""),
            "origen": origen, "como": como, "firma": bool(d.get("firma")), "sin_etiqueta": bool(d.get("sin_etiqueta")),
            "caja": _caja(d.get("caja"))}


def _completar_verificacion(vis, h, idx):
    """Agrega a cada dato verificado y a cada cota el origen de lo leído (escrito, extraído del CAD o inferido) y, a un
    campo con varios nombres (dos «CHECKED»), todos sus valores."""
    if not vis:
        return vis
    por_nombre = {CAMPOS[k]["nombre"]: k for k in CAMPOS}
    for f in vis.get("datos", []):
        clave = por_nombre.get(f.get("dato")) if f.get("grupo") == "Cajetín" else (
            "fecha" if f.get("dato") == "Fecha del cajetín" else None)
        d = h.datos_rotulo.get(clave) if clave else None
        if d is not None:
            f["clave"] = clave
            f["origen"], como = partes_plano.origen_campo(h, d, idx)
            if como:
                f["como"] = como
            otros = [x for x in (d.get("valores") or []) if x and x != d.get("valor")]
            if otros:
                f["valores"] = [d.get("valor", "")] + otros
        else:
            f["origen"] = idx.de_caja(f.get("caja")) if f.get("valor") else ""
    for c in vis.get("cotas", []):
        c["origen"] = partes_plano.CAD if h.anotaciones else idx.de_caja(c.get("caja"))
    return vis


def _vista(v, idx):
    """Una vista con lo que dice su rótulo: «rotulo» son sus renglones tal como se leyeron («24C. BASE DEL CILINDRO /
    ESCALA 1/4"=1"»), «escala_equivalente» la razón de la escala escrita (3/4"=1' → 1:16) y «leyenda» lo que va debajo
    («PESO APROXIMADO: 2220 LB»)."""
    etiqueta = [str(x) for x in (v.get("etiqueta") or []) if str(x).strip()]
    return {"nombre": partes_plano.nombre_vista(v), "tipo": v.get("tipo", ""),
            "escala": reglas_dm.escala_texto(v["escala"]) if v.get("escala") else "",
            "escala_texto": v.get("escala_texto", ""), "fuera": bool(v.get("fuera")),
            "escala_equivalente": partes_plano.escala_equivalente(v), "escala_inferida": bool(v.get("escala_inferida")),
            "rotulo": " / ".join(etiqueta) if len(etiqueta) > 1 else "", "debajo": " / ".join(etiqueta[1:]),
            "leyenda": v.get("leyenda") or "",
            "subtipo": v.get("subtipo") or "", "letra": v.get("letra") or "", "identificador": v.get("identificador") or "",
            "pieza": partes_plano.pieza_de_vista(v),
            "referencia": v.get("referencia") or "", "sin_escala": bool(v.get("sin_escala")),
            "subrayada": v.get("subrayada"), "origen": partes_plano.origen_vista(v, idx),
            "caja": _caja(v.get("caja") or v.get("caja_etiqueta")),
            "cajas": [_caja(c) for c in (v.get("cajas_etiqueta") or []) if c]}


def _tabla(t, idx):
    return {"tipo": t["tipo"], "titulo": t.get("titulo", ""), "columnas": t.get("columnas", []), "claves": t.get("claves", []),
            "filas": [{k: (_caja(v) if k == "_caja" else v) for k, v in f.items()} for f in t.get("filas", [])],
            "caja": _caja(t.get("caja")), "origen": idx.de_caja(t.get("caja"))}


def _nota(n, idx):
    items = []
    for i in n.get("items", []):
        items.append({"numero": i.get("numero"), "texto": i.get("texto", ""), "inferido": bool(i.get("inferido")),
                      "caja": _caja(i.get("caja")),
                      "origen": partes_plano.DEDUCIDO if i.get("inferido") else idx.de_caja(i.get("caja")),
                      "subnotas": [{"numero": s.get("numero"), "texto": s.get("texto", ""), "caja": _caja(s.get("caja")),
                                    "origen": idx.de_caja(s.get("caja"))} for s in i.get("subnotas", [])]})
    return {"titulo": n.get("titulo", ""), "items": items, "caja": _caja(n.get("caja")),
            "cajas": [_caja(c) for c in n.get("cajas", []) if c], "fuera": bool(n.get("caja") and n["caja"][0] >= 1.0),
            "origen": partes_plano.resumen_origen([x["origen"] for x in items])}


def _sello_hoja(h):
    """{texto, caja} del recuadro del sello de idoneidad de la hoja, o {}."""
    try:
        s = reglas_dm.bloque_sello(h)
    except Exception:  # noqa: BLE001 (sin renglones legibles no hay sello que ubicar)
        return {}
    return {"texto": s["texto"], "caja": _caja(s["caja"])} if s else {}


def datos_hoja(doc, ctx, h, verificados=None, lectura=None):
    """Lo leído de una hoja tal como se guarda con el análisis (JSON de datos_rotulo): cada parte con su origen
    («Escrito en el plano», «Extraído del CAD» o «Inferido»). Las claves de versiones anteriores se conservan con su
    forma («campos», «cotas» y «globos» como cantidad, «simbolos» como conteo por tipo)."""
    lectura = lectura or _lectura_hoja(ctx, h)
    idx = lectura["idx"]
    datos = {
        "campos": {k: v.get("valor", "") for k, v in h.datos_rotulo.items()},
        "cajetin": {k: _campo_cajetin(h, v, idx) for k, v in h.datos_rotulo.items()},
        "revisiones": [{"revision": r["revision"], "fecha": r["fecha"], "descripcion": r["descripcion"],
                        "responsables": r["responsables"], "caja": _caja(r.get("caja")), "origen": idx.de_caja(r.get("caja"))}
                       for r in partes_plano.revisiones(h)],
        # dónde van las revisiones (tabla con sus filas vacías y casilla REV.) aunque no haya ninguna escrita
        "espacio_revisiones": dict(h.espacio_revisiones, **{k: _caja(h.espacio_revisiones.get(k))
                                                            for k in ("caja", "caja_tabla", "caja_casilla")},
                                   origen=idx.de_caja(h.espacio_revisiones.get("caja")))
        if h.espacio_revisiones else {},
        "tamano": f"{h.ancho_mm:.0f} × {h.alto_mm:.0f} mm" if h.ancho_mm else "",
        "texto": {"idw": "Inventor (.idw)"}.get(doc.tipo, "vectorial" if h.texto_vectorial else ("OCR" if h.textos else "sin texto")),
        "origen_texto": partes_plano.origen_hoja(h),
        "rotulo_confianza": h.rotulo_confianza,
        "tipo_plano": ctx.tipo.get(h.numero, ""), "unidades": lectura["unidades"]["valor"],
        "unidades_origen": lectura["unidades"]["origen"], "unidades_lectura": lectura["unidades"]["lectura"],
        "vistas": [_vista(v, idx) for v in h.vistas],
        "tablas": [_tabla(t, idx) for t in h.tablas],
        "notas": [_nota(n, idx) for n in h.notas],
        "tolerancias": dict({k: v for k, v in h.tolerancias.items() if k != "filas"},
                            **({"origen": idx.de_caja(h.tolerancias.get("caja"))} if h.tolerancias else {})),
        "cotas": len(h.cotas), "globos": len(h.globos),
        # los globos leídos y, con «detector», los que solo ubicó el detector (con el número escrito dentro o sin él)
        "globos_lista": [{"numero": g.get("numero", ""), "referencia": g.get("referencia") or "", "caja": _caja(g.get("caja")),
                          "origen": partes_plano.origen_globo(g, idx)} for g in h.globos]
        + [{"numero": numero, "referencia": "", "caja": _caja(s.get("caja")), "origen": partes_plano.VISION, "detector": True,
            "confianza": s.get("confianza")} for s, numero in partes_plano.globos_del_detector(h, ctx.tipo.get(h.numero, ""))],
        "simbolos": {s["tipo"]: sum(1 for x in h.simbolos if x["tipo"] == s["tipo"]) for s in h.simbolos},
        "simbolos_lista": [{"tipo": s["tipo"], "nombre": partes_plano.nombre_simbolo(s["tipo"], 1), "angulo": s.get("angulo") or "",
                            "texto": s.get("texto") or "", "confianza": s.get("confianza"), "caja": _caja(s.get("caja")),
                            "origen": partes_plano.origen_simbolo(s, idx)} for s in h.simbolos],
        "zonas": lectura["zonas"], "orientacion": lectura["orientacion"],
        "partes": h.partes, "lectura": modelo_plano.a_json(h.lectura or {}), "capa_ocr": h.capa_ocr,
        "verificacion": _completar_verificacion(verificados or {}, h, idx),
        # para la información general del plano (referencia.informacion_general): el sello de idoneidad, el cargo de quien
        # revisa, presenta y aprueba, y los pesos escritos
        "sello": _sello_hoja(h), "cargos": reglas_dm.cargos_de_firmas(h), "pesos": reglas_dm.pesos_escritos(h),
    }
    # cada dato con lo que el OCR lee impreso en su zona (contraste.py): una segunda lectura, no reemplaza a la primera
    return contraste.anotar_datos(h, datos)


def ejecutar(db: BaseDatos, config: dict, ruta_archivo, opciones: dict, progreso=None, cancelado=None, analisis_id=None):
    """Analiza un archivo. Si se indica analisis_id, reemplaza los resultados de ese análisis (reanálisis)."""
    inicio = time.time()

    def avisar(texto, avance=None):
        if cancelado and cancelado():
            raise Cancelado()
        if progreso:
            progreso(texto, avance)

    usuario = usuario_actual(config)
    if analisis_id:
        previo = db.obtener_analisis(analisis_id)
        codigo, carpeta = previo["codigo"], Path(previo["carpeta"])
        copia = Path(previo["archivo_ruta"])
        for sub in ("hojas", "anotadas", "comparacion", "simbolos"):
            shutil.rmtree(carpeta / sub, ignore_errors=True)
    else:
        codigo = db.nuevo_codigo()
        carpeta = carpeta_datos(config) / "analisis" / codigo
        carpeta.mkdir(parents=True, exist_ok=True)
        copia = carpeta / Path(ruta_archivo).name
        shutil.copy2(ruta_archivo, copia)

    avisar("Cargando el archivo", 5)
    doc = documento.cargar(copia, carpeta / "hojas", config, lambda t: avisar(t))
    lista_id = opciones.get("lista_id") or db.lista_predeterminada()
    criterios = db.criterios(lista_id, solo_activos=True)
    declarados = {"numero": opciones.get("numero", ""), "revision": opciones.get("revision", ""),
                  "disciplina": opciones.get("disciplina", "")}
    dm = es_lista_dm(criterios)
    ctx = reglas_dm.ContextoDM(doc, declarados, config)

    for i, hoja in enumerate(doc.hojas, 1):
        avisar(f"Leyendo cajetín, tablas, notas, vistas, cotas y símbolos (hoja {i} de {len(doc.hojas)})", 15 + int(30 * i / len(doc.hojas)))
        if dm:
            reglas_dm.preparar_hoja(ctx, hoja)
        else:
            cr.preparar_hoja(ctx, hoja, criterios)

    numero = next((h.datos_rotulo.get("numero_plano", {}).get("valor") for h in doc.hojas
                   if h.datos_rotulo.get("numero_plano", {}).get("valor")), "") or declarados["numero"]
    anterior = db.anterior(numero, Path(copia).name, analisis_id) if numero else None
    if anterior:
        ctx.anterior = {"carpeta": anterior["carpeta"], "codigo": anterior["codigo"], "modelo": modelo_plano.cargar(anterior["carpeta"])}
        if not ctx.anterior["modelo"]:
            ctx.anterior = None

    resultados = []
    verificables = [c for c in criterios if c["tipo"] != "ia" and not c["tipo"].startswith("juego_")]
    for i, crit in enumerate(verificables, 1):
        avisar(f"Verificando {crit['codigo']}: {crit['descripcion'][:60]}", 45 + int(35 * i / max(1, len(verificables))))
        funcion = reglas_dm.VERIFICACIONES.get(crit["tipo"]) or cr.VERIFICACIONES.get(crit["tipo"])
        if not funcion:
            continue
        try:
            resultados.extend(funcion(ctx, crit))
        except Cancelado:
            raise
        except Exception as exc:  # una verificación fallida no detiene el resto
            resultados.append(reglas_dm.h(crit, "No verificable", 0, f"Error interno en la verificación: {exc}", certeza="No verificable"))

    # lo que el plano modelo (25119 - Yoke Panquiaco 2) hace no es un error: esos hallazgos quedan «No aplica»
    referencia.aceptar_practicas_del_modelo(resultados)
    # En hojas escaneadas todo se lee con OCR o visión: un hallazgo (sobre todo una ausencia) no es «Observable»
    # (también las hojas mixtas: parte de su texto se leyó con OCR, documento._completar_con_contraste)
    escaneadas = {hj.numero for hj in doc.hojas if not hj.texto_vectorial or hj.lectura.get("fuente_ocr") == "mixta"}
    for r in resultados:
        if r.hoja in escaneadas and r.certeza == "Observable" and r.resultado == "Hallazgo":
            r.certeza, r.confianza = "Inferencia", min(r.confianza, 60)
    verificados = {}
    # zonas del marco, unidades con su origen y orientación de cada hoja: una vez, para el inventario y lo guardado
    lectura_hojas = {h.numero: _lectura_hoja(ctx, h) for h in doc.hojas}
    if dm:  # qué se leyó de cada parte del plano, qué puntos la verifican y cómo quedó cada dato
        patron = next(((c.get("parametros") or {}).get("patron", "") for c in criterios if c["codigo"] == "A-03"), "")
        for hoja in doc.hojas:
            lectura = lectura_hojas[hoja.numero]
            hoja.partes = partes_plano.inventario(hoja, ctx.tipo.get(hoja.numero, ""), [r for r in resultados if r.hoja == hoja.numero],
                                                  (lectura["unidades"]["valor"], lectura["unidades"]["origen"]),
                                                  (lectura["zonas"]["letras"], lectura["zonas"]["numeros"], lectura["zonas"]["origen"]))
            try:
                verificados[hoja.numero] = verificacion.de_hoja(ctx, hoja, patron)
            except Exception as exc:  # la tabla de datos verificados no debe detener el análisis
                doc.advertencias.append(f"Hoja {hoja.numero}: no se pudo armar la verificación de datos ({exc}).")
        for r in resultados:
            r.zona = r.zona or (partes_plano.NOMBRES.get(partes_plano.parte_de(r.criterio_codigo)) if r.hoja else "") or ""

    resumen_ia, ia_usada = "", 0
    crit_ia = next((c for c in criterios if c["tipo"] == "ia"), None)
    config_ia = config.get("ia", {})
    if crit_ia and config_ia.get("activa") and opciones.get("usar_ia", True):
        partes = []
        for hoja in doc.hojas[: int(config_ia.get("max_hojas", 10))]:
            avisar(f"Revisión complementaria con IA (hoja {hoja.numero})", 85)
            try:
                nuevos, texto = ia.revisar_hoja(config_ia, hoja, criterios, resultados, declarados, crit_ia, ctx)
                resultados.extend(nuevos)
                if texto:
                    partes.append(f"Hoja {hoja.numero}: {texto}")
                ia_usada = 1
            except Exception as exc:
                doc.advertencias.append(f"IA no disponible en la hoja {hoja.numero}: {exc}")
        resumen_ia = "\n".join(partes)

    avisar("Guardando el modelo del plano y las imágenes anotadas", 92)
    # el modelo lleva además lo que no está en la hoja: tipo de plano, zonas, unidades, orientación y el origen de cada campo
    modelo_plano.guardar(doc, carpeta, {
        h.numero: {"tipo_plano": ctx.tipo.get(h.numero, ""), "zonas": lectura_hojas[h.numero]["zonas"],
                   "unidades": lectura_hojas[h.numero]["unidades"], "orientacion": lectura_hojas[h.numero]["orientacion"],
                   "cajetin": {k: _campo_cajetin(h, v, lectura_hojas[h.numero]["idx"]) for k, v in h.datos_rotulo.items()}}
        for h in doc.hojas})
    hallazgos = _ordenar_y_numerar([asdict(h) for h in resultados])
    _anotar(carpeta, [(h.numero, h.imagen) for h in doc.hojas], hallazgos)
    if dm:
        simbolos.dibujar(doc.hojas, carpeta / "simbolos")

    texto_resumen, conteo = resumen(hallazgos)
    datos_rotulo = {str(h.numero): datos_hoja(doc, ctx, h, verificados.get(h.numero, {}), lectura_hojas[h.numero])
                    for h in doc.hojas}
    datos = {
        "proyecto_id": opciones.get("proyecto_id"), "lista_id": lista_id, "lote": opciones.get("lote", ""),
        "archivo_nombre": Path(copia).name, "archivo_ruta": str(copia), "carpeta": str(carpeta), "tipo": doc.tipo,
        "hojas": len(doc.hojas), "numero_declarado": declarados["numero"], "revision_declarada": declarados["revision"],
        "disciplina": declarados["disciplina"], "notas": opciones.get("notas", ""), "usuario": usuario, "fecha": ahora(),
        "duracion": round(time.time() - inicio, 1), "estado": "Pendiente de validación", "resultado": texto_resumen,
        "puntaje": None, "criticos": conteo["Alta"], "mayores": conteo["Media"], "menores": conteo["Baja"],
        "altas": conteo["Alta"], "medias": conteo["Media"], "bajas": conteo["Baja"], "no_aplica": conteo["No aplica"],
        "no_verificables": conteo["No verificable"], "total": len(hallazgos), "numero_plano": numero,
        "tipo_plano": ctx.tipo.get(1, ""), "anterior_id": anterior["id"] if anterior else None,
        "datos_rotulo": json.dumps(modelo_plano.a_json(datos_rotulo), ensure_ascii=False, default=str),
        "capas": json.dumps(doc.capas, ensure_ascii=False),
        "advertencias": json.dumps(doc.advertencias, ensure_ascii=False), "resumen_ia": resumen_ia, "ia_usada": ia_usada,
    }
    avisar("Guardando resultados", 97)
    if analisis_id:
        db.reemplazar_analisis(analisis_id, datos, hallazgos, usuario)
        return analisis_id
    datos["codigo"] = codigo
    return db.guardar_analisis(datos, hallazgos)


def ejecutar_juego(db: BaseDatos, config: dict, lote: str, opciones: dict, progreso=None, analisis_id=None):
    """Análisis del juego completo: cruces entre los planos de un lote ya analizados (M-01 a M-08)."""
    inicio = time.time()
    usuario = usuario_actual(config)
    miembros_db = [a for a in db.analisis_del_lote(lote) if a["tipo"] != "juego"]
    if len(miembros_db) < 2:
        raise ValueError("El análisis de juego necesita al menos dos planos analizados en el mismo lote.")
    lista_id = opciones.get("lista_id") or miembros_db[0]["lista_id"] or db.lista_predeterminada()
    criterios = [c for c in db.criterios(lista_id, solo_activos=True) if c["tipo"].startswith("juego_")]
    if not criterios:
        raise ValueError("La lista de verificación elegida no tiene criterios de juego (M-01 a M-08).")
    if analisis_id:
        previo = db.obtener_analisis(analisis_id)
        codigo, carpeta = previo["codigo"], Path(previo["carpeta"])
        shutil.rmtree(carpeta / "hojas", ignore_errors=True)
        shutil.rmtree(carpeta / "anotadas", ignore_errors=True)
    else:
        codigo = db.nuevo_codigo("JUEGO")
        carpeta = carpeta_datos(config) / "analisis" / codigo
    (carpeta / "hojas").mkdir(parents=True, exist_ok=True)
    miembros, advertencias, imagenes = [], [], []
    for i, a in enumerate(miembros_db, 1):
        if progreso:
            progreso(f"Leyendo el modelo de {a['archivo_nombre']}", int(40 * i / len(miembros_db)))
        modelo = modelo_plano.cargar(a["carpeta"])
        if not modelo:
            advertencias.append(f"{a['archivo_nombre']}: sin modelo guardado; reanalice el plano con la versión 2.")
            continue
        indice = len(miembros) + 1
        origen = Path(a["carpeta"]) / "hojas" / modelo["hojas"][0]["imagen"]
        destino = carpeta / "hojas" / f"hoja_{indice:03d}.png"
        if origen.exists():
            shutil.copy2(origen, destino)
        imagenes.append((indice, destino))
        miembros.append({"nombre": a["archivo_nombre"], "modelo": modelo, "analisis_id": a["id"], "indice": indice})
    if progreso:
        progreso("Cruzando la información de los planos", 60)
    resultados, j = juego.ejecutar(miembros, criterios, reglas_dm.h)
    hallazgos = _ordenar_y_numerar([asdict(h) for h in resultados])
    _anotar(carpeta, imagenes, hallazgos)
    texto_resumen, conteo = resumen(hallazgos)
    datos_rotulo = {str(m["indice"]): {"campos": {"numero_plano": juego.numero(m["modelo"]), "titulo": juego.titulo(m["modelo"])},
                                       "revisiones": [], "tamano": "", "texto": m["nombre"], "rotulo_confianza": 0}
                    for m in miembros}
    datos = {
        "proyecto_id": opciones.get("proyecto_id") or miembros_db[0]["proyecto_id"], "lista_id": lista_id, "lote": lote,
        "archivo_nombre": f"Juego {lote} ({len(miembros)} planos)", "archivo_ruta": "", "carpeta": str(carpeta), "tipo": "juego",
        "hojas": len(miembros), "numero_declarado": "", "revision_declarada": "", "disciplina": miembros_db[0]["disciplina"],
        "notas": "Planos: " + ", ".join(m["nombre"] for m in miembros), "usuario": usuario, "fecha": ahora(),
        "duracion": round(time.time() - inicio, 1), "estado": "Pendiente de validación", "resultado": texto_resumen,
        "puntaje": None, "criticos": conteo["Alta"], "mayores": conteo["Media"], "menores": conteo["Baja"],
        "altas": conteo["Alta"], "medias": conteo["Media"], "bajas": conteo["Baja"], "no_aplica": conteo["No aplica"],
        "no_verificables": conteo["No verificable"], "total": len(hallazgos), "numero_plano": f"{j.familia[0]}*",
        "tipo_plano": "juego", "datos_rotulo": json.dumps(datos_rotulo, ensure_ascii=False), "capas": "[]",
        "advertencias": json.dumps(advertencias, ensure_ascii=False), "resumen_ia": "", "ia_usada": 0,
    }
    if analisis_id:
        db.reemplazar_analisis(analisis_id, datos, hallazgos, usuario)
        return analisis_id
    datos["codigo"] = codigo
    return db.guardar_analisis(datos, hallazgos)


def recalcular(db: BaseDatos, analisis_id):
    """Recalcula el resumen tras validar hallazgos (los descartados no cuentan)."""
    return db.actualizar_resumen(analisis_id)


def anotar_validados(db: BaseDatos, analisis_id):
    """Regenera las imágenes anotadas excluyendo los hallazgos descartados."""
    a = db.obtener_analisis(analisis_id)
    carpeta = Path(a["carpeta"])
    imagenes = [(int(img.stem.split("_")[1]), img) for img in sorted((carpeta / "hojas").glob("hoja_*.png"))]
    _anotar(carpeta, imagenes, db.hallazgos(analisis_id))
