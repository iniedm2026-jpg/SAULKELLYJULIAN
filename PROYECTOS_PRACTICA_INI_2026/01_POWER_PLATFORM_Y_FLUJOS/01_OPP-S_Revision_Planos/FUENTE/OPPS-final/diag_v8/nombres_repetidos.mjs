// Solo lectura: recorre las ejecuciones de OPPSpdf y busca archivos guardados más de una vez con la misma ruta y
// nombre, para ver qué hizo "Create file" la segunda vez (¿reemplazó el archivo y conservó el mismo ItemId?).
// Uso: node nombres_repetidos.mjs
import fs from "node:fs";
import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";

const ENV = "9abd7fc3-6832-e290-b7fb-b9274ab38415";
const FLUJO = "d63c89fb-7e81-4ba7-94f7-aaae5c622e8a";
const B = `https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple/environments/${ENV}/flows/${FLUJO}`;
const token = await getAccessToken();
const get = async url => {
  const full = url.includes("api.flow") ? url + (url.includes("?") ? "&" : "?") + "api-version=2016-11-01" : url;
  const r = await fetch(full, { headers: url.includes("api.flow") ? { Authorization: `Bearer ${token}` } : {} });
  if (!r.ok) throw new Error(`${r.status} ${url.slice(0, 120)}`);
  return r.json();
};
const runs = [];
for (let url = `${B}/runs?$top=50`; url && runs.length < 400; ) {
  const p = await get(url);
  runs.push(...p.value);
  url = p.nextLink || null;
}
console.log("ejecuciones:", runs.length);
const filas = [];
for (const r of runs) {
  const fila = { run: r.name, inicio: r.properties.startTime, estado: r.properties.status };
  try {
    const t = r.properties.trigger;
    const body = t?.outputsLink ? (await get(t.outputsLink.uri)).body : null;
    if (body) Object.assign(fila, { nombre: body.text, nombre2: body.text_2, ruta: body.text_4, proy: body.text_5, attach: body.text_6, pdf: body.text_10 });
    const acciones = (await get(`${B}/runs/${r.name}/actions`)).value;
    for (const accion of ["Create_file_2", "Create_file_2_1", "Update_file_properties_1", "Update_file_properties"]) {
      const a = acciones.find(x => x.name === accion)?.properties;
      if (!a || a.status === "Skipped") continue;
      const sal = a.outputsLink ? await get(a.outputsLink.uri) : null;
      fila[accion] = { estado: a.status, codigo: sal?.statusCode, itemId: sal?.body?.ItemId ?? sal?.body?.ID, error: a.error?.message?.slice(0, 200) };
    }
  } catch (e) { fila.error = String(e).slice(0, 200); }
  filas.push(fila);
}
fs.writeFileSync("D:/ClaudeTemp/OPPS-final/diag_v8/opppdf_ejecuciones.json", JSON.stringify(filas, null, 1));
const vistos = new Map();
for (const f of [...filas].reverse()) {
  if (!f.nombre) continue;
  const clave = `${(f.ruta || "").toLowerCase()}|${f.nombre.toLowerCase()}`;
  if (vistos.has(clave)) console.log("REPETIDO", clave, "\n   antes:", JSON.stringify(vistos.get(clave)), "\n   ahora:", JSON.stringify(f));
  else vistos.set(clave, f);
}
console.log("listo");
