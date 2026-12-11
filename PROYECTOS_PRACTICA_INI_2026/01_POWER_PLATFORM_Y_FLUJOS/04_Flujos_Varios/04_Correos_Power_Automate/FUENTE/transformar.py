"""Cambia todos los envíos "Send an email (V2)" (Outlook de caejaen) de los flujos OPPS* y ENT* por
"Send an email notification (V3)" del conector Mail (remitente Microsoft Power Automate).
- Mail no tiene Importancia: si era High, el asunto lleva "IMPORTANTE - " (salvo si ya dice URGENTE).
- Mail admite un solo adjunto: los informes van como enlaces en el cuerpo; el consolidado adjunta solo el documento final.
- Reintento fijo de 1 min x 10 por el límite del conector (5 correos cada 5 min por conexión).
Lee original/*.json y escribe modificado/*.json (solo los flujos que cambian)."""
import copy
import glob
import json
import os
import re

CONEXION_MAIL = "shared-sendmail-160a2b09-d910-4472-b5d9-472b88617019"
REF_MAIL = {
    "connectionName": CONEXION_MAIL,
    "source": "Embedded",
    "id": "/providers/Microsoft.PowerApps/apis/shared_sendmail",
    "displayName": "Mail",
    "tier": "Standard",
    "apiName": "sendmail",
    "isProcessSimpleApiReferenceConversionAlreadyDone": False,
}
HOST_MAIL = {"apiId": "/providers/Microsoft.PowerApps/apis/shared_sendmail", "connectionName": "shared_sendmail", "operationId": "SendEmailV3"}
REINTENTO = {"type": "fixed", "count": 10, "interval": "PT1M"}
PREFIJO = "IMPORTANTE - "


def acciones(a):
    """(nombre, acción, contenedor) de todas las acciones, recursivo."""
    for k, v in (a or {}).items():
        yield k, v, a
        if isinstance(v.get("actions"), dict):
            yield from acciones(v["actions"])
        if isinstance(v.get("else"), dict):
            yield from acciones(v["else"].get("actions"))
        for c in (v.get("cases") or {}).values():
            yield from acciones(c.get("actions"))
        if isinstance(v.get("default"), dict):
            yield from acciones(v["default"].get("actions"))


def bloque_enlaces(select):
    return ("@{if(greater(length(body('%s')), 0), concat('<p><strong>Informes:</strong></p><ul>', join(body('%s'), ''), '</ul>'), '')}"
            % (select, select))


def insertar_antes_de_firma(cuerpo, html):
    i = cuerpo.rfind("Atentamente,")
    assert i > 0, "sin firma"
    j = cuerpo.rfind("<p>", 0, i)
    k = cuerpo.rfind("<br>", 0, j)
    pos = k if k > 0 and cuerpo[k:j].strip() == "<br>" else j
    return cuerpo[:pos] + html + "\n\n" + cuerpo[pos:]


def asunto_con_importancia(asunto, imp):
    if imp in (None, "", "Normal", "Low"):
        return asunto
    if "URGENTE" in asunto:
        return asunto
    if imp == "High":
        cond = None
    else:
        assert imp.startswith("@") and not imp.startswith("@{"), imp
        cond = imp[1:]
    if asunto.startswith("@") and not asunto.startswith("@{"):
        # asunto es una expresión completa: se inserta después de la etiqueta "[ESI] ".
        expr = asunto[1:]
        nuevo = f"replace({expr}, '[ESI] ', '[ESI] {PREFIJO}')"
        return f"@if(equals({cond}, 'High'), {nuevo}, {expr})" if cond else "@" + nuevo
    texto = PREFIJO if cond is None else "@{if(equals(%s, 'High'), '%s', '')}" % (cond, PREFIJO)
    m = re.match(r"^\[[^\]]+\] ", asunto)
    return asunto[:m.end()] + texto + asunto[m.end():] if m else texto + asunto


def a_mail(v):
    p = v["inputs"]["parameters"]
    n = {"request/to": p["emailMessage/To"]}
    if "emailMessage/Cc" in p:
        n["request/cc"] = p["emailMessage/Cc"]
    if "emailMessage/Bcc" in p:
        n["request/bcc"] = p["emailMessage/Bcc"]
    n["request/subject"] = asunto_con_importancia(p["emailMessage/Subject"], p.get("emailMessage/Importance"))
    n["request/text"] = p["emailMessage/Body"]
    otros = set(p) - {"emailMessage/To", "emailMessage/Cc", "emailMessage/Bcc", "emailMessage/Subject", "emailMessage/Body", "emailMessage/Importance", "emailMessage/Attachments"}
    assert not otros, otros
    v["inputs"]["host"] = dict(HOST_MAIL)
    v["inputs"]["parameters"] = n
    assert "retryPolicy" not in v["inputs"]
    v["inputs"]["retryPolicy"] = dict(REINTENTO)
    return p.get("emailMessage/Attachments")


def transformar(d):
    defi = d["definition"]
    todas = {k: (v, c) for k, v, c in acciones(defi["actions"])}
    envios = [k for k, (v, _) in todas.items()
              if isinstance(v.get("inputs"), dict) and isinstance(v["inputs"].get("host"), dict)
              and v["inputs"]["host"].get("operationId") == "SendEmailV2"]
    if not envios:
        return None
    nombre = d["displayName"]
    for k in envios:
        v = todas[k][0]
        adj = a_mail(v)
        p = v["inputs"]["parameters"]
        if adj is None:
            continue
        if nombre == "OPPSfinalizarRevisión":
            sel = re.fullmatch(r"@body\('(Informes_para_correo(?:_1)?)'\)", adj).group(1)
            p["request/text"] = insertar_antes_de_firma(p["request/text"], bloque_enlaces(sel))
        elif nombre == "OPPSconsolidadoPDF":
            p["request/text"] = insertar_antes_de_firma(p["request/text"], bloque_enlaces("Enlaces_informes_revision"))
            if adj == "@outputs('Adjuntos_correo_revision')":
                p["request/files"] = "@outputs('Documento_final')?['Contenido']"
                p["request/filenames"] = "@outputs('Documento_final')?['Nombre']"
            else:  # respaldo "_sin_informe": sin adjunto (p. ej. si el PDF supera 10 MB), con enlace al documento del proyecto.
                assert isinstance(adj, list) and len(adj) == 1, adj
                nota = ("<p>No fue posible adjuntar el documento final a este correo. Puede abrirlo aquí: "
                        "<a href=\"@{replace(coalesce(outputs('Adjuntar_al_proyecto')?['body/AbsoluteUri'], ''), ' ', '%20')}\">"
                        "@{outputs('Documento_final')?['Nombre']}</a></p>")
                p["request/text"] = insertar_antes_de_firma(p["request/text"], nota)
        else:
            raise AssertionError(f"adjuntos no previstos en {nombre}/{k}")

    # Enlaces de informes: guardar la URL de cada adjunto y armar la lista HTML.
    li = "@concat('<li><a href=\"', replace(coalesce(item()?['Url'], ''), ' ', '%20'), '\">', item()?['Name'], '</a></li>')"
    if nombre == "OPPSfinalizarRevisión":
        for suf in ("", "_1"):
            val = todas["Agregar_informe" + suf][0]["inputs"]["value"]
            val["Url"] = "@items('Para_cada_informe%s')?['AbsoluteUri']" % suf
            s = todas["Informes_para_correo" + suf][0]
            assert s["type"] == "Select"
            s["inputs"]["select"] = li
    if nombre == "OPPSconsolidadoPDF":
        val = todas["Agregar_informe_revision"][0]["inputs"]["value"]
        val["Url"] = "@items('Para_cada_informe_revision')?['AbsoluteUri']"
        cond, cont = todas["Condicion_tipo_correo"]
        assert cond["runAfter"] == {"Adjuntos_correo_revision": ["Succeeded"]}
        cont["Enlaces_informes_revision"] = {
            "runAfter": {"Adjuntos_correo_revision": ["Succeeded"]},
            "type": "Select",
            "inputs": {"from": "@variables('varInformesRev')", "select": li},
            "description": "Lista HTML con enlaces a los informes de revisión (el conector Mail admite un solo adjunto).",
        }
        cond["runAfter"] = {"Enlaces_informes_revision": ["Succeeded"]}

    refs = d["connectionReferences"]
    assert "shared_sendmail" not in refs
    refs["shared_sendmail"] = dict(REF_MAIL)
    return envios


os.makedirs("modificado", exist_ok=True)
total = 0
for f in sorted(glob.glob("original/*.json")):
    d = json.load(open(f, encoding="utf-8"))
    n = copy.deepcopy(d)
    env = transformar(n)
    if not env:
        continue
    s = json.dumps(n["definition"])
    assert '"SendEmailV2"' not in s
    total += len(env)
    json.dump(n, open("modificado/" + os.path.basename(f), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"{n['displayName']:26} {len(env)} envío(s): {', '.join(env)}")
print("total envíos:", total)
