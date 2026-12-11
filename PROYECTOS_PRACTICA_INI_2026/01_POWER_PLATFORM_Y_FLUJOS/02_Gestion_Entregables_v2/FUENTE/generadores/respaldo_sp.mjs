// Respaldo de un sitio SharePoint (Entregables): inventario, esquema (campos y vistas), elementos, adjuntos y archivos de bibliotecas.
import fs from "node:fs";
import path from "node:path";
import { ejecutarTemporal, CONEXIONES } from "file:///D:/ClaudeTemp/FLUJOS-OPPS/herramientas/flujo_temporal.mjs";

const SITE = process.argv[4] || "https://pancanal.sharepoint.com/sites/ENTgestionEntregables";
const DEST = path.join(process.argv[2], "sharepoint");
const PASO = process.argv[3] || "todo";
fs.mkdirSync(DEST, { recursive: true });
const NM = { Accept: "application/json;odata=nometadata" };
const sp = (uri, runAfter = {}) => ({ type: "OpenApiConnection", runAfter,
  inputs: { parameters: { dataset: SITE, "parameters/method": "GET", "parameters/uri": uri, "parameters/headers": NM },
    host: { apiId: "/providers/Microsoft.PowerApps/apis/shared_sharepointonline", connectionName: "shared_sharepointonline", operationId: "HttpRequest" },
    authentication: "@parameters('$authentication')", retryPolicy: { type: "none" } } });
const correr = async (nombre, acciones) => {
  const resultado = Object.fromEntries(Object.keys(acciones).map(k => [k, `@coalesce(body('${k}'), outputs('${k}'))`]));
  const r = await ejecutarTemporal({ nombre: "ENT_" + nombre, connectionReferences: CONEXIONES.sharepoint, actions: acciones, resultado });
  if (r.estado !== "Succeeded") console.log(`  aviso: ejecución ${nombre} terminó en ${r.estado}`);
  return r.salida || {};
};
const seguro = s => String(s).replace(/[<>:"/\\|?*\x00-\x1f]/g, "_").trim();
const guardar = (rel, data) => { if (data === undefined) data = { error: "sin datos" }; const f = path.join(DEST, rel); fs.mkdirSync(path.dirname(f), { recursive: true }); fs.writeFileSync(f, typeof data === "string" || Buffer.isBuffer(data) ? data : JSON.stringify(data, null, 2)); return f; };
const leer = rel => JSON.parse(fs.readFileSync(path.join(DEST, rel), "utf8"));

// ---------- 1. Inventario ----------
if (PASO === "todo" || PASO === "inventario") {
  const s = await correr("SP_inventario", {
    Web: sp("_api/web?$select=Title,Url,ServerRelativeUrl,Created,LastItemModifiedDate,Description"),
    Listas: sp("_api/web/lists?$select=Id,Title,BaseTemplate,BaseType,Hidden,ItemCount,Created,LastItemModifiedDate,EnableAttachments,EnableVersioning,Description,EntityTypeName,RootFolder/ServerRelativeUrl&$expand=RootFolder"),
  });
  guardar("inventario_sitio.json", s);
  const listas = s.Listas.value;
  console.log("Listas totales:", listas.length);
  for (const l of listas) console.log(`  ${l.Hidden ? "(oculta) " : ""}${l.Title} | plantilla ${l.BaseTemplate} | ${l.ItemCount} elem. | ${l.RootFolder?.ServerRelativeUrl}`);
}

// Listas a respaldar: todas las visibles (incluye bibliotecas del sistema del sitio).
const inventario = leer("inventario_sitio.json");
const FILTRO = process.argv[5] ? new RegExp(process.argv[5]) : null;
const LISTAS = inventario.Listas.value.filter(l => !l.Hidden && (!FILTRO || FILTRO.test(l.Title)));

// ---------- 2. Esquema: campos y vistas ----------
if (PASO === "todo" || PASO === "esquema") {
  const acc = {};
  LISTAS.forEach((l, i) => {
    acc[`C${i}`] = sp(`_api/web/lists(guid'${l.Id}')/fields?$select=Id,Title,InternalName,StaticName,TypeAsString,Hidden,ReadOnlyField,FromBaseType,Required,SchemaXml,Choices,LookupList,LookupField,AllowMultipleValues,DefaultValue,Description,Group,Indexed,EnforceUniqueValues`);
    acc[`V${i}`] = sp(`_api/web/lists(guid'${l.Id}')/views?$select=Id,Title,ServerRelativeUrl,DefaultView,Hidden,ViewQuery,RowLimit,ViewFields/Items&$expand=ViewFields`);
  });
  const s = await correr("SP_esquema", acc);
  LISTAS.forEach((l, i) => {
    guardar(`listas/${seguro(l.Title)}/esquema_campos.json`, s[`C${i}`]);
    guardar(`listas/${seguro(l.Title)}/vistas.json`, s[`V${i}`]);
    const propios = (s[`C${i}`]?.value || []).filter(f => !f.FromBaseType && !f.Hidden);
    console.log(`  ${l.Title}: ${s[`C${i}`]?.value?.length ?? "ERROR"} campos (${propios.length} propios), ${s[`V${i}`]?.value?.length ?? "ERROR"} vistas`);
  });
}

// ---------- 3. Elementos (con usuarios, búsquedas y adjuntos expandidos) ----------
if (PASO === "todo" || PASO === "elementos") {
  const acc = {};
  LISTAS.forEach((l, i) => {
    const campos = leer(`listas/${seguro(l.Title)}/esquema_campos.json`).value;
    const sel = ["*", "Author/EMail", "Author/Title", "Editor/EMail", "Editor/Title"], exp = ["Author", "Editor"];
    for (const f of campos) {
      if (f.Hidden || f.InternalName.startsWith("_") || ["Author", "Editor"].includes(f.InternalName)) continue;
      if (/^User/.test(f.TypeAsString)) { sel.push(`${f.InternalName}/EMail`, `${f.InternalName}/Title`, `${f.InternalName}/Id`); exp.push(f.InternalName); }
      else if (/^Lookup/.test(f.TypeAsString) && f.LookupField && !f.FromBaseType) {
        const ref = (f.SchemaXml.match(/FieldRef="([^"]+)"/) || [])[1]; const prim = f.ReadOnlyField ? (campos.find(c => c.Id.toLowerCase() === String(ref).replace(/[{}]/g, "").toLowerCase() || c.InternalName === ref) || {}).InternalName : f.InternalName;
        if (!prim) continue;
        for (const c of [`${prim}/Id`, f.LookupField === "ID" ? null : `${prim}/${f.LookupField}`]) if (c && !sel.includes(c)) sel.push(c); if (!exp.includes(prim)) exp.push(prim);
      }
    }
    if (l.BaseType === 1) { sel.push("FileRef", "FileLeafRef", "FSObjType", "FileDirRef", "File/Length", "File/ServerRelativeUrl"); exp.push("File"); }
    if (l.EnableAttachments && l.BaseType === 0) { exp.push("AttachmentFiles"); sel.push("AttachmentFiles"); }
    acc[`E${i}`] = sp(`_api/web/lists(guid'${l.Id}')/items?$top=5000&$select=${sel.join(",")}&$expand=${exp.join(",")}`);
    acc[`T${i}`] = sp(`_api/web/lists(guid'${l.Id}')/items?$top=5000&$select=Id,FieldValuesAsText&$expand=FieldValuesAsText`);
  });
  const s = await correr("SP_elementos", acc);
  LISTAS.forEach((l, i) => {
    const v = s[`E${i}`]?.value;
    guardar(`listas/${seguro(l.Title)}/elementos.json`, s[`E${i}`]);
    guardar(`listas/${seguro(l.Title)}/elementos_texto.json`, s[`T${i}`]);
    console.log(`  ${l.Title}: ${v ? v.length : "ERROR " + JSON.stringify(s[`E${i}`]).slice(0, 200)} elementos | texto: ${s[`T${i}`]?.value ? s[`T${i}`].value.length : "ERROR"}`);
  });
}

// ---------- 4. Archivos de bibliotecas y adjuntos de listas ----------
if (PASO === "todo" || PASO === "archivos") {
  const pendientes = [];
  for (const l of LISTAS) {
    const v = leer(`listas/${seguro(l.Title)}/elementos.json`)?.value || [];
    for (const it of v) {
      if (l.BaseType === 1 && it.FSObjType === 0) pendientes.push({ lista: l.Title, url: it.FileRef, tam: Number(it.File?.Length || 0), destino: `archivos/${seguro(l.Title)}/${it.FileRef.replace(l.RootFolder.ServerRelativeUrl, "").split("/").filter(Boolean).map(seguro).join("/")}` });
      for (const a of it.AttachmentFiles || []) pendientes.push({ lista: l.Title, url: a.ServerRelativeUrl, tam: 0, destino: `adjuntos/${seguro(l.Title)}/elemento_${it.ID}/${seguro(a.FileName)}` });
    }
  }
  const total = pendientes.reduce((s, p) => s + p.tam, 0);
  console.log(`Archivos por descargar: ${pendientes.length} (${(total / 1048576).toFixed(1)} MB conocidos)`);
  guardar("archivos_indice.json", pendientes);
  const lotes = [];
  let lote = [], tam = 0;
  for (const p of pendientes) {
    if (lote.length && (lote.length >= 12 || tam + p.tam > 25 * 1048576)) { lotes.push(lote); lote = []; tam = 0; }
    lote.push(p); tam += p.tam;
  }
  if (lote.length) lotes.push(lote);
  let ok = 0, fallos = [];
  for (const [n, lt] of lotes.entries()) {
    const acc = {};
    lt.forEach((p, i) => { acc[`F${i}`] = sp(`_api/web/GetFileByServerRelativePath(decodedurl='${p.url.replace(/'/g, "''")}')/$value`); });
    const s = await correr(`SP_archivos_${n + 1}`, acc);
    lt.forEach((p, i) => {
      const b = s[`F${i}`];
      const c = b?.$content ?? (typeof b === "string" ? null : null);
      if (c) { guardar(p.destino, Buffer.from(c, "base64")); ok++; }
      else if (b && typeof b === "object" && !b.error && !b.odata && b["$content-type"] === undefined) { guardar(p.destino, JSON.stringify(b)); ok++; }
      else fallos.push({ ...p, detalle: JSON.stringify(b).slice(0, 200) });
    });
    console.log(`  lote ${n + 1}/${lotes.length}: ${ok} guardados, ${fallos.length} fallos`);
  }
  guardar("archivos_fallos.json", fallos);
}
console.log("Paso", PASO, "terminado.");
