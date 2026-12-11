// Genera, para cada lista respaldada, un CSV con la línea "ListSchema=" (mismo formato que usa el usuario para recrear listas)
// y verifica que los archivos descargados tengan el tamaño registrado en SharePoint.
import fs from "node:fs";
import path from "node:path";

const RAIZ = path.join(process.argv[2], "sharepoint");
const inv = JSON.parse(fs.readFileSync(path.join(RAIZ, "inventario_sitio.json"), "utf8"));
const seguro = s => String(s).replace(/[<>:"/\\|?*\x00-\x1f]/g, "_").trim();
const q = v => `"${String(v ?? "").replace(/"/g, '""')}"`;
const resumen = [];

for (const l of inv.Listas.value.filter(x => !x.Hidden)) {
  const dir = path.join(RAIZ, "listas", seguro(l.Title));
  if (!fs.existsSync(path.join(dir, "elementos.json"))) continue;
  const campos = JSON.parse(fs.readFileSync(path.join(dir, "esquema_campos.json"), "utf8")).value;
  const crudo = JSON.parse(fs.readFileSync(path.join(dir, "elementos.json"), "utf8")).value || [];
  const texto = Object.fromEntries((JSON.parse(fs.readFileSync(path.join(dir, "elementos_texto.json"), "utf8")).value || []).map(x => [x.Id, x.FieldValuesAsText]));
  const esquema = campos.filter(f => !f.Hidden && (!f.FromBaseType || f.InternalName === "Title") && f.TypeAsString !== "Computed");
  const linea0 = "ListSchema=" + JSON.stringify({ schemaXmlList: esquema.map(f => f.SchemaXml) });
  const col = [{ t: "ID", v: it => it.ID }];
  for (const f of esquema) {
    col.push({ t: f.Title, v: (it, tx) => {
      if (/^User/.test(f.TypeAsString)) {
        const u = it[f.InternalName];
        if (Array.isArray(u?.results || u)) return (u.results || u).map(x => x.EMail || x.Title).join(";");
        return u?.EMail || u?.Title || tx?.[f.InternalName] || "";
      }
      if (/^DateTime/.test(f.TypeAsString)) return it[f.InternalName] || "";
      if (/^Lookup/.test(f.TypeAsString)) {
        const ref = (f.SchemaXml.match(/FieldRef="([^"]+)"/) || [])[1]; const prim = f.ReadOnlyField ? (campos.find(c => c.Id.toLowerCase() === String(ref).replace(/[{}]/g, "").toLowerCase() || c.InternalName === ref) || {}).InternalName : f.InternalName;
        const o = it[prim];
        const val = x => (x ? (x[f.LookupField] ?? x.Id ?? "") : "");
        return Array.isArray(o) ? o.map(val).join(";") : val(o);
      }
      const v = it[f.InternalName];
      if (Array.isArray(v)) return v.join(";");
      if (v && typeof v === "object") return JSON.stringify(v);
      return v ?? "";
    } });
  }
  col.push({ t: "Created", v: it => it.Created }, { t: "Modified", v: it => it.Modified },
    { t: "Modified By", v: it => it.Editor?.EMail || it.Editor?.Title || "" }, { t: "Created By", v: it => it.Author?.EMail || it.Author?.Title || "" });
  if (l.BaseType === 1) col.push({ t: "Ruta", v: it => it.FileRef }, { t: "Tipo", v: it => (it.FSObjType === 1 ? "Carpeta" : "Archivo") });
  const filas = crudo.map(it => col.map(c => q(c.v(it, texto[it.Id]))).join(","));
  fs.writeFileSync(path.join(dir, `${seguro(l.Title)}_con_esquema.csv`), "﻿" + [linea0, col.map(c => q(c.t)).join(","), ...filas].join("\r\n"), "utf8");
  resumen.push({ lista: l.Title, url: l.RootFolder.ServerRelativeUrl, tipo: l.BaseType === 1 ? "Biblioteca" : "Lista", elementos: crudo.length, camposPropios: esquema.length });
}

// Verificación de archivos descargados
const indice = JSON.parse(fs.readFileSync(path.join(RAIZ, "archivos_indice.json"), "utf8"));
let ok = 0, malos = [];
for (const a of indice) {
  const f = path.join(RAIZ, a.destino);
  if (!fs.existsSync(f)) { malos.push({ ...a, problema: "no existe" }); continue; }
  const tam = fs.statSync(f).size;
  if (a.tam && tam !== a.tam) malos.push({ ...a, problema: `tamaño ${tam} ≠ ${a.tam}` }); else ok++;
}
fs.writeFileSync(path.join(RAIZ, "resumen_listas.json"), JSON.stringify({ listas: resumen, archivos: { total: indice.length, correctos: ok, problemas: malos } }, null, 2));
console.table(resumen);
console.log(`Archivos verificados: ${ok}/${indice.length}`, malos.length ? JSON.stringify(malos).slice(0, 500) : "");
