// Estructura de los SVG del corpus: cabecera, fondo, trazos y la secuencia de elementos tras la última <image>.
import fs from "node:fs";
const DIR = "D:/ClaudeTemp/OPPS-final/diag_svg/corpus";
const indice = JSON.parse(fs.readFileSync(`${DIR}/indice.json`, "utf8"));
const porArchivo = {};
for (const x of Object.values(indice)) for (const a of x.archivos) porArchivo[a.archivo] = { ...a, inicio: x.inicio, pdfimg: x.pdfimg };
const HDR = /^<svg xmlns='http:\/\/www\.w3\.org\/2000\/svg' xmlns:xlink='http:\/\/www\.w3\.org\/1999\/xlink' width='(\d+)' height='(\d+)' viewBox='(-?\d+) (-?\d+) (\d+) (\d+)'>/;
const firmas = {};
const filas = [];
for (const f of fs.readdirSync(DIR).filter(f => f.endsWith(".svg")).sort()) {
  const s = fs.readFileSync(`${DIR}/${f}`, "utf8");
  const h = s.match(HDR);
  const marcas = s.includes("<!--opps-formas-->");
  const partes = s.split("<image ");
  const ultima = partes[partes.length - 1];
  const fin = ultima.indexOf("/>");
  const formas = ultima.slice(fin + 2, ultima.length - 6);
  const cierre = s.endsWith("</svg>");
  const imgs = partes.slice(1).map(p => p.slice(0, 200).match(/preserveAspectRatio='(\w+)' xlink:href='(data:[^;,]*)/));
  const fondo = imgs[0] ? imgs[0][2] : "?";
  const trazos = imgs.slice(1).filter(m => m && m[1] === "none").length;
  // Elementos en la sección de formas.
  const els = [...formas.matchAll(/<(\/?[a-z]+)\b([^>]*?)(\/?)>(?:([^<]*)<\/text>)?/g)].map(m => m[1]);
  const resto = formas.replace(/<(\/?[a-z]+)\b([^>]*?)(\/?)>(?:([^<]*)<\/text>)?/g, "");
  const sec = els.join(" ");
  // firmas de atributos por etiqueta (sin valores)
  for (const m of formas.matchAll(/<([a-z]+)\b([^>]*?)\/?>/g)) {
    const attrs = [...m[2].matchAll(/([a-z:-]+)='([^']*)'/g)].map(a => a[1] + (["fill", "stroke", "text-anchor", "font-weight", "stroke-linecap", "dominant-baseline", "fill-opacity", "font-family", "preserveAspectRatio", "rx"].includes(a[1]) && !/^#/.test(a[2]) ? "=" + a[2] : (a[1] === "transform" ? "=" + a[2].replace(/[-\d.]+/g, "n") : "")));
    const k = m[1] + " " + attrs.join(" ");
    firmas[k] = (firmas[k] || 0) + 1;
  }
  const info = porArchivo[f] || {};
  filas.push({ f, nombre: info.nombre, pdfimg: info.pdfimg, hdr: h ? `${h[1]}x${h[2]}@${h[3]},${h[4]}` : "NO", marcas, cierre, fondo, trazos, nEls: els.length, resto: resto.length, sec: sec.slice(0, 160) });
}
for (const r of filas) console.log(JSON.stringify(r));
console.log("\nFIRMAS:");
for (const [k, v] of Object.entries(firmas).sort((a, b) => b[1] - a[1])) console.log(String(v).padStart(4), k);
