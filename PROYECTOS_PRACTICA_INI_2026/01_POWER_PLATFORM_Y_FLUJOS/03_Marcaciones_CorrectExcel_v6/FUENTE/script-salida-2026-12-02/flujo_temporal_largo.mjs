// Crea un flujo temporal en un entorno, lo ejecuta una vez, devuelve la salida de la acción "Resultado" y lo elimina.
import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const V = "api-version=2016-11-01";
const call = async (method, url, body) => {
  const token = await getAccessToken();
  const r = await fetch(`${url}${url.includes("?") ? "&" : "?"}${V}`, { method, headers: { Authorization: `Bearer ${token}`, "Content-Type": "application/json" }, body: body ? JSON.stringify(body) : undefined });
  const t = await r.text(); let j; try { j = t ? JSON.parse(t) : null; } catch { j = t; }
  return { status: r.status, body: j };
};
const sleep = ms => new Promise(r => setTimeout(r, ms));
export const CONEXIONES = {
  outlook: { shared_office365: { connectionName: "b8301ce9583b4ed1beba2e67ee3eabc1", source: "Embedded", id: "/providers/Microsoft.PowerApps/apis/shared_office365", tier: "NotSpecified" } },
  sharepoint: { shared_sharepointonline: { connectionName: "d991022512f4426b83cdc04b1f790f98", source: "Embedded", id: "/providers/Microsoft.PowerApps/apis/shared_sharepointonline", tier: "NotSpecified" } },
};
export const graph = (method, uri, body, runAfter = {}, extraHeaders = {}) => ({ type: "OpenApiConnection", runAfter,
  inputs: { parameters: Object.assign({ Uri: uri, Method: method, ContentType: "application/json" }, body ? { Body: body } : {}, extraHeaders),
    host: { apiId: "/providers/Microsoft.PowerApps/apis/shared_office365", connectionName: "shared_office365", operationId: "HttpRequest" },
    authentication: "@parameters('$authentication')" } });
export const spGet = (site, uri, runAfter = {}) => ({ type: "OpenApiConnection", runAfter,
  inputs: { parameters: { dataset: site, "parameters/method": "GET", "parameters/uri": uri, "parameters/headers": { Accept: "application/json;odata=nometadata" } },
    host: { apiId: "/providers/Microsoft.PowerApps/apis/shared_sharepointonline", connectionName: "shared_sharepointonline", operationId: "HttpRequest" },
    authentication: "@parameters('$authentication')" } });
export async function ejecutarTemporal({ env = "9abd7fc3-6832-e290-b7fb-b9274ab38415", nombre, actions, resultado, connectionReferences }) {
  const B = `https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple/environments/${env}/flows`;
  const nombresAcciones = Object.keys(actions);
  const definition = {
    $schema: "https://schema.management.azure.com/providers/Microsoft.Logic/schemas/2016-06-01/workflowdefinition.json#",
    contentVersion: "1.0.0.0",
    parameters: { $authentication: { defaultValue: {}, type: "SecureObject" }, $connections: { defaultValue: {}, type: "Object" } },
    triggers: { Recurrence: { type: "Recurrence", recurrence: { frequency: "Month", interval: 1, startTime: "2030-01-01T00:00:00Z" } } },
    actions: { ...actions, Resultado: { type: "Compose", runAfter: Object.fromEntries(nombresAcciones.filter(n => !Object.values(actions).some(a => a.runAfter && n in a.runAfter)).map(n => [n, ["Succeeded", "Failed", "Skipped"]])), inputs: resultado } },
  };
  const c = await call("POST", B, { properties: { displayName: `TEMP_${nombre}`, definition, connectionReferences, state: "Started" } });
  if (c.status >= 300) throw new Error(`No se pudo crear el flujo temporal: ${c.status} ${JSON.stringify(c.body).slice(0, 600)}`);
  const id = c.body.name;
  try {
    const disparo = await call("POST", `${B}/${id}/triggers/Recurrence/run`);
    if (disparo.status >= 300) throw new Error(`No se pudo ejecutar el flujo temporal: ${disparo.status} ${JSON.stringify(disparo.body).slice(0, 800)}`);
    let run;
    for (let i = 0; i < 400; i++) { await sleep(3000); run = ((await call("GET", `${B}/${id}/runs?$top=1`)).body?.value || [])[0]; if (run && run.properties.status !== "Running") break; }
    if (!run) throw new Error("La ejecución del flujo temporal no apareció a tiempo.");
    const a = (await call("GET", `${B}/${id}/runs/${run.name}/actions/Resultado`)).body?.properties;
    const out = a?.outputsLink ? JSON.parse(await (await fetch(a.outputsLink.uri)).text()) : null;
    return { estado: run?.properties.status, salida: out?.body ?? out };
  } finally {
    await call("DELETE", `${B}/${id}`);
  }
}
