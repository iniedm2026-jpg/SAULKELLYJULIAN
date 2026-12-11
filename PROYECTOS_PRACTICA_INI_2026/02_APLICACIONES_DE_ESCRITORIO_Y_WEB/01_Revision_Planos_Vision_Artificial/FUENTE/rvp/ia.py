"""Revisión visual complementaria con un modelo de IA (opcional, desactivada por defecto).

Se envía la imagen de la hoja, los datos ya extraídos (vistas, escalas, tablas, notas) y los puntos de la lista que
la aplicación no puede decidir sola (nivel «Asistido»). El modelo devuelve observaciones estructuradas que entran
como «Inferencia» y pendientes de validación del senior. Solo se usa si el usuario la configura y la autoriza:
CLAUDE.md §2 exige confirmar con TI que el servicio está autorizado para planos reales.

Conexión por HTTP directo (requests): el equipo no tiene salida fiable a PyPI para instalar el SDK de Anthropic y el
mismo conector atiende también a Azure OpenAI y servicios compatibles.
"""
from __future__ import annotations

import base64
import ctypes
import ctypes.wintypes as wt
import json
import re
import ssl
from pathlib import Path

import cv2

from . import imagenes
from .modelos import CATEGORIAS, PRIORIDADES, Hallazgo
from .rutas import CARPETA_BASE

PROVEEDORES = ["Anthropic (Claude)", "Azure OpenAI", "Compatible con OpenAI"]
MODELO_CLAUDE = "claude-opus-5-5"
ESFUERZO = "high"  # en claude-opus-5-5 el valor por defecto es «medium»; la revisión de planos requiere juicio técnico

INSTRUCCIONES = """Eres un asistente de revisión de planos de Diseño de Máquinas (Autoridad del Canal de Panamá).
Apoyas al revisor senior: no apruebas planos ni certificas seguridad, y tus observaciones serán validadas.
Revisa la imagen de la hoja solo para los puntos de la lista que se indican (los demás ya se comprobaron).
Reglas:
- Reporta solo lo que observes en la imagen o en los datos dados. Si algo no se puede leer, usa «No verificable».
- No obtengas cotas midiendo la imagen ni inventes tolerancias, ajustes, materiales, espesores o tamaños de soldadura.
- Distingue lo observado de lo inferido; explica la consecuencia para fabricación, montaje o inspección.
- Usa el código del punto de la lista que corresponda (criterio_codigo).
- Prioridad: Alta si puede afectar función, fabricación, montaje o seguridad; Media si dificulta la interpretación;
  Baja si es de presentación.
- La caja es la ubicación aproximada [x0, y0, x1, y1] en porcentaje (0 a 100) del ancho y alto de la hoja.
- No repitas lo que ya detectó el análisis automático (se lista en el contexto).
- Escribe en español, breve y concreto."""


def esquema(codigos):
    return {
        "type": "object",
        "properties": {
            "hallazgos": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "criterio_codigo": {"type": "string", "enum": codigos or ["IA-01"]},
                        "prioridad": {"type": "string", "enum": PRIORIDADES},
                        "resultado": {"type": "string", "enum": ["Hallazgo", "No verificable"]},
                        "descripcion": {"type": "string"},
                        "consecuencia": {"type": "string"},
                        "recomendacion": {"type": "string"},
                        "confianza": {"type": "integer"},
                        "caja": {"type": "array", "items": {"type": "number"}},
                    },
                    "required": ["criterio_codigo", "prioridad", "resultado", "descripcion", "consecuencia", "recomendacion",
                                 "confianza", "caja"],
                    "additionalProperties": False,
                },
            },
            "resumen": {"type": "string"},
        },
        "required": ["hallazgos", "resumen"],
        "additionalProperties": False,
    }


ESQUEMA = esquema([])


# ------------------------------------------------------------------ protección de la clave (DPAPI de Windows)
class _Blob(ctypes.Structure):
    _fields_ = [("cbData", wt.DWORD), ("pbData", ctypes.POINTER(ctypes.c_char))]


def _blob(datos: bytes):
    buffer = ctypes.create_string_buffer(datos, len(datos))
    return _Blob(len(datos), ctypes.cast(buffer, ctypes.POINTER(ctypes.c_char))), buffer


def cifrar(texto: str) -> str:
    if not texto:
        return ""
    entrada, _b = _blob(texto.encode("utf-8"))
    salida = _Blob()
    if not ctypes.windll.crypt32.CryptProtectData(ctypes.byref(entrada), None, None, None, None, 0, ctypes.byref(salida)):
        raise OSError("No se pudo cifrar la clave con DPAPI.")
    datos = ctypes.string_at(salida.pbData, salida.cbData)
    ctypes.windll.kernel32.LocalFree(salida.pbData)
    return base64.b64encode(datos).decode("ascii")


def descifrar(texto: str) -> str:
    if not texto:
        return ""
    entrada, _b = _blob(base64.b64decode(texto))
    salida = _Blob()
    if not ctypes.windll.crypt32.CryptUnprotectData(ctypes.byref(entrada), None, None, None, None, 0, ctypes.byref(salida)):
        raise OSError("No se pudo descifrar la clave (fue guardada por otro usuario de Windows).")
    datos = ctypes.string_at(salida.pbData, salida.cbData)
    ctypes.windll.kernel32.LocalFree(salida.pbData)
    return datos.decode("utf-8")


def _certificados_windows() -> str:
    """Paquete de certificados raíz del almacén de Windows (incluye la inspección TLS corporativa)."""
    ruta = CARPETA_BASE / "certificados_windows.pem"
    pems = []
    for almacen in ("ROOT", "CA"):
        try:
            for cert, codificacion, _uso in ssl.enum_certificates(almacen):
                if codificacion == "x509_asn":
                    pems.append(ssl.DER_cert_to_PEM_cert(cert))
        except OSError:
            continue
    CARPETA_BASE.mkdir(parents=True, exist_ok=True)
    ruta.write_text("".join(pems), encoding="ascii")
    return str(ruta)


# ------------------------------------------------------------------ llamada al modelo
def _imagen_base64(ruta, lado_max=2000):
    img = imagenes.leer(ruta)
    escala = min(1.0, lado_max / max(img.shape[:2]))
    if escala < 1:
        img = cv2.resize(img, None, fx=escala, fy=escala, interpolation=cv2.INTER_AREA)
    ok, buffer = cv2.imencode(".jpg", img, [cv2.IMWRITE_JPEG_QUALITY, 88])
    return base64.b64encode(buffer.tobytes()).decode("ascii")


def _extraer_json(texto: str) -> dict:
    texto = re.sub(r"^```(?:json)?|```$", "", (texto or "").strip(), flags=re.MULTILINE).strip()
    inicio, fin = texto.find("{"), texto.rfind("}")
    return json.loads(texto[inicio:fin + 1]) if inicio >= 0 else {"hallazgos": [], "resumen": ""}


def consultar(config_ia: dict, ruta_imagen: str, contexto: str, esquema_json=None) -> dict:
    import requests

    clave = descifrar(config_ia.get("clave_cifrada", ""))
    if not clave:
        raise ValueError("No hay clave de acceso configurada para el servicio de IA.")
    proveedor = config_ia.get("proveedor", PROVEEDORES[0])
    imagen = _imagen_base64(ruta_imagen)
    tiempo = int(config_ia.get("tiempo_espera", 120))
    verificar = _certificados_windows()
    pedido = f"{INSTRUCCIONES}\n\n{contexto}\n\nResponde únicamente con JSON según el esquema."

    if proveedor.startswith("Anthropic"):
        url = (config_ia.get("endpoint") or "https://api.anthropic.com").rstrip("/") + "/v1/messages"
        cuerpo = {
            "model": config_ia.get("modelo") or MODELO_CLAUDE,
            "max_tokens": 16000,
            # si el modelo declina por política, el servicio reintenta con el modelo de respaldo dentro de la misma llamada
            "fallbacks": "default",
            "output_config": {"effort": ESFUERZO, "format": {"type": "json_schema", "schema": esquema_json or ESQUEMA}},
            "messages": [{"role": "user", "content": [
                {"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": imagen}},
                {"type": "text", "text": pedido},
            ]}],
        }
        encabezados = {"x-api-key": clave, "anthropic-version": "2023-06-01",
                       "anthropic-beta": "server-side-fallback-2026-07-01", "content-type": "application/json"}
        r = requests.post(url, json=cuerpo, headers=encabezados, timeout=tiempo, verify=verificar)
        r.raise_for_status()
        datos = r.json()
        if datos.get("stop_reason") == "refusal":
            detalle = (datos.get("stop_details") or {}).get("category")
            raise RuntimeError("El modelo declinó analizar la hoja" + (f" (categoría {detalle})." if detalle else "."))
        if datos.get("stop_reason") == "max_tokens":
            raise RuntimeError("La respuesta del modelo quedó incompleta (límite de tokens).")
        texto = next((b.get("text", "") for b in datos.get("content", []) if b.get("type") == "text"), "")
        return _extraer_json(texto)

    mensajes = [{"role": "user", "content": [
        {"type": "text", "text": pedido},
        {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{imagen}"}},
    ]}]
    cuerpo = {"messages": mensajes, "max_tokens": 4000, "response_format": {"type": "json_object"}}
    endpoint = (config_ia.get("endpoint") or "").rstrip("/")
    if proveedor == "Azure OpenAI":
        url = f"{endpoint}/openai/deployments/{config_ia.get('modelo')}/chat/completions?api-version={config_ia.get('version_api')}"
        encabezados = {"api-key": clave}
    else:
        url = f"{endpoint}/chat/completions"
        cuerpo["model"] = config_ia.get("modelo")
        encabezados = {"Authorization": f"Bearer {clave}"}
    r = requests.post(url, json=cuerpo, headers=encabezados, timeout=tiempo, verify=verificar)
    r.raise_for_status()
    return _extraer_json(r.json()["choices"][0]["message"]["content"])


def probar_conexion(config_ia: dict, ruta_imagen: str) -> str:
    resultado = consultar(config_ia, ruta_imagen, "Contexto: prueba de conexión. Devuelve hallazgos vacíos y un resumen breve.")
    return resultado.get("resumen") or "Conexión correcta."


def _datos_hoja(hoja, ctx):
    """Resumen de lo extraído de la hoja, para que el modelo no tenga que leerlo de la imagen."""
    from . import partes as partes_plano
    partes = []
    if not hoja.texto_vectorial:  # el modelo debe saber que el texto puede tener errores de lectura
        partes.append("El texto de esta hoja se leyó con OCR (inferido): puede tener caracteres mal leídos.")
    giro = (hoja.lectura or {}).get("orientacion")
    if giro:
        partes.append(f"El dibujo venía girado dentro de la hoja; la imagen se giró {giro}° en sentido horario para leerla.")
    if ctx is not None:
        tipo = ctx.tipo.get(hoja.numero)
        if tipo:
            partes.append(f"Tipo de plano detectado: {tipo} (E ensamble, P partes, H hidráulico, L lista).")
        unidad, origen = partes_plano.unidades_de(hoja, ctx.unidades.get(hoja.numero), ctx.unidades_origen.get(hoja.numero, ""))
        if unidad:
            partes.append(f"Unidades: {'pulgadas' if unidad == 'in' else 'milímetros'}" + (f" ({partes_plano.segun(origen)})."
                                                                                       if origen else "."))
        else:
            partes.append("Unidades: sin determinar (no hay nota de unidades ni cotas que las indiquen).")
    campos = {k: v.get("valor") for k, v in hoja.datos_rotulo.items() if v.get("valor")}
    for k, v in hoja.datos_rotulo.items():  # un campo con varios nombres (dos «CHECKED»)
        otros = [x for x in (v.get("valores") or []) if x and x != v.get("valor")]
        if otros and k in campos:
            campos[k] = ", ".join([campos[k]] + otros)
    if campos:
        partes.append("Cajetín: " + "; ".join(f"{k}: {v}" for k, v in campos.items()))
    revisiones = partes_plano.revisiones(hoja)
    if revisiones:
        partes.append("Revisiones: " + "; ".join(
            f"{r['revision']} {r['fecha']} {r['descripcion']}".strip() + (f" (responsables: {', '.join(r['responsables'])})"
                                                                        if r["responsables"] else "") for r in revisiones[:10]))
    vistas = [f"{(v.get('etiqueta') or [v.get('nombre', '')])[0]} ({v.get('tipo', 'vista')}"
              + (f", n.º {partes_plano.numero_vista(v)}" if partes_plano.numero_vista(v) else "")
              + (f", plano de referencia {v['referencia']}" if v.get("referencia") else "")
              + (f", escala real 1:{round(1 / v['escala'], 2):g}" if v.get("escala") else "")
              + (f", declarada {v['escala_texto']}" if v.get("escala_texto") else "") + ")"
              for v in hoja.vistas if not v.get("fuera")]
    if vistas:
        partes.append("Vistas: " + "; ".join(vistas[:30]))
    # los globos leídos y los que solo ubicó el detector con su número dentro («24A» en un óvalo de Inventor)
    sueltos = [n for _, n in partes_plano.globos_del_detector(hoja, ctx.tipo.get(hoja.numero, "") if ctx is not None else "") if n]
    if hoja.globos or sueltos:
        partes.append("Globos: " + ", ".join(g.get("numero", "") + (f" (plano {g['referencia']})" if g.get("referencia") else "")
                                             for g in hoja.globos[:60])
                      + (f"; ubicados por el detector (inferidos): {', '.join(sueltos[:40])}" if sueltos else "") + ".")
    for t in hoja.tablas[:4]:
        partes.append(f"Tabla {t['tipo']} «{t.get('titulo', '')}»: columnas {', '.join(t.get('columnas', []))}; {len(t.get('filas', []))} filas.")
    for n in hoja.notas[:3]:  # cada nota con sus subnotas («1.1», «1.2»)
        partes.append(f"Notas «{n['titulo']}»: " + " ".join(
            f"{i['numero']}. {i['texto']}" + "".join(f" {s.get('numero')} {s.get('texto', '')}" for s in i.get("subnotas") or [])
            for i in n["items"])[:2500])
    if hoja.cotas:
        partes.append(f"Cotas leídas: {len(hoja.cotas)} (ejemplos: {'; '.join(c['texto'] for c in hoja.cotas[:12])}).")
    return "\n".join(partes)


def revisar_hoja(config_ia, hoja, criterios, hallazgos_previos, declarados, crit_ia, ctx=None):
    """Observaciones de IA para los puntos asistidos de una hoja (certeza «Inferencia», pendientes de validación)."""
    asistidos = [c for c in criterios if c.get("nivel") == "Asistido" and c["tipo"] != "ia"] or \
        [c for c in criterios if c["tipo"] != "ia"]
    por_codigo = {c["codigo"]: c for c in asistidos}
    lista = "\n".join(f"- {c['codigo']} ({c['categoria']}; {c.get('fuente', '')}): {c['descripcion']}" for c in asistidos)
    previos = "\n".join(f"- {h.criterio_codigo}: {h.evidencia}" for h in hallazgos_previos
                        if h.hoja == hoja.numero and h.resultado == "Hallazgo")[:3000]
    contexto = (f"Hoja {hoja.numero}. Número de plano declarado: {declarados.get('numero') or 'no indicado'}. "
                f"Revisión declarada: {declarados.get('revision') or 'no indicada'}.\n"
                f"Datos extraídos del plano:\n{_datos_hoja(hoja, ctx)}\n\n"
                f"Puntos de la lista a revisar en la imagen:\n{lista}\n\n"
                f"Hallazgos ya detectados automáticamente (no repetir):\n{previos or '- ninguno'}")
    datos = consultar(config_ia, hoja.imagen, contexto, esquema(sorted(por_codigo)))
    salida = []
    from .criterios import ubicacion
    for item in datos.get("hallazgos", [])[:25]:
        caja = item.get("caja") or []
        caja_norm = None
        if len(caja) == 4:
            vals = [max(0.0, min(100.0, float(v))) / 100 for v in caja]
            if vals[2] > vals[0] and vals[3] > vals[1]:
                caja_norm = tuple(vals)
        crit = por_codigo.get(item.get("criterio_codigo"), crit_ia)
        salida.append(Hallazgo(
            criterio_codigo=crit["codigo"], categoria=crit.get("categoria") if crit.get("categoria") in CATEGORIAS else "Inteligencia artificial",
            criterio=crit["descripcion"],
            prioridad=item.get("prioridad") if item.get("prioridad") in PRIORIDADES else crit.get("prioridad", "Media"),
            resultado=item.get("resultado") if item.get("resultado") in ("Hallazgo", "No verificable") else "Hallazgo",
            hoja=hoja.numero, evidencia=str(item.get("descripcion", ""))[:1500], ubicacion=ubicacion(caja_norm),
            caja=caja_norm, recomendacion=str(item.get("recomendacion", ""))[:800],
            confianza=int(max(0, min(100, float(item.get("confianza") or 50)))), origen="IA", certeza="Inferencia",
            fundamento=crit.get("fuente", ""), clasificacion=crit.get("clasificacion", ""), nivel="Asistido",
            consecuencia=str(item.get("consecuencia", ""))[:600],
        ))
    return salida, datos.get("resumen", "")
