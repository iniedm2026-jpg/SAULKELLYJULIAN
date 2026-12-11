// Resumen: objetos recuperados por archivo y lo que quedó dibujado en el fondo (no debería quedar nada nuestro).
import fs from "node:fs";
const DIR = "D:/ClaudeTemp/OPPS-final/diag_svg/v6";
const C = "D:/ClaudeTemp/OPPS-final/diag_svg/corpus";
let tot = {}, sinRec = [];
for (const f of fs.readdirSync(DIR).filter(f => f.endsWith(".json") && f.startsWith("2026"))) {
  const d = JSON.parse(fs.readFileSync(`${DIR}/${f}`, "utf8"));
  const b = f.replace(".json", "");
  const nuevo = fs.readFileSync(`${DIR}/${b}.nuevo.svg`, "utf8");
  const ini = nuevo.indexOf("<!--opps-formas-->");
  const fondo = nuevo.slice(0, ini);
  // Elementos nuestros que quedaron en el fondo: en el nivel 0 (después de la imagen) y en el nivel 1 (codificado).
  const p = fondo.indexOf("<image "), q = fondo.indexOf("'/>", p);
  const resto0 = fondo.slice(q + 3).replace(/<image x='[^']*' y='[^']*' width='[^']*' height='[^']*' preserveAspectRatio='none' xlink:href=''\/>/g, "");
  const href = fondo.slice(fondo.indexOf("xlink:href='", p) + 12, q);
  let resto1 = "";
  if (href.startsWith("data:image/svg+xml;utf8,")) {
    const dec = decodeURIComponent(href.slice(24));
    const p1 = dec.indexOf("<image "), q1 = dec.indexOf("'/>", p1);
    resto1 = dec.slice(q1 + 3, dec.length - 6);
  }
  const cuenta = {};
  for (const x of d.formas) cuenta[x.Tipo] = (cuenta[x.Tipo] || 0) + 1;
  for (const [k, v] of Object.entries(cuenta)) tot[k] = (tot[k] || 0) + v;
  const orig = fs.readFileSync(`${C}/${b}.svg`, "utf8");
  console.log(b.slice(0, 19), JSON.stringify(cuenta), `rec=${d.gblRecupera} ok2=${d.gblRecOk2} lienzo=${d.gblLienzoW}x${d.gblLienzoH}`,
    resto0 ? `QUEDA0(${resto0.length}):${resto0.slice(0, 60)}` : "", resto1 ? `QUEDA1(${resto1.length}):${resto1.slice(0, 80)}` : "",
    `tam ${orig.length}->${nuevo.length}`);
  if (!d.gblRecupera) sinRec.push(b);
}
console.log("TOTAL", JSON.stringify(tot), "sin recuperar:", sinRec.length);
