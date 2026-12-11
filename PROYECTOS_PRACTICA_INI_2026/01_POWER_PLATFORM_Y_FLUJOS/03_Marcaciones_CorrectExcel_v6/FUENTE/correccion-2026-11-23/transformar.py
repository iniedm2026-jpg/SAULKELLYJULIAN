# Cambios pedidos el 23/11/2026 en los 16 flujos "CorrectExcel+Message v6 HTTP AUTO" (marcaciones):
#  C1 Sin correo de supervisor (o sin próxima marcación) el flujo no arranca: Condition_5 manda a varInicioFlujo=false
#     y Condition_InicioFlujo_12 exige además varEmailSup con valor.
#  C2 Celdas vacías como 0 antes de float(): coalesce(x,'0') no cubre el "" que devuelve Excel.
#  C3 (solo SUPERVISORES) Condition_DayOfWeek0or6 sin fecha = no es fin de semana (antes: int('') fallaba).
#  C4 Una fila con error en Apply_to_each_1 ya no salta la revisión: Delay_7 corre también si el bucle falló.
#  C5 La revisión (Apply_to_each) recorre solo filas con fecha (las incompletas fallaban en todas sus ramas).
import json, glob, os, sys, re, uuid, copy
sys.stdout.reconfigure(encoding="utf-8")
EMAIL = lambda o: f"coalesce({o}?['Supervisor/Email'], {o}?['Supervisor']?['Email'], '')"
NO_EMAIL = lambda o: {"equals": [f"@empty(trim(string({EMAIL(o)})))", True]}
RE_C0 = re.compile(r"coalesce\(\s*(items\('Apply_to_each(?:_1)?'\)\?\['[^']+'\])\s*,\s*'0'\s*\)")
def c2(o, n):
    if isinstance(o, str):
        nuevo, k = RE_C0.subn(lambda m: f"if(empty(trim(string(coalesce({m.group(1)}, '')))), '0', string({m.group(1)}))", o)
        n[0] += k; return nuevo
    if isinstance(o, dict): return {k: c2(v, n) for k, v in o.items()}
    if isinstance(o, list): return [c2(v, n) for v in o]
    return o
def find(acts, name):
    for k, v in (acts or {}).items():
        if k == name: return acts, v
        for sub in [v.get("actions"), (v.get("else") or {}).get("actions")] + [c.get("actions") for c in (v.get("cases") or {}).values()]:
            if sub:
                r = find(sub, name)
                if r: return r
    return None
for f in sorted(glob.glob("original/*.json")):
    sec = os.path.basename(f)[:-5]
    d = json.load(open(f, encoding="utf-8")); log = []
    a = d["definition"]["actions"]
    # C1
    _, c5 = find(a, "Condition_5")
    ex = c5["expression"]
    if "For_each" in a:  # INIE-SM: Condition_5 dentro de un For_each sobre los elementos
        assert ex["or"][0] == {"equals": ["@length(items('For_each')?['ProximaMarcacion'])", 0]}, ex
        ex["or"][0] = {"equals": ["@length(coalesce(items('For_each')?['ProximaMarcacion'], ''))", 0]}
        ex["or"].append(NO_EMAIL("items('For_each')"))
        log.append("C1 Condition_5 (SM): próxima marcación nula sin error + sin correo")
    else:
        prim = "first(outputs('Get_items')?['body/value'])"
        claus = ex.get("and") or ex.get("or")
        assert claus[0] == {"equals": ["@length(body('Get_items')?['value'])", 0]}, ex
        c5["expression"] = {"or": claus + [NO_EMAIL(prim), {"equals": [f"@empty({prim}?['ProximaMarcacion'])", True]}]}
        log.append(f"C1 Condition_5: {len(claus)} cláusula(s) previas + sin correo + sin próxima marcación")
    ci = a["Condition_InicioFlujo_12"]
    assert ci["expression"] == {"and": [{"not": {"equals": ["@variables('varInicioFlujo')", False]}}]}
    ci["expression"]["and"].append({"not": {"equals": ["@empty(trim(string(coalesce(variables('varEmailSup'), ''))))", True]}})
    log.append("C1 Condition_InicioFlujo_12: exige varEmailSup")
    # C3
    r = find(a, "Condition_DayOfWeek0or6")
    if r:
        cd = r[1]; vieja = "@dayOfWeek(addDays('1899-12-30', int(items('Apply_to_each_1')?['Date'])))\r\n"
        nueva = "@dayOfWeek(addDays('1899-12-30', int(if(empty(trim(string(coalesce(items('Apply_to_each_1')?['Date'], '')))), '2', string(items('Apply_to_each_1')?['Date'])))))"
        for c in cd["expression"]["or"]:
            assert c["equals"][0] == vieja, c
            c["equals"][0] = nueva
        log.append("C3 Condition_DayOfWeek0or6: sin fecha = lunes 1/1/1900 (no es fin de semana)")
    # C4
    sc_acts, d7 = find(a, "Delay_7")
    assert d7["runAfter"] == {"Apply_to_each_1": ["Succeeded"]}
    d7["runAfter"] = {"Apply_to_each_1": ["Succeeded", "Failed"]}
    log.append("C4 Delay_7 corre también si Apply_to_each_1 falló")
    # C5
    assert "List_rows_present_in_a_table_1" in sc_acts and "Filtrar_filas_con_fecha" not in sc_acts
    sc_acts["Filtrar_filas_con_fecha"] = {
        "runAfter": {"List_rows_present_in_a_table_1": ["Succeeded"]},
        "metadata": {"operationMetadataId": str(uuid.uuid4())},
        "type": "Query",
        "inputs": {
            "from": "@coalesce(outputs('List_rows_present_in_a_table_1')?['body/value'], json('[]'))",
            "where": "@not(empty(trim(string(coalesce(item()?['Date'], '')))))",
        },
        "description": "Deja fuera las filas sin fecha (incompletas) para que no tumben la revisión. 23/11/2026.",
    }
    ae = ci["actions"]["Apply_to_each"]
    assert ae["foreach"] == "@outputs('List_rows_present_in_a_table_1')?['body/value']"
    ae["foreach"] = "@body('Filtrar_filas_con_fecha')"
    log.append("C5 Apply_to_each recorre body('Filtrar_filas_con_fecha')")
    # C2
    n = [0]
    d["definition"] = c2(d["definition"], n)
    log.append(f"C2 vacío como 0 antes de float(): {n[0]} expresiones")
    json.dump(d, open(f"modificado/{sec}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"{sec:18} " + " | ".join(log))
