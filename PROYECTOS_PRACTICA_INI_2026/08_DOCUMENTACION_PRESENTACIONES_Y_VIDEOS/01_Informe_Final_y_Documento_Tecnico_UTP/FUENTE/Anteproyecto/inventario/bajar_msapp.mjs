import fs from "node:fs";
const D = process.argv[2];
for (const n of ["OPP-S", "Documentos_de_Marcaciones", "OPPS", "939-INIE-DM"]) {
  const j = JSON.parse(fs.readFileSync(`${D}/app_${n}.json`, "utf8"));
  const uri = j.properties?.appUris?.documentUri?.value;
  if (!uri) { console.log(n, "sin documentUri"); continue; }
  const r = await fetch(uri);
  const b = Buffer.from(await r.arrayBuffer());
  fs.writeFileSync(`${D}/${n}.msapp`, b);
  console.log(n, r.status, b.length, "bytes");
}
