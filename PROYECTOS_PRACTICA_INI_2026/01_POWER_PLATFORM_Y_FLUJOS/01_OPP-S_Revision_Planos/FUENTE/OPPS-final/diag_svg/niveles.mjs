// Profundidad de anidado (editado sobre editado) y contenido de cada nivel en el corpus.
import fs from "node:fs";
const DIR = "D:/ClaudeTemp/OPPS-final/diag_svg/corpus";
const enc = (s, n) => { for (let i = 0; i < n; i++) s = encodeURIComponent(s).replace(/[!'()*]/g, c => "%" + c.charCodeAt(0).toString(16).toUpperCase()); return s; };
const HDR = "<svg xmlns='http://www.w3.org/2000/svg' xmlns:xlink='http://www.w3.org/1999/xlink' width='";
for (const f of fs.readdirSync(DIR).filter(f => f.endsWith(".svg")).sort()) {
  const s = fs.readFileSync(`${DIR}/${f}`, "utf8");
  const niv = [];
  for (let L = 0; L < 6; L++) {
    const h = s.split(enc(HDR, L)).length - 1;
    if (!h) break;
    const img = s.split(enc("<image ", L)).length - 1;
    const none = s.split(enc("preserveAspectRatio='none'", L)).length - 1;
    const shapes = ["<rect ", "<circle ", "<polygon ", "<text ", "<line ", "<ellipse ", "<g "].map(t => s.split(enc(t, L)).length - 1).reduce((a, b) => a + b, 0);
    niv.push(`L${L}:hdr${h} img${img} trazos${none} el${shapes}`);
  }
  console.log(f.slice(0, 19), niv.join(" | "));
}
