// Solo lectura: para cada flujo OPPS que envía correos, revisa las últimas ejecuciones: a quién se envió cada
// correo y si incluye al Encargado INI del proyecto y a quien creó el proyecto (Author).
import fs from "node:fs";
import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const ENV = "9abd7fc3-6832-e290-b7fb-b9274ab38415";
const API = `https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple/environments/${ENV}/flows`;
const token = await getAccessToken();
const get = async url => {
  const full = url.includes("api.flow") ? url + (url.includes("?") ? "&" : "?") + "api-version=2016-11-01" : url;
  const r = await fetch(full, { headers: url.includes("api.flow") ? { Authorization: `Bearer ${token}` } : {}, signal: AbortSignal.timeout(120000) });
  if (!r.ok) throw new Error(`${r.status} ${url.slice(0, 140)}`);
  return r.json();
};
const FLUJOS = { OPPScreateFolderProy: "2d9882a8-baf7-4f4b-b873-23247cb1ed29", OPPScreateEncargado: "681ed372-775d-4c8c-ad2e-dec6a32d3890",
  "OPPSfinalizarRevisión": "1723d498-bdcf-4ad0-a94c-20ee0e73fa8e", OPPSconsolidadoPDF: "620d373f-4f78-4880-94f1-d8001e3dda4f", OPPSdiasFaltantesDiario: "df55d5f9-6802-471c-b7b1-1bf383b78b62" };
const N = Number(process.argv[2] || 15);
const salida = [];
for (const [nombre, id] of Object.entries(FLUJOS)) {
  const runs = (await get(`${API}/${id}/runs?$top=${N}`)).value;
  for (const r of runs) {
    const fila = { flujo: nombre, run: r.name, inicio: r.properties.startTime, estado: r.properties.status, correos: [], personas: {} };
    try {
      const acts = (await get(`${API}/${id}/runs/${r.name}/actions?$top=250`)).value;
      for (const a of acts) {
        const p = a.properties;
        if (/^Get_item_|Obtener_proyecto|^Get_item$/.test(a.name) && p.status === "Succeeded" && p.outputsLink) {
          const o = (await get(p.outputsLink.uri)).body || {};
          fila.personas[a.name] = o.Encargado?.Email || o["Encargado_INI"]?.Value || "";
          if (o.Author) fila.personas[a.name + ".Author"] = o.Author.Email;
          if (o.Encargado_INI) fila.personas[a.name + ".Encargado_INI"] = o.Encargado_INI.Value;
          if (o["Encargado_INI#Id"] !== undefined) fila.personas[a.name + ".Encargado_INI#Id"] = o["Encargado_INI#Id"];
        }
        if (/correo|email|aviso/i.test(a.name) && p.inputsLink) {
          const i = (await get(p.inputsLink.uri)).body || {};
          const pars = i.emailMessage ? i : (await get(p.inputsLink.uri));
          const em = pars.body?.emailMessage || pars.parameters || pars;
          fila.correos.push({ accion: a.name, estado: p.status, to: em.To || em["emailMessage/To"], cc: em.Cc || em["emailMessage/Cc"], asunto: em.Subject || em["emailMessage/Subject"] });
        }
      }
    } catch (e) { fila.error = String(e).slice(0, 200); }
    salida.push(fila);
    console.log(JSON.stringify(fila));
  }
}
fs.writeFileSync("D:/ClaudeTemp/OPPS-final/pp5/diag/correos_enviados.json", JSON.stringify(salida, null, 1));
