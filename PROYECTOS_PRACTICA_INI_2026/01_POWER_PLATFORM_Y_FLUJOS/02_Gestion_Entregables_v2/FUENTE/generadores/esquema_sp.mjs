// Cambios de esquema de SharePoint para Entregables v2 (sitio ENTgestionEntregables). IDEMPOTENTE:
// cada columna se crea solo si no existe (GET del campo; si falla, se crea), la lista ENTcomentarios solo si no existe,
// y el Admin inicial solo si no hay una fila igual. Usa un flujo temporal (se borra al terminar).
// Uso: node esquema_sp.mjs plan   -> muestra lo que haría (no toca nada)
//      node esquema_sp.mjs aplicar -> ejecuta (requiere aprobación del usuario)
import fs from "node:fs";
import { ejecutarTemporal, CONEXIONES } from "file:///D:/ClaudeTemp/FLUJOS-OPPS/herramientas/flujo_temporal.mjs";
const SITE = "https://pancanal.sharepoint.com/sites/ENTgestionEntregables";
const MODO = process.argv[2] || "plan";
const SECC = ["INIEDM", "INIEEE", "INIESM"];
const esc = s => s.replace(/&/g, "&amp;").replace(/"/g, "&quot;").replace(/</g, "&lt;");
const txt = (n, d) => `<Field Type="Text" Name="${n}" StaticName="${n}" DisplayName="${n}" Description="${esc(d)}" MaxLength="255" />`;
const nota = (n, d) => `<Field Type="Note" Name="${n}" StaticName="${n}" DisplayName="${n}" Description="${esc(d)}" NumLines="6" RichText="FALSE" UnlimitedLengthInDocumentLibrary="TRUE" />`;
const num = (n, d) => `<Field Type="Number" Name="${n}" StaticName="${n}" DisplayName="${n}" Description="${esc(d)}" Decimals="0" />`;
const fecha = (n, d) => `<Field Type="DateTime" Name="${n}" StaticName="${n}" DisplayName="${n}" Description="${esc(d)}" Format="DateTime" />`;
const bool = (n, d, def = "0") => `<Field Type="Boolean" Name="${n}" StaticName="${n}" DisplayName="${n}" Description="${esc(d)}"><Default>${def}</Default></Field>`;
const opc = (n, d, ops, def) => `<Field Type="Choice" Name="${n}" StaticName="${n}" DisplayName="${n}" Description="${esc(d)}" Format="Dropdown" FillInChoice="FALSE">${def ? `<Default>${def}</Default>` : ""}<CHOICES>${ops.map(o => `<CHOICE>${o}</CHOICE>`).join("")}</CHOICES></Field>`;

export const CATEGORIAS = ["Diseño conceptual", "Diseño de plano final", "Especificación", "Plano final y especificaciones", "Informe técnico"];
export const ESTADOS = ["En edición", "Pendiente de revisión", "En revisión", "Con observaciones", "Completado", "Anulado"];
export const ROLES = ["Encargado", "Revisor", "Responsable", "Supervisor", "Editor", "Gerente", "Informado", "Admin"];

export const CAMPOS = {
  ENTentregables: [
    opc("Categoria", "Clasificación del entregable.", CATEGORIAS),
    txt("Sigla", "Sigla de la categoría (DC, DPF, E, PFE, IT)."),
    opc("NivelRevision", "Quién revisa cuando está pendiente o en revisión.", ["Supervisor", "Gerencia"], "Supervisor"),
    opc("EncargadoSeccion", "Sección del ingeniero responsable.", SECC),
    txt("SupervisorEmail", "Correo del supervisor (minúsculas)."),
    txt("SupervisorNombre", "Nombre del supervisor."),
    opc("SupervisorSeccion", "Sección del supervisor.", SECC),
    txt("GerenteEmail", "Correo del gerente (minúsculas)."),
    txt("GerenteNombre", "Nombre del gerente."),
    opc("GerenteSeccion", "Sección del gerente.", SECC),
    nota("EditoresEmails", "Correos de los editores, formato ;a@x;b@x;"),
    nota("EditoresNombres", "Nombres de los editores."),
    nota("InformadosEmails", "Correos de personas informadas (solo consulta), formato ;a@x;"),
    nota("ResponsableActualEmails", "Quién debe actuar ahora, formato ;a@x;"),
    nota("ResponsableActualNombres", "Nombres de quién debe actuar ahora."),
    txt("EnviadoPorEmail", "Quién hizo el último envío o cambio de estado."),
    txt("EnviadoPorNombre", "Nombre de quién hizo el último envío."),
    fecha("FechaEstado", "Fecha y hora del último cambio de estado (base de los recordatorios semanales)."),
  ],
  ENTencargados: [
    num("EntregableID", "ID del entregable (ENTentregables) al que pertenece la persona."),
    opc("Seccion", "Sección de la persona.", SECC),
    bool("NotificarAlta", "Sí: enviar correo de bienvenida al agregarla (ENTnotificarEquipo)."),
  ],
  ENTcomentarios: [
    num("EntregableID", "ID del entregable."),
    txt("Codigo", "Código del entregable."),
    nota("Comentario", "Texto del comentario."),
    txt("AutorEmail", "Correo de quien escribe."),
    txt("AutorNombre", "Nombre de quien escribe."),
    nota("DestinatariosEmails", "Correos de los destinatarios, formato ;a@x;b@x;"),
    nota("DestinatariosNombres", "Nombres de los destinatarios."),
    opc("Modo", "En la app: aparece al entrar. Correo prioridad alta: se envía de inmediato.", ["En la app", "Correo prioridad alta"], "En la app"),
    nota("LeidoPor", "Correos de quienes ya lo vieron, formato ;a@x;"),
    num("VersionArchivo", "Versión del archivo cuando se escribió."),
    txt("EstadoEntregable", "Estado del entregable cuando se escribió."),
  ],
};
export const CHOICES = [
  { lista: "ENTentregables", campo: "Estado", ops: ESTADOS, def: "En edición" },
  { lista: "ENTencargados", campo: "Rol", ops: ROLES, def: "Editor" },
];
export const ADMIN = { Title: "Carlos Jaen Perez", Email: "caejaen@pancanal.com", Rol: "Admin", Activo: true };

const V = { Accept: "application/json;odata=verbose", "Content-Type": "application/json;odata=verbose" };
const http = (method, uri, body, headers = V) => ({ type: "OpenApiConnection", runAfter: {},
  inputs: { parameters: { dataset: SITE, "parameters/method": method, "parameters/uri": uri, "parameters/headers": headers, ...(body !== undefined ? { "parameters/body": typeof body === "string" ? body : JSON.stringify(body) } : {}) },
    host: { apiId: "/providers/Microsoft.PowerApps/apis/shared_sharepointonline", connectionName: "shared_sharepointonline", operationId: "HttpRequest" },
    authentication: "@parameters('$authentication')", retryPolicy: { type: "none" } } });

if (import.meta.url === `file:///${process.argv[1].replace(/\\/g, "/")}` || process.argv[1].endsWith("esquema_sp.mjs")) {
  const acc = {}; const orden = [];
  const poner = (k, a, ra) => { a.runAfter = ra; acc[k] = a; orden.push(k); };
  let prev = null; const ALL = ["Succeeded", "Failed", "Skipped", "TimedOut"];
  const sig = (k, a, ra) => { poner(k, a, ra || (prev ? { [prev]: ALL } : {})); prev = k; };
  // Lista nueva ENTcomentarios (solo si no existe).
  sig("Existe_ENTcomentarios", http("GET", "_api/web/lists/getbytitle('ENTcomentarios')?$select=Id,Title"));
  sig("Crear_ENTcomentarios", http("POST", "_api/web/lists", { __metadata: { type: "SP.List" }, BaseTemplate: 100, Title: "ENTcomentarios", EnableVersioning: true, Description: "Comentarios de los entregables (en la app o por correo de prioridad alta)." }), { Existe_ENTcomentarios: ["Failed"] });
  // Para que la cadena siga aunque la lista ya exista (creación omitida): un paso puente que corre siempre.
  sig("Lista_lista", { type: "Compose", inputs: "ok" }, { Crear_ENTcomentarios: ALL });
  let n = 0;
  for (const [lista, campos] of Object.entries(CAMPOS)) for (const xml of campos) {
    const nom = xml.match(/Name="([^"]+)"/)[1]; n++;
    const g = `G${n}_${lista}_${nom}`, c = `C${n}_${lista}_${nom}`, p = `P${n}`;
    // Se busca por nombre interno exacto (devuelve lista vacía si no existe; un fallo NO crea la columna).
    sig(g, http("GET", `_api/web/lists/getbytitle('${lista}')/fields?$select=InternalName&$filter=InternalName eq '${nom}'`, undefined, { Accept: "application/json;odata=nometadata" }));
    poner(c, { type: "If", expression: { and: [{ equals: [`@length(coalesce(body('${g}')?['value'], json('[]')))`, 0] }] },
      actions: { [`Crear_${n}`]: http("POST", `_api/web/lists/getbytitle('${lista}')/fields/createfieldasxml`, { parameters: { __metadata: { type: "SP.XmlSchemaFieldCreationInformation" }, SchemaXml: xml, Options: 25 } }) },
      else: { actions: {} } }, { [g]: ["Succeeded"] });
    poner(p, { type: "Compose", inputs: "ok" }, { [c]: ALL }); prev = p;
  }
  for (const ch of CHOICES) {
    sig(`Opciones_${ch.lista}_${ch.campo}`, http("POST", `_api/web/lists/getbytitle('${ch.lista}')/fields/getbyinternalnameortitle('${ch.campo}')`,
      { __metadata: { type: "SP.FieldChoice" }, Choices: { __metadata: { type: "Collection(Edm.String)" }, results: ch.ops }, DefaultValue: ch.def }, { ...V, "IF-MATCH": "*", "X-HTTP-Method": "MERGE" }));
  }
  sig("Buscar_admin", http("GET", `_api/web/lists/getbytitle('ENTencargados')/items?$select=ID&$filter=Email eq '${ADMIN.Email}' and Rol eq 'Admin'`, undefined, { Accept: "application/json;odata=nometadata" }));
  poner("Si_no_hay_admin", { type: "If", expression: { and: [{ equals: ["@length(coalesce(body('Buscar_admin')?['value'], json('[]')))", 0] }] },
    actions: { Crear_admin: http("POST", "_api/web/lists/getbytitle('ENTencargados')/items", ADMIN, { Accept: "application/json;odata=nometadata", "Content-Type": "application/json;odata=nometadata" }) }, else: { actions: {} } }, { Buscar_admin: ["Succeeded"] });
  prev = "Si_no_hay_admin";
  // Verificación final: columnas de cada lista.
  for (const lista of Object.keys(CAMPOS)) sig(`Campos_${lista}`, http("GET", `_api/web/lists/getbytitle('${lista}')/fields?$select=InternalName,TypeAsString,Choices&$filter=Hidden eq false and ReadOnlyField eq false`, undefined, { Accept: "application/json;odata=nometadata" }));
  console.log("Acciones:", orden.length, "| columnas a asegurar:", n, "| opciones a cambiar:", CHOICES.map(c => c.lista + "." + c.campo).join(", "));
  if (MODO === "plan") { for (const [l, cs] of Object.entries(CAMPOS)) console.log(" ", l, ":", cs.map(x => x.match(/Name="([^"]+)"/)[1] + "(" + x.match(/Type="([^"]+)"/)[1] + ")").join(", ")); process.exit(0); }
  const resultado = Object.fromEntries(orden.map(k => [k, `@coalesce(body('${k}'), outputs('${k}'))`]));
  const r = await ejecutarTemporal({ nombre: "ENT_esquema_v2", connectionReferences: CONEXIONES.sharepoint, actions: acc, resultado });
  fs.writeFileSync("D:/ClaudeTemp/Entregables/esquema_resultado.json", JSON.stringify(r, null, 2));
  console.log("estado:", r.estado);
  const s = r.salida || {};
  for (const k of orden.filter(k => /^C\d|^Crear_|^Opciones_/.test(k))) console.log(" ", k, JSON.stringify(s[k] ?? null).slice(0, 160));
  for (const lista of Object.keys(CAMPOS)) { const v = s[`Campos_${lista}`]?.value || []; const faltan = CAMPOS[lista].map(x => x.match(/Name="([^"]+)"/)[1]).filter(nm => !v.some(f => f.InternalName === nm)); console.log(lista, "columnas:", v.length, faltan.length ? "FALTAN " + faltan.join(",") : "todas presentes"); }
}
