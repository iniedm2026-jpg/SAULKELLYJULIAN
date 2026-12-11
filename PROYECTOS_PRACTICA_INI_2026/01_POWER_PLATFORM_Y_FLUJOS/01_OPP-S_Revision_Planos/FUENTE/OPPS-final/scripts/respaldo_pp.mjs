// Respaldo de la app OPP-S (últimas versiones y pantallas) y de los 13 flujos OPPS, más un paquete importable.
import fs from "node:fs";
import path from "node:path";
import zlib from "node:zlib";
import { getAccessToken, loadToken, tokenRequest } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";

const DEST = process.argv[2];
const ENV = "9abd7fc3-6832-e290-b7fb-b9274ab38415";
const APP = "de1315a7-d3c1-4c5d-9a23-28e31de2af5c";
export const FLUJOS = {
  "620d373f-4f78-4880-94f1-d8001e3dda4f": "OPPSconsolidadoPDF", "681ed372-775d-4c8c-ad2e-dec6a32d3890": "OPPScreateEncargado",
  "2d9882a8-baf7-4f4b-b873-23247cb1ed29": "OPPScreateFolderProy", "0e65537a-94c4-408a-a0f2-a03ff27add71": "OPPScreateMultiples",
  "0bc40847-9883-422f-9dc3-b3cfaf710088": "OPPScreateSupEncargados", "1eae07e6-76e4-426c-9f20-7386a00df327": "OPPSdiasfaltantes",
  "1723d498-bdcf-4ad0-a94c-20ee0e73fa8e": "OPPSfinalizarRevisión", "976dab32-2e2c-48b1-85d8-441f41b5159f": "OPPSgetImg",
  "59fb2387-b239-4c2a-9a33-dafffbf355c9": "OPPSgetPdf", "5ed619dc-754d-4005-bab9-b8b9e181383e": "OPPSguardadofinal",
  "d63c89fb-7e81-4ba7-94f7-aaae5c622e8a": "OPPSpdf", "74f3aac7-d8eb-49aa-9a6d-d12fba3c34fd": "OPPSpreCreateMultiples",
  "ad146232-0cd5-4fb9-8c2d-fac61206cea9": "OPPStrazabilidad",
};
const mk = d => (fs.mkdirSync(d, { recursive: true }), d);
const t = loadToken();
const paTok = (await tokenRequest(t.tenant_id, { grant_type: "refresh_token", refresh_token: t.refresh_token, scope: "https://service.powerapps.com//.default" })).access_token;
const flowTok = await getAccessToken();
const getJ = async (u, tok) => {
  const r = await fetch(u, { headers: { Authorization: `Bearer ${tok}` } });
  if (!r.ok) throw new Error(`${r.status} ${u}: ${(await r.text()).slice(0, 300)}`);
  return r.json();
};
const manifiesto = { fecha: new Date().toISOString(), entorno: "IN_Prod (" + ENV + ")", app: {}, flujos: [], paquete: null };
const quitarSas = o => JSON.parse(JSON.stringify(o, (k, v) => (typeof v === "string" && /sig=/.test(v) ? v.replace(/\?.*$/, "?[SAS omitido]") : v)));

export function leerZip(buf) {
  const out = {};
  let fin = buf.length - 22;
  while (buf.readUInt32LE(fin) !== 0x06054b50) fin--;
  const n = buf.readUInt16LE(fin + 10);
  let p = buf.readUInt32LE(fin + 16);
  for (let i = 0; i < n; i++) {
    const metodo = buf.readUInt16LE(p + 10), comp = buf.readUInt32LE(p + 20), lnom = buf.readUInt16LE(p + 28);
    const lext = buf.readUInt16LE(p + 30), lcom = buf.readUInt16LE(p + 32), off = buf.readUInt32LE(p + 42);
    const nombre = buf.slice(p + 46, p + 46 + lnom).toString("utf8");
    const lnL = buf.readUInt16LE(off + 26), lxL = buf.readUInt16LE(off + 28);
    const datos = buf.slice(off + 30 + lnL + lxL, off + 30 + lnL + lxL + comp);
    out[nombre] = metodo === 8 ? zlib.inflateRawSync(datos) : datos;
    p += 46 + lnom + lext + lcom;
  }
  return out;
}

// ---------- App ----------
const dApp = mk(path.join(DEST, "app"));
const app = await getJ(`https://api.powerapps.com/providers/Microsoft.PowerApps/apps/${APP}?api-version=2016-11-01&$filter=environment eq '${ENV}'`, paTok);
const vers = await getJ(`https://api.powerapps.com/providers/Microsoft.PowerApps/apps/${APP}/versions?api-version=2016-11-01&$filter=environment eq '${ENV}'`, paTok);
fs.writeFileSync(path.join(dApp, "app_metadatos.json"), JSON.stringify(quitarSas(app), null, 2));
fs.writeFileSync(path.join(dApp, "app_versiones.json"), JSON.stringify(vers.value.map(v => {
  const p = v.properties.appDefinition?.properties || {};
  return { version: v.name, appVersion: v.properties.appVersion, estado: p.lifeCycleId, publicada: p.lastPublishTime, comentario: p.commitMessage, ultimoBorrador: p.lastDraftVersion };
}), null, 2));
const ultima = vers.value[0];
const pUlt = ultima.properties.appDefinition.properties;
manifiesto.app = { nombre: app.properties.displayName, id: APP, versionDescargada: ultima.name, estado: pUlt.lifeCycleId, publicada: pUlt.lastPublishTime, ultimoBorrador: pUlt.lastDraftVersion, totalVersiones: vers.value.length };
const descargadas = [];
for (const v of vers.value.slice(0, 3)) {
  const uri = v.properties.appDefinition.properties.appUris.documentUri.value;
  const buf = Buffer.from(await (await fetch(uri)).arrayBuffer());
  const nombre = `OPP-S__version_${v.name}.msapp`;
  fs.writeFileSync(path.join(dApp, nombre), buf);
  descargadas.push({ archivo: nombre, bytes: buf.length, estado: v.properties.appDefinition.properties.lifeCycleId });
}
manifiesto.app.archivos = descargadas;
const archivos = leerZip(fs.readFileSync(path.join(dApp, descargadas[0].archivo)));
const dPant = mk(path.join(dApp, "pantallas_version_" + ultima.name));
const pantallas = [];
for (const [n, b] of Object.entries(archivos)) {
  if (/^Src[\\/]/.test(n)) { const base = n.split(/[\\/]/).pop(); fs.writeFileSync(path.join(dPant, base), b); pantallas.push(base); }
}
manifiesto.app.pantallas = pantallas;

// ---------- Flujos ----------
const dFl = mk(path.join(DEST, "flujos"));
for (const [id, nombre] of Object.entries(FLUJOS)) {
  const f = await getJ(`https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple/environments/${ENV}/flows/${id}?api-version=2016-11-01`, flowTok);
  const p = f.properties;
  const snap = { flowId: id, environment: ENV, displayName: p.displayName, state: p.state, lastModifiedTime: p.lastModifiedTime, definition: p.definition, connectionReferences: p.connectionReferences };
  const archivo = `${nombre}__${id}.json`;
  fs.writeFileSync(path.join(dFl, archivo), JSON.stringify(snap, null, 2));
  manifiesto.flujos.push({ nombre: p.displayName, id, estado: p.state, modificado: p.lastModifiedTime, disparador: Object.values(p.definition.triggers)[0]?.type, archivo });
}

// ---------- Paquete importable (app + 13 flujos) ----------
try {
  const BAP = `https://api.bap.microsoft.com/providers/Microsoft.BusinessAppPlatform/environments/${ENV}`;
  const post = async (u, body) => {
    const r = await fetch(u, { method: "POST", headers: { Authorization: `Bearer ${paTok}`, "Content-Type": "application/json" }, body: JSON.stringify(body) });
    return { status: r.status, loc: r.headers.get("location"), j: await r.json().catch(() => null) };
  };
  const base = [`/providers/Microsoft.PowerApps/apps/${APP}`, ...Object.keys(FLUJOS).map(id => `/providers/Microsoft.Flow/flows/${id}`)];
  const lr = await post(`${BAP}/listPackageResources?api-version=2016-11-01`, { baseResourceIds: base });
  const recursos = lr.j.resources;
  for (const r of Object.values(recursos)) if (r.type === "Microsoft.PowerApps/apps" || r.type === "Microsoft.Flow/flows") r.suggestedCreationType = "Update";
  const ex = await post(`${BAP}/exportPackage?api-version=2016-11-01`, {
    includedResourceIds: Object.values(recursos).map(r => r.id),
    details: { displayName: "Respaldo OPP-S (app + flujos)", description: "Respaldo final previo a cambios", creator: "Respaldo automatico", sourceEnvironment: "IN_Prod" },
    resources: recursos,
  });
  let res = ex.j;
  if (ex.status === 202 && ex.loc) {
    for (let i = 0; i < 60; i++) {
      await new Promise(r => setTimeout(r, 3000));
      const r = await fetch(ex.loc, { headers: { Authorization: `Bearer ${paTok}` } });
      if (r.status === 200) { res = await r.json(); break; }
    }
  }
  const link = res?.packageLink?.value || res?.properties?.packageLink?.value;
  if (!link) throw new Error("sin packageLink: " + JSON.stringify(res).slice(0, 600));
  const zip = Buffer.from(await (await fetch(link)).arrayBuffer());
  fs.writeFileSync(path.join(DEST, "PAQUETE_IMPORTABLE_OPP-S_app_y_flujos.zip"), zip);
  manifiesto.paquete = { archivo: "PAQUETE_IMPORTABLE_OPP-S_app_y_flujos.zip", bytes: zip.length, recursos: Object.values(recursos).map(r => `${r.type} | ${r.details?.displayName || r.name}`) };
} catch (e) {
  manifiesto.paquete = { error: String(e.message || e) };
}

fs.writeFileSync(path.join(DEST, "manifiesto_power_platform.json"), JSON.stringify(manifiesto, null, 2));
console.log(JSON.stringify({ app: { ...manifiesto.app, pantallas: manifiesto.app.pantallas.join(", ") }, flujos: manifiesto.flujos.length, paquete: manifiesto.paquete?.archivo ? manifiesto.paquete.bytes + " bytes, " + manifiesto.paquete.recursos.length + " recursos" : manifiesto.paquete }, null, 1));
