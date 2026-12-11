import fs from "node:fs";
const { main } = await import("./_DxfASvg_node.ts");
const casos = {
  "png renombrado": fs.readFileSync("D:/ClaudeTemp/OPPS-final/pp18/vista.png"),
  "vacío": Buffer.from(""),
  "binario": Buffer.concat([Buffer.from("AutoCAD Binary DXF\r\n\x1a\x00"), Buffer.alloc(50)]),
  "solo cota": Buffer.from("0\nSECTION\n2\nENTITIES\n0\nDIMENSION\n8\n0\n2\n*D1\n0\nENDSEC\n0\nEOF\n"),
  "sin ENTITIES": Buffer.from("0\nSECTION\n2\nHEADER\n0\nENDSEC\n0\nEOF\n"),
};
for (const [n, b] of Object.entries(casos)) { const r = JSON.parse(main(null, b.toString("base64"))); console.log(n.padEnd(14), "| ok", r.ok, "|", r.mensaje); }
