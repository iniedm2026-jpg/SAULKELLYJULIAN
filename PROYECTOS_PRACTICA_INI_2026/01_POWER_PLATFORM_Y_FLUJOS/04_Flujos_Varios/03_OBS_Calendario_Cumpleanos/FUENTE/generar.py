# -*- coding: utf-8 -*-
"""OBS Automatización Calendario: genera la definición del flujo (definicion.json) y una vista previa local con la misma plantilla.
Uso: py -I generar.py [aaaa-mm]   (sin mes: solo la definición; con mes: además vista_aaaa-mm.html con los datos de listas.json)"""
import base64
import calendar
import datetime as dt
import json
import sys

BASE = "D:/ClaudeTemp/OBS-calendario"
SITIO = "https://pancanal.sharepoint.com/sites/CumpleaosdivisionINI"
LISTA_CUMPLE = "aa89fd5b-6bf2-4300-b6fa-e8fc08c2e57f"          # Lista cumpleañeros INI
SITIO_FER = "https://pancanal.sharepoint.com/sites/TestTeam"
LISTA_FER = "8b058874-06cc-490e-acc1-05fa8658cfc6"              # Calendario Dias Festivos (la usan los flujos de marcaciones)
CARPETA = "/Shared Documents/Calendarios OBS"
CARPETA_SR = "/sites/CumpleaosdivisionINI/Shared Documents/Calendarios OBS"
ANCLA_PAGO = "2025-02-03"   # lunes de pago conocido (feb. 2025); los pagos son lunes cada 14 días
TZ = "SA Pacific Standard Time"
MESES = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"]
DIAS = ["Domingo", "Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado"]
X0, PASO_X, ANCHO = 268, 191, 180          # columnas (medidas del calendario de ejemplo)
GEO = {5: (182, 168), 6: (151, 138)}        # filas: (paso, alto)

# ---------------------------------------------------------------- plantilla HTML (diseño de 1920×1080 escalado a una página de 5120×2880 px → PNG 3840×2160)
CSS = """@page { size: 5120px 2880px; margin: 0; }
html, body { margin: 0; padding: 0; background: #ffffff; }
#c { position: relative; width: 1920px; height: 1080px; overflow: hidden; background: #ffffff; transform: scale(2.6666667); transform-origin: 0 0;
  font-family: "Open Sans", Calibri, Arial, sans-serif; }
.titulo { position: absolute; left: 268px; width: 1250px; top: 4px; text-align: center; font-family: Calibri, "Open Sans", Arial, sans-serif;
  font-weight: bold; font-size: 49px; color: #0E3D67; }
.barra { position: absolute; left: 23px; top: 57px; width: 211px; height: 993px; background: #0E3D67; border-radius: 12px; }
.mes { position: absolute; left: 23px; top: 57px; width: 211px; height: 993px; display: flex; align-items: center; justify-content: center; }
.mes span { display: block; transform: rotate(-90deg); white-space: nowrap; color: #ffffff; line-height: 1; font-family: "Open Sans", Arial, sans-serif; }
.dia { position: absolute; top: 73px; width: 180px; height: 68px; border-radius: 12px; background: #0F395F; color: #ffffff; text-align: center;
  font-family: Calibri, "Open Sans", Arial, sans-serif; font-weight: bold; font-size: 27px; line-height: 68px; }
.dia.dom { background: #A6A6A6; }
.cel { position: absolute; width: 180px; }
.cel .fondo { position: absolute; left: 0; top: 0; right: 0; bottom: 0; box-sizing: border-box; border: 1.3px solid #4E6478; border-radius: 12px; }
.cel.pag .fondo { background: #567894; border-color: #567894; }
.cel.fer .fondo { background: #C00000; border-color: #C00000; }
.cel.opc .fondo { background: #A2C6E6; border-color: #7F9DB9; }
.cel .num { position: absolute; left: 17px; top: 10px; font-size: 28px; color: #1B3A5C; }
.cel .nom { position: absolute; left: 4px; right: 4px; top: 42px; bottom: 22px; display: flex; flex-direction: column; justify-content: center;
  align-items: center; text-align: center; font-size: 21px; line-height: 1.2; color: #262626; }
.cel .nom div { margin: 1px 0; }
.cel.n3 .nom { font-size: 18px; } .cel.n4 .nom { font-size: 15.5px; line-height: 1.12; }
.f6 .cel .nom { top: 38px; bottom: 8px; font-size: 19px; } .f6 .cel.n3 .nom { font-size: 16px; } .f6 .cel.n4 .nom { font-size: 14px; }
.cel.pag .num, .cel.pag .nom, .cel.fer .num, .cel.fer .nom { color: #ffffff; }
.globos { position: absolute; left: 0; top: 0; }
.leyenda { position: absolute; left: 1645px; top: 948px; font-size: 20px; color: #262626; }
.leyenda div { height: 39px; line-height: 30px; }
.leyenda span { display: inline-block; width: 30px; height: 30px; border-radius: 5px; vertical-align: top; margin-right: 12px; }
.ad-der { position: absolute; left: 1597px; top: 0; width: 323px; height: 900px; }
.ad-bar { position: absolute; left: 70px; top: 10px; width: 135px; height: 140px; }"""

# Globos opacos (sin transparencia: Adobe apaga los colores de las páginas con transparencias). Van detrás de la cuadrícula.
_ONDA = "q-10 15 0 30" + " t0 30" * 8
GLOBOS = ('<svg class="globos" width="1920" height="1080" viewBox="0 0 1920 1080">'
          f'<path d="M745 640 {_ONDA}" fill="none" stroke="#D9D9D9" stroke-width="6"/>'
          f'<path d="M1078 660 {_ONDA}" fill="none" stroke="#BBCAD7" stroke-width="6"/>'
          f'<path d="M917 787 {_ONDA}" fill="none" stroke="#EDB5B5" stroke-width="6"/>'
          '<circle cx="740" cy="460" r="150" fill="#D9D9D9"/><path d="M745 612 l-14 28 h28 z" fill="#D9D9D9"/>'
          '<circle cx="1085" cy="490" r="137" fill="#BBCAD7"/><path d="M1078 626 l-33 34 h66 z" fill="#BBCAD7"/>'
          '<circle cx="917" cy="640" r="107" fill="#EDB5B5"/><path d="M917 745 l-33 42 h66 z" fill="#EDB5B5"/></svg>')

LEYENDA = ('<div class="leyenda"><div><span style="background:#567894"></span>Día de pago</div>'
           '<div><span style="background:#C00000"></span>Día feriado</div>'
           '<div><span style="background:#A2C6E6;border:1px solid #7F9DB9;box-sizing:border-box"></span>Día opcional</div></div>')

ENCABEZADOS = "".join(f'<div class="dia{" dom" if i == 0 else ""}" style="left:{X0 + i * PASO_X}px">{d}</div>' for i, d in enumerate(DIAS))

PLANTILLA = ('<!doctype html><html lang="es"><head><meta charset="utf-8"><title>Cumpleaños INI</title><style>' + CSS + '</style></head>'
             '<body><div id="c" class="{{CLASE}}"><div class="titulo">Cumpleaños de la División de Ingeniería</div>'
             '<div class="barra"></div><div class="mes"><span style="font-size:{{TAM_MES}}px">{{TEXTO_MES}}</span></div>'
             + ENCABEZADOS + GLOBOS + '{{CELDAS}}' + LEYENDA + '{{ADORNO}}</div></body></html>')

# Firma de un PNG de 3840×2160: los primeros 24 bytes (firma + IHDR con ancho y alto) en base64.
FIRMA_PNG = base64.b64encode(bytes.fromhex("89504E470D0A1A0A0000000D49484452") + (3840).to_bytes(4, "big") + (2160).to_bytes(4, "big")).decode()


# ---------------------------------------------------------------- vista previa local (misma lógica que el flujo)
def nombre_bonito(t):
    t = (t or "").strip()
    if "," in t:
        partes = t.split(",")
        t = partes[-1].strip() + " " + partes[0].strip()
    pal = ["" if not w else w[0].upper() + w[1:].lower() for w in t.split(" ")]
    return " ".join(pal).strip().replace("  ", " ").replace("&", "&amp;")


def vista_local(anio, mes, cumple, feriados, der_b64, bar_b64):
    mes1 = dt.date(anio, mes, 1)
    dias = calendar.monthrange(anio, mes)[1]
    desfase = (mes1.weekday() + 1) % 7
    filas = max(5, -(-(desfase + dias) // 7))
    paso, alto = GEO[6 if filas == 6 else 5]
    nombres = {}
    for x in sorted([c for c in cumple if c.get("FechaParaCalendario")], key=lambda c: c["Title"]):
        f = dt.datetime.fromisoformat(x["FechaParaCalendario"].replace("Z", "+00:00")) - dt.timedelta(hours=5)
        if f.month == mes:
            nombres[f.day] = nombres.get(f.day, "") + "<div>" + nombre_bonito(x["Title"]) + "</div>"
    fer = {(dt.datetime.fromisoformat(f["Fecha"].replace("Z", "+00:00")) - dt.timedelta(hours=5)).date() for f in feriados}
    ancla = dt.date.fromisoformat(ANCLA_PAGO)
    k0 = ((mes1 - dt.timedelta(days=20)) - ancla).days // 14
    pagos = set()
    for k in range(k0, k0 + 6):
        c = ancla + dt.timedelta(days=14 * k)
        for atras in (0, 3, 4, 5):
            if atras == 5 or c - dt.timedelta(days=atras) not in fer:
                pagos.add(c - dt.timedelta(days=atras)); break
    celdas = ""
    for i in range(7 * filas):
        d = i + 1 - desfase
        valido = 1 <= d <= dias
        col, fila = i % 7, i // 7
        fecha = mes1 + dt.timedelta(days=i - desfase)
        tipo = "vac" if not valido else "fer" if fecha in fer else "pag" if fecha in pagos else "opc" if col == 5 else ""
        nom = nombres.get(d, "") if valido else ""
        n = min(4, nom.count("<div>"))
        celdas += (f'<div class="cel {tipo} n{n}" style="left:{X0 + col * PASO_X}px;top:{176 + fila * paso}px;height:{alto}px"><div class="fondo"></div>'
                   + (f'<div class="num">{d}</div><div class="nom">{nom}</div>' if valido else "") + "</div>")
    texto = f"{MESES[mes - 1]} {anio}"
    adorno = (f'<img class="ad-der" src="data:image/png;base64,{der_b64}">' if der_b64 else "") +              (f'<img class="ad-bar" src="data:image/png;base64,{bar_b64}">' if bar_b64 else "")
    return (PLANTILLA.replace("{{CLASE}}", "f6" if filas == 6 else "f5").replace("{{TAM_MES}}", str(min(100, 1480 // len(texto))))
            .replace("{{TEXTO_MES}}", texto).replace("{{CELDAS}}", celdas).replace("{{ADORNO}}", adorno)), sorted(pagos), sorted(fer)


# ---------------------------------------------------------------- definición del flujo
def lit(s):
    """Texto literal dentro de una expresión."""
    return "'" + s.replace("'", "''") + "'"


def sp(op, params, run_after, dataset=SITIO, extra=None):
    a = {"type": "OpenApiConnection", "runAfter": run_after,
         "inputs": {"parameters": dict({"dataset": dataset}, **params) if dataset else params,
                    "host": {"apiId": "/providers/Microsoft.PowerApps/apis/shared_sharepointonline", "connectionName": "shared_sharepointonline", "operationId": op},
                    "authentication": "@parameters('$authentication')"}}
    if extra:
        for k, v in extra.items():
            (a["inputs"] if k == "retryPolicy" else a)[k] = v
    return a


def ok(*nombres, estados=("Succeeded",)):
    return {n: list(estados) for n in nombres}


def fecha_local(v, fmt):
    """Fecha de SharePoint en hora de Panamá: el conector entrega las columnas de solo fecha sin zona («2026-01-02T00:00:00»)
    y otras en UTC («…Z»)."""
    return f"if(endsWith({v}, 'Z'), convertFromUtc({v}, '{TZ}', '{fmt}'), formatDateTime({v}, '{fmt}'))"


REINTENTO = {"retryPolicy": {"type": "exponential", "count": 4, "interval": "PT30S", "minimumInterval": "PT20S", "maximumInterval": "PT5M"}}
MES1 = "outputs('Mes1')"
DM = "outputs('Datos_mes')"
FER = "outputs('Feriados_texto')"
PAG = "outputs('Pagos_texto')"


def definicion(mes_prueba="", prueba=False):
    hol = lambda x: f"contains({FER}, concat('|', {x}, '|'))"
    a = {}
    a["Inicializar_mes_a_generar"] = {"type": "InitializeVariable", "runAfter": {}, "inputs": {"variables": [
        {"name": "MesAGenerar", "type": "string", "value": mes_prueba}]},
        "description": "Vacío = el mes siguiente. Para regenerar un mes concreto, escriba aaaa-mm (por ejemplo 2027-01)."}
    a["Inicializar_nombres"] = {"type": "InitializeVariable", "runAfter": ok("Inicializar_mes_a_generar"),
                                "inputs": {"variables": [{"name": "Nombres", "type": "object", "value": {}}]}}
    a["Mes1"] = {"type": "Compose", "runAfter": ok("Inicializar_nombres"),
                 "inputs": f"@if(empty(variables('MesAGenerar')), formatDateTime(startOfMonth(addDays(startOfMonth(convertFromUtc(utcNow(), '{TZ}')), 32)), 'yyyy-MM-dd'), concat(variables('MesAGenerar'), '-01'))"}
    nombres_meses = "createArray(" + ", ".join(lit(m) for m in MESES) + ")"
    a["Datos_mes"] = {"type": "Compose", "runAfter": ok("Mes1"), "inputs": {
        "mes": f"@int(formatDateTime({MES1}, 'MM'))",
        "mm": f"@formatDateTime({MES1}, 'MM')",
        "anio": f"@formatDateTime({MES1}, 'yyyy')",
        "nombre": f"@{nombres_meses}[sub(int(formatDateTime({MES1}, 'MM')), 1)]",
        "dias": f"@dayOfMonth(addDays(startOfMonth(addDays({MES1}, 32)), -1))",
        "desfase": f"@dayOfWeek({MES1})",
        "desde": f"@addDays({MES1}, -25, 'yyyy-MM-dd')",
        "hasta": f"@addDays({MES1}, 45, 'yyyy-MM-dd')"}}
    filas = f"max(5, div(add(add({DM}?['desfase'], {DM}?['dias']), 6), 7))"
    a["Geometria"] = {"type": "Compose", "runAfter": ok("Datos_mes"), "inputs": {
        "filas": f"@{filas}",
        "paso": f"@if(equals({filas}, 6), {GEO[6][0]}, {GEO[5][0]})",
        "alto": f"@if(equals({filas}, 6), {GEO[6][1]}, {GEO[5][1]})",
        "clase": f"@if(equals({filas}, 6), 'f6', 'f5')",
        "texto_mes": f"@concat({DM}?['nombre'], ' ', {DM}?['anio'])",
        "tam_mes": f"@min(100, div(1480, length(concat({DM}?['nombre'], ' ', {DM}?['anio']))))",
        "archivo": f"@concat('Cumpleaños INI ', {DM}?['nombre'], ' ', {DM}?['anio'], '.png')"}}
    a["Obtener_cumpleanos"] = sp("GetItems", {"table": LISTA_CUMPLE, "$top": 5000}, ok("Geometria"), extra=REINTENTO)
    fpc = "coalesce(item()?['FechaParaCalendario'], '1900-01-01T05:00:00Z')"
    a["Cumpleanos_del_mes"] = {"type": "Query", "runAfter": ok("Obtener_cumpleanos"), "inputs": {
        "from": "@body('Obtener_cumpleanos')?['value']",
        "where": f"@and(not(empty(item()?['FechaParaCalendario'])), equals(int({fecha_local(fpc, 'MM')}), {DM}?['mes']))"}}
    t = "items('Por_persona')?['Title']"
    a["Por_persona"] = {"type": "Foreach", "runAfter": ok("Cumpleanos_del_mes"), "foreach": "@sort(body('Cumpleanos_del_mes'), 'Title')",
                        "runtimeConfiguration": {"concurrency": {"repetitions": 1}}, "actions": {
        "Nombre_ordenado": {"type": "Compose", "runAfter": {},
                            "inputs": f"@if(contains(coalesce({t}, ''), ','), concat(trim(last(split({t}, ','))), ' ', trim(first(split({t}, ',')))), trim(coalesce({t}, '')))"},
        "Palabras": {"type": "Select", "runAfter": ok("Nombre_ordenado"), "inputs": {
            "from": "@split(outputs('Nombre_ordenado'), ' ')",
            "select": "@if(empty(item()), '', concat(toUpper(substring(item(), 0, 1)), toLower(substring(item(), 1, sub(length(item()), 1)))))"}},
        "Clave_dia": {"type": "Compose", "runAfter": ok("Palabras"),
                      "inputs": f"@concat('d', string(int({fecha_local(chr(105) + "tems('Por_persona')?['FechaParaCalendario']", 'dd')})))"},
        "Nombres_nuevo": {"type": "Compose", "runAfter": ok("Clave_dia"), "inputs":
            "@setProperty(variables('Nombres'), outputs('Clave_dia'), concat(coalesce(variables('Nombres')?[outputs('Clave_dia')], ''), '<div>', "
            "replace(replace(trim(join(body('Palabras'), ' ')), '  ', ' '), '&', '&amp;'), '</div>'))"},
        "Guardar_nombres": {"type": "SetVariable", "runAfter": ok("Nombres_nuevo"), "inputs": {"name": "Nombres", "value": "@outputs('Nombres_nuevo')"}}}}
    a["Obtener_feriados"] = sp("GetItems", {"table": LISTA_FER, "$top": 500,
                                             "$filter": f"Fecha ge '@{{{DM}?['desde']}}' and Fecha le '@{{{DM}?['hasta']}}'"},
                               ok("Por_persona"), dataset=SITIO_FER, extra=REINTENTO)
    a["Fechas_feriados"] = {"type": "Select", "runAfter": ok("Obtener_feriados"), "inputs": {
        "from": "@body('Obtener_feriados')?['value']",
        "select": f"@{fecha_local(chr(99) + "oalesce(item()?['Fecha'], '1900-01-01T05:00:00Z')", 'yyyy-MM-dd')}"}}
    a["Feriados_texto"] = {"type": "Compose", "runAfter": ok("Fechas_feriados"), "inputs": "@concat('|', join(body('Fechas_feriados'), '|'), '|')"}
    k0 = f"div(div(sub(ticks(addDays({MES1}, -20)), ticks('{ANCLA_PAGO}T00:00:00Z')), 864000000000), 14)"
    a["Lunes_de_pago"] = {"type": "Select", "runAfter": ok("Feriados_texto"), "inputs": {
        "from": "@range(0, 6)",
        "select": f"@addDays('{ANCLA_PAGO}T00:00:00Z', mul(14, add({k0}, item())), 'yyyy-MM-dd')"}}
    d3, d4, d5 = (f"addDays(item(), -{n}, 'yyyy-MM-dd')" for n in (3, 4, 5))
    a["Dias_de_pago"] = {"type": "Select", "runAfter": ok("Lunes_de_pago"), "inputs": {
        "from": "@body('Lunes_de_pago')",
        "select": f"@if(not({hol('item()')}), item(), if(not({hol(d3)}), {d3}, if(not({hol(d4)}), {d4}, {d5})))"},
        "description": f"Pago: lunes cada 14 días desde el {ANCLA_PAGO}; si es feriado, el día hábil anterior."}
    a["Pagos_texto"] = {"type": "Compose", "runAfter": ok("Dias_de_pago"), "inputs": "@concat('|', join(body('Dias_de_pago'), '|'), '|')"}
    d = f"sub(add(item(), 1), {DM}?['desfase'])"
    a["Dias_celda"] = {"type": "Select", "runAfter": ok("Pagos_texto"), "inputs": {
        "from": "@range(0, mul(7, outputs('Geometria')?['filas']))",
        "select": {"d": f"@{d}",
                   "valido": f"@and(greaterOrEquals({d}, 1), lessOrEquals({d}, {DM}?['dias']))",
                   "col": "@mod(item(), 7)", "fila": "@div(item(), 7)",
                   "fecha": f"@addDays({MES1}, sub(item(), {DM}?['desfase']), 'yyyy-MM-dd')"}}}
    it = "item()?"
    noms = f"if({it}['valido'], coalesce(variables('Nombres')?[concat('d', string({it}['d']))], ''), '')"
    tipo = (f"if(not({it}['valido']), 'vac', if({hol(it + chr(91) + chr(39) + 'fecha' + chr(39) + chr(93))}, 'fer', "
            f"if(contains({PAG}, concat('|', {it}['fecha'], '|')), 'pag', if(equals({it}['col'], 5), 'opc', ''))))")
    a["Celdas"] = {"type": "Select", "runAfter": ok("Dias_celda"), "inputs": {
        "from": "@body('Dias_celda')",
        "select": (f"@concat('<div class=\"cel ', {tipo}, ' n', string(min(4, sub(length(split({noms}, '<div>')), 1))), "
                   f"'\" style=\"left:', string(add({X0}, mul({it}['col'], {PASO_X}))), 'px;top:', "
                   f"string(add(176, mul({it}['fila'], outputs('Geometria')?['paso']))), 'px;height:', string(outputs('Geometria')?['alto']), "
                   f"'px\"><div class=\"fondo\"></div>', if({it}['valido'], concat('<div class=\"num\">', string({it}['d']), "
                   f"'</div><div class=\"nom\">', {noms}, '</div>'), ''), '</div>')")}}
    a["Archivos_adornos"] = sp("HttpRequest", {"parameters/method": "GET",
                                                "parameters/uri": f"_api/web/GetFolderByServerRelativeUrl('{CARPETA_SR}/Adornos')/Files?$select=Name",
                                                "parameters/headers": {"Accept": "application/json;odata=nometadata"}}, ok("Celdas"))
    lista = "string(body('Archivos_adornos'))"
    arch = lambda suf: f"concat('Adornos ', {DM}?['mm'], '{suf}.png')"
    a["Nombres_adornos"] = {"type": "Compose", "runAfter": ok("Archivos_adornos", estados=("Succeeded", "Failed")), "inputs": {
        "derecha": f"@if(contains({lista}, concat('\"', {arch('')}, '\"')), {arch('')}, if(contains({lista}, '\"Adornos general.png\"'), 'Adornos general.png', ''))",
        "barra": f"@if(contains({lista}, concat('\"', {arch(' barra')}, '\"')), {arch(' barra')}, '')"},
        "description": "Franja derecha: «Adornos MM.png» o, si no existe, «Adornos general.png» (646×1800 px). Sobre la barra: «Adornos MM barra.png» (270×280 px), opcional."}
    for clave, accion in (("derecha", "Leer_adorno_derecha"), ("barra", "Leer_adorno_barra")):
        a[f"Hay_adorno_{clave}"] = {"type": "If", "runAfter": ok("Nombres_adornos") if clave == "derecha" else ok("Hay_adorno_derecha"),
            "expression": {"not": {"equals": [f"@outputs('Nombres_adornos')?['{clave}']", ""]}},
            "actions": {accion: sp("GetFileContentByPath", {"path": f"@{{concat('{CARPETA}/Adornos/', outputs('Nombres_adornos')?['{clave}'])}}",
                                                            "inferContentType": False}, {})}, "else": {"actions": {}}}
    img = lambda accion, clase: (f"if(equals(actions('{accion}')?['status'], 'Succeeded'), concat('<img class=\"{clase}\" src=\"data:image/png;base64,', "
                                 f"actions('{accion}')?['outputs']?['body']?['$content'], '\">'), '')")
    a["Adorno_html"] = {"type": "Compose", "runAfter": ok("Hay_adorno_barra"), "inputs":
        f"@concat({img('Leer_adorno_derecha', 'ad-der')}, {img('Leer_adorno_barra', 'ad-bar')})"}
    html = (PLANTILLA.replace("{{CLASE}}", "@{outputs('Geometria')?['clase']}").replace("{{TAM_MES}}", "@{outputs('Geometria')?['tam_mes']}")
            .replace("{{TEXTO_MES}}", "@{outputs('Geometria')?['texto_mes']}").replace("{{CELDAS}}", "@{join(body('Celdas'), '')}")
            .replace("{{ADORNO}}", "@{outputs('Adorno_html')}"))
    a["Html"] = {"type": "Compose", "runAfter": ok("Adorno_html"), "inputs": html}
    a["Html_a_zip"] = {"type": "OpenApiConnection", "runAfter": ok("Html"), "inputs": {**REINTENTO, "parameters": {
        "source": "sites/pancanal.sharepoint.com,958fd4c5-f244-4af4-8724-92c90c061583,d6f2ad4d-5bb3-4c05-a3bf-b7c9e2e819e1",
        "drive": "b!xdSPlUTy9EqHJJLJDAYVg02t8tazWwVMo7-3yeLoGeEMx9oW7kagRZ3xSV1gxQUW", "file": "016BTY2DEGWSKR7LEIHZBZVWJ3RR2UEYML",
        "scriptId": "ms-officescript%3A%2F%2Fonedrive_business_itemlink%2F01ZI33NMDBFJLRQZPONJBZV6ZFDWUYTWIJ",
        "ScriptParameters/htmlBase64": "@base64(outputs('Html'))"},
        "host": {"apiId": "/providers/Microsoft.PowerApps/apis/shared_excelonlinebusiness", "connectionName": "shared_excelonlinebusiness", "operationId": "RunScriptProd"},
        "authentication": "@parameters('$authentication')"},
        "description": "Office Script CrearZipHtml (el mismo de OPPSconsolidadoPDF) sobre /Plantillas/OPPSzip.xlsx del sitio OPPS."}
    adobe = lambda op, params, ra: {"type": "OpenApiConnection", "runAfter": ra, "inputs": {**REINTENTO, "parameters": params,
        "host": {"apiId": "/providers/Microsoft.PowerApps/apis/shared_adobepdftools", "connectionName": "shared_adobepdftools", "operationId": op},
        "authentication": "@parameters('$authentication')"}}
    a["Html_a_pdf"] = adobe("CreatePDFFromStaticHtml", {"pageSize": "Default", "inputFileName": "calendario.zip", "includeHeaderFooter": False, "x-region-value": "-ue1",
        "InputFile0/body": "@json(concat('{\"$content-type\":\"application/zip\",\"$content\":\"', body('Html_a_zip')?['result'], '\"}'))"}, ok("Html_a_zip"))
    a["Pdf_a_png"] = adobe("ExportPDFToImage", {"inputFileName": "calendario.pdf", "targetFormat": "PNG", "x-region-value": "-ue1",
        "InputFile0/body": "@body('Html_a_pdf')?['fileContent']"}, ok("Html_a_pdf"))
    a["Guardar_zip_temporal"] = sp("CreateFile", {"folderPath": f"{CARPETA}/_temporal", "name": "@{concat('calendario_', utcNow('yyyyMMddHHmmss'), '.zip')}",
                                                   "body": "@body('Pdf_a_png')?['fileContent']"}, ok("Pdf_a_png"))
    a["Extraer_png"] = sp("ExtractFolderV2", {"source": "@outputs('Guardar_zip_temporal')?['body/Path']",
                                              "destination": f"@{{concat('{CARPETA}/_temporal/', utcNow('yyyyMMddHHmmss'))}}", "overwrite": True},
                          ok("Guardar_zip_temporal"))
    a["Png_extraido"] = {"type": "Query", "runAfter": ok("Extraer_png"), "inputs": {
        "from": "@body('Extraer_png')", "where": "@endsWith(toLower(coalesce(item()?['Name'], '')), '.png')"}}
    a["Leer_png"] = sp("GetFileContent", {"id": "@first(body('Png_extraido'))?['Id']", "inferContentType": False}, ok("Png_extraido"))
    nombre_final = "@{outputs('Geometria')?['archivo']}" if not prueba else "@{concat('PRUEBA - ', outputs('Geometria')?['archivo'])}"
    a["Guardar_png"] = sp("CreateFile", {"folderPath": CARPETA, "name": nombre_final, "body": "@body('Leer_png')"}, ok("Leer_png"))
    a["Borrar_temporales"] = sp("HttpRequest", {"parameters/method": "POST",
                                                 "parameters/uri": f"_api/web/GetFolderByServerRelativeUrl('{CARPETA_SR}/_temporal')/recycle()",
                                                 "parameters/headers": {"Accept": "application/json;odata=nometadata"}}, ok("Guardar_png"),
                                extra={"description": "Manda a la papelera la carpeta _temporal (zip de Adobe y PNG extraído)."})
    a["Verificar_png"] = sp("GetFileContentByPath", {"path": "@outputs('Guardar_png')?['body/Path']", "inferContentType": False},
                            ok("Borrar_temporales", estados=("Succeeded", "Failed")))
    a["Png_valido"] = {"type": "If", "runAfter": ok("Verificar_png"),
                       "expression": {"and": [{"startsWith": [f"@coalesce(body('Verificar_png')?['$content'], '')", FIRMA_PNG]},
                                              {"greater": ["@length(coalesce(body('Verificar_png')?['$content'], ''))", 150000]}]},
                       "description": "La imagen guardada debe ser un PNG de 3840×2160 (4K).",
                       "actions": {"Resultado_calendario": {"type": "Compose", "runAfter": {}, "inputs": {
                           "archivo": f"@concat('{SITIO}', outputs('Guardar_png')?['body/Path'])",
                           "bytes": "@outputs('Guardar_png')?['body/Size']", "mes": "@outputs('Geometria')?['texto_mes']"}}},
                       "else": {"actions": {"Imagen_no_valida": {"type": "Terminate", "runAfter": {}, "inputs": {
                           "runStatus": "Failed", "runError": {"code": "PNG_NO_VALIDO",
                                                               "message": "@{concat('La imagen guardada no es un PNG de 3840x2160: ', outputs('Guardar_png')?['body/Path'])}"}}}}}}
    if prueba:  # devuelve el PNG para revisarlo y borra el archivo de prueba
        a["Borrar_prueba"] = sp("HttpRequest", {"parameters/method": "POST",
                                                 "parameters/uri": f"_api/web/GetFileByServerRelativeUrl('/sites/CumpleaosdivisionINI@{{outputs('Guardar_png')?['body/Path']}}')/recycle()",
                                                 "parameters/headers": {"Accept": "application/json;odata=nometadata"}}, ok("Png_valido", estados=("Succeeded", "Failed")))
    trig = {"Recurrence": {"type": "Recurrence", "recurrence": {"frequency": "Month", "interval": 1, "startTime": "2026-11-28T05:00:00", "timeZone": TZ,
                                                                "schedule": {"monthDays": [28], "hours": ["5"], "minutes": [0]}}}}
    return {"$schema": "https://schema.management.azure.com/providers/Microsoft.Logic/schemas/2016-06-01/workflowdefinition.json#",
            "contentVersion": "1.0.0.0",
            "parameters": {"$authentication": {"defaultValue": {}, "type": "SecureObject"}, "$connections": {"defaultValue": {}, "type": "Object"}},
            "triggers": trig, "actions": a}


CONEXIONES = {
    "shared_sharepointonline": {"connectionName": "d991022512f4426b83cdc04b1f790f98", "source": "Embedded", "id": "/providers/Microsoft.PowerApps/apis/shared_sharepointonline", "tier": "NotSpecified"},
    "shared_excelonlinebusiness": {"connectionName": "df0114f64b134220b68d852d0c62100b", "source": "Embedded", "id": "/providers/Microsoft.PowerApps/apis/shared_excelonlinebusiness", "tier": "NotSpecified"},
    "shared_adobepdftools": {"connectionName": "shared-adobepdftools-adad3d28-c233-4055-8b03-778077d2d5c8", "source": "Embedded", "id": "/providers/Microsoft.PowerApps/apis/shared_adobepdftools", "tier": "NotSpecified"},
}

if __name__ == "__main__":
    json.dump({"definition": definicion(), "connectionReferences": CONEXIONES}, open(f"{BASE}/definicion.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(definicion("2026-12", prueba=True), open(f"{BASE}/definicion_prueba.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("definicion.json listo; firma PNG", FIRMA_PNG)
    if len(sys.argv) > 1:
        anio, mes = map(int, sys.argv[1].split("-"))
        s = json.load(open(f"{BASE}/listas.json", encoding="utf-8"))["salida"]
        import os
        ad = f"{BASE}/adornos4k/Adornos {mes:02d}.png"
        ad = ad if os.path.exists(ad) else f"{BASE}/adornos4k/Adornos general.png"
        bar = f"{BASE}/adornos4k/Adornos {mes:02d} barra.png"
        b64 = lambda f: base64.b64encode(open(f, "rb").read()).decode() if os.path.exists(f) else ""
        html, pagos, fer = vista_local(anio, mes, s["C_items"]["value"], s["F_items"]["value"], b64(ad), b64(bar))
        open(f"{BASE}/vista_{anio}-{mes:02d}.html", "w", encoding="utf-8").write(html)
        print("vista lista; pagos", [str(p) for p in pagos if p.month == mes], "feriados", [str(f) for f in fer if f.month == mes])
