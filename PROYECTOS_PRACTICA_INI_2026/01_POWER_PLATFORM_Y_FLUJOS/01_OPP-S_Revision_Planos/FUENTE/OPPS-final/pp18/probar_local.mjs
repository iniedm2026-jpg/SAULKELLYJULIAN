// Prueba local del Office Script DxfASvg con Node (quita los tipos): node probar_local.mjs archivo.dxf [...]
import fs from "node:fs";
import path from "node:path";
const fuente = fs.readFileSync("DxfASvg.ts", "utf8");
fs.writeFileSync("_DxfASvg_node.ts", fuente + "\nexport { main, convertir };\n");
const { main } = await import("./_DxfASvg_node.ts");
for (const f of process.argv.slice(2)) {
  const r = JSON.parse(main(null, fs.readFileSync(f).toString("base64")));
  const sal = path.join("svg", path.basename(f).replace(/\.dxf$/i, ".svg"));
  fs.mkdirSync("svg", { recursive: true });
  if (r.svg) fs.writeFileSync(sal, r.svg);
  console.log(path.basename(f), "| ok", r.ok, "|", r.mensaje, "| largo", r.svg.length, "| omitidas:", r.omitidas);
}
