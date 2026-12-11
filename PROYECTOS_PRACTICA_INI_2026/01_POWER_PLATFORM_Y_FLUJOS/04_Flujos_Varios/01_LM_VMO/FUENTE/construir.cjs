const fs = require("fs"), crypto = require("crypto");
const [src, out] = process.argv.slice(2);
const d = JSON.parse(fs.readFileSync(src, "utf8"));
const SITE = "https://pancanal.sharepoint.com/sites/Lista_VMO";
const VMO = "53c9909e-845c-462e-92a1-40ab89db33d6";
const LM = "LM-Proyectos";
const meta = () => ({ operationMetadataId: crypto.randomUUID() });
const sp = (method, uri, body) => ({
  type: "OpenApiConnection", metadata: meta(),
  inputs: {
    parameters: Object.assign({ dataset: SITE, "parameters/method": method, "parameters/uri": uri,
      "parameters/headers": Object.assign({ Accept: "application/json;odata=nometadata" }, body ? { "Content-Type": "application/json;odata=nometadata" } : {}) },
      body ? { "parameters/body": body } : {}),
    host: { apiId: "/providers/Microsoft.PowerApps/apis/shared_sharepointonline", connectionName: "shared_sharepointonline", operationId: "HttpRequest" },
    authentication: "@parameters('$authentication')",
  },
});
const k = expr => `toLower(trim(coalesce(${expr}, '')))`;
const it = f => `items('Para_cada_proyecto_VMO')?['${f}']`;
const D = f => `outputs('Datos_VMO')?['${f}']`;
const SEP = "§";
const defn = d.definition;
defn.triggers = {
  Recurrence: { type: "Recurrence", recurrence: { frequency: "Day", interval: 1, timeZone: "SA Pacific Standard Time", schedule: { hours: ["6"], minutes: [0] } }, metadata: meta() },
};
defn.actions = {
  Obtener_proyectos_LM: Object.assign(sp("GET", `_api/web/lists/getbytitle('${LM}')/items?$select=ID,Title,NIP,CodigoCC,SIA,SR&$top=5000`), { runAfter: {} }),
  Claves_LM: { runAfter: { Obtener_proyectos_LM: ["Succeeded"] }, metadata: meta(), type: "Select",
    inputs: { from: "@coalesce(body('Obtener_proyectos_LM')?['value'], createArray())",
      select: `@concat('N|', ${k("item()?['Title']")}, '${SEP}NIP|', ${k("item()?['NIP']")}, '${SEP}CC|', ${k("item()?['CodigoCC']")}, '${SEP}SIA|', ${k("item()?['SIA']")}, '${SEP}SR|', ${k("item()?['SR']")})` } },
  Inicializar_varClaves: { runAfter: { Claves_LM: ["Succeeded"] }, metadata: meta(), type: "InitializeVariable",
    inputs: { variables: [{ name: "varClaves", type: "array", value: `@split(join(body('Claves_LM'), '${SEP}'), '${SEP}')` }] } },
  Inicializar_varCreados: { runAfter: { Inicializar_varClaves: ["Succeeded"] }, metadata: meta(), type: "InitializeVariable",
    inputs: { variables: [{ name: "varCreados", type: "integer", value: 0 }] } },
  Obtener_proyectos_VMO: Object.assign(sp("GET", `_api/web/lists(guid'${VMO}')/items?$select=ID,Title,Nombre,NIP,NumeroINI,SR,SIA,AF,Comentarios,Estado,Operacion,Fecha_inicio,FechaEntrega&$orderby=ID asc&$top=5000`), { runAfter: { Inicializar_varCreados: ["Succeeded"] } }),
  Para_cada_proyecto_VMO: {
    runAfter: { Obtener_proyectos_VMO: ["Succeeded"] }, metadata: meta(), type: "Foreach",
    foreach: "@coalesce(body('Obtener_proyectos_VMO')?['value'], createArray())",
    runtimeConfiguration: { concurrency: { repetitions: 1 } },
    actions: {
      Datos_VMO: { runAfter: {}, metadata: meta(), type: "Compose", inputs: {
        nombre: `@if(empty(trim(coalesce(${it("Nombre")}, ''))), trim(coalesce(${it("Title")}, '')), trim(${it("Nombre")}))`,
        nip: `@${k(it("NIP"))}`,
        cc: `@${k(it("NumeroINI"))}`,
        sia: `@${k(it("SIA"))}`,
        sr: `@${k(it("SR"))}` } },
      Proyecto_no_existe_en_LM: { runAfter: { Datos_VMO: ["Succeeded"] }, metadata: meta(), type: "If",
        expression: { and: [ { equals: [
          `@and(not(empty(${D("nombre")})), not(or(contains(variables('varClaves'), concat('N|', toLower(${D("nombre")}))), and(not(empty(${D("nip")})), contains(variables('varClaves'), concat('NIP|', ${D("nip")}))), and(not(empty(${D("cc")})), contains(variables('varClaves'), concat('CC|', ${D("cc")}))), and(not(empty(${D("sia")})), contains(variables('varClaves'), concat('SIA|', ${D("sia")}))), and(not(empty(${D("sr")})), contains(variables('varClaves'), concat('SR|', ${D("sr")}))))))`,
          true ] } ] },
        actions: {
          Datos_nuevo_LM: { runAfter: {}, metadata: meta(), type: "Compose", inputs: {
            Title: `@${D("nombre")}`,
            CodigoCC: `@${it("NumeroINI")}`,
            TipoProyecto: `@if(contains(string(coalesce(${it("Operacion")}, '')), 'Inversi'), 'Inversión', if(contains(string(coalesce(${it("Operacion")}, '')), 'Operaci'), 'Operaciones', null))`,
            NIP: `@${it("NIP")}`,
            SR: `@${it("SR")}`,
            SIA: `@${it("SIA")}`,
            AF: `@${it("AF")}`,
            Comentarios: `@${it("Comentarios")}`,
            Estado: `@if(contains(string(coalesce(${it("Estado")}, '')), 'Terminado'), 'Completado', null)`,
            Inicio_Plan: `@${it("Fecha_inicio")}`,
            EntregaCliente_Real: `@${it("FechaEntrega")}` } },
          Crear_proyecto_LM: Object.assign(sp("POST", `_api/web/lists/getbytitle('${LM}')/items`, "@string(outputs('Datos_nuevo_LM'))"), { runAfter: { Datos_nuevo_LM: ["Succeeded"] } }),
          Claves_con_nuevo: { runAfter: { Crear_proyecto_LM: ["Succeeded"] }, metadata: meta(), type: "Compose",
            inputs: `@union(variables('varClaves'), createArray(concat('N|', toLower(${D("nombre")})), concat('NIP|', ${D("nip")}), concat('CC|', ${D("cc")}), concat('SIA|', ${D("sia")}), concat('SR|', ${D("sr")})))` },
          Actualizar_varClaves: { runAfter: { Claves_con_nuevo: ["Succeeded"] }, metadata: meta(), type: "SetVariable",
            inputs: { name: "varClaves", value: "@outputs('Claves_con_nuevo')" } },
          Contar_creado: { runAfter: { Actualizar_varClaves: ["Succeeded"] }, metadata: meta(), type: "IncrementVariable",
            inputs: { name: "varCreados", value: 1 } },
          Esperar_5_segundos: { runAfter: { Contar_creado: ["Succeeded"] }, metadata: meta(), type: "Wait",
            inputs: { interval: { count: 5, unit: "Second" } } },
        },
        else: { actions: {} },
      },
    },
  },
  Resumen: { runAfter: { Para_cada_proyecto_VMO: ["Succeeded", "Failed"] }, metadata: meta(), type: "Compose",
    inputs: { proyectosVMO: "@length(coalesce(body('Obtener_proyectos_VMO')?['value'], createArray()))", creadosEnLM: "@variables('varCreados')" } },
};
d.connectionReferences = {
  shared_sharepointonline: { connectionName: "shared-sharepointonl-d6a16fd5-9dbe-4254-a6a5-09128718c62e", source: "Embedded",
    id: "/providers/Microsoft.PowerApps/apis/shared_sharepointonline", tier: "NotSpecified" },
};
fs.writeFileSync(out, JSON.stringify(d, null, 2));
console.log("ok");
