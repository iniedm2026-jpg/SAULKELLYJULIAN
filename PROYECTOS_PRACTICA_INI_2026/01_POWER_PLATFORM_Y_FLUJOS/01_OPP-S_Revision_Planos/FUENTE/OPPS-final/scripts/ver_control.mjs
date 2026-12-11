import fs from "node:fs";
import { leerZip } from "./zip.mjs";
const a = leerZip(fs.readFileSync(process.argv[2]));
const nombre = process.argv[3];
for (const [n, b] of Object.entries(a)) {
  if (!/^Controls/.test(n)) continue;
  const j = JSON.parse(b.toString("utf8"));
  const busca = c => { if (c.Name === nombre) return c; for (const h of c.Children || []) { const r = busca(h); if (r) return r; } };
  const c = busca(j.TopParent);
  if (c) {
    console.log("Template:", c.Template?.Name, c.Template?.Version, "| Id:", c.Template?.Id);
    console.log("Rules:", c.Rules.map(r => r.Property).join(", "));
    console.log("Templates props (muestra):", JSON.stringify(c.Template).slice(0, 300));
  }
}
const t = JSON.parse(a["References\Templates.json"].toString("utf8"));
const lista = (t.UsedTemplates || t.Templates || []);
for (const x of lista) if (/combobox/i.test(x.Name)) {
  const props = [...(x.Template || "").matchAll(/<property name="([^"]+)"/g)].map(m => m[1]);
  console.log("== Plantilla", x.Name, x.Version, "propiedades:", props.slice(0, 120).join(", "));
}
