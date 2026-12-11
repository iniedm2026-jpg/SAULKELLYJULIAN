// Filas de las leyendas (figura del ícono, color, nombre) y símbolos sueltos (figura, color) en el corpus.
import fs from "node:fs";
const DIRS = ["D:/ClaudeTemp/OPPS-final/diag_svg/corpus"];
const filas = {}, sueltos = {};
const at = (a, n) => (a.match(new RegExp(" " + n + "='([^']*)'")) || [])[1];
for (const dir of DIRS) for (const f of fs.readdirSync(dir).filter(f => f.endsWith(".svg"))) {
  const s = fs.readFileSync(`${dir}/${f}`, "utf8");
  const partes = s.split("<image "); const ul = partes[partes.length - 1];
  const tail = ul.slice(ul.indexOf("/>") + 2, ul.length - 6);
  const els = [...tail.matchAll(/<([a-z/]+)([^>]*)>(?:([^<]*)<\/text>)?/g)].map(m => ({ t: m[1], a: m[2], c: m[3] }));
  const L = els.findIndex(e => e.t === "rect" && / rx='/.test(e.a) && /fill-opacity='0\.60'/.test(e.a));
  const kind = e => e.t === "rect" ? "rect" : e.t === "circle" ? (at(e.a, "fill") === "none" ? "ring" : "circ") : e.t === "polygon" ? ((at(e.a, "points") || "").split(" ").length === 3 ? "tri" : "star") : e.t;
  if (L >= 0) for (let j = L + 1; j < els.length; j++) {
    const e = els[j];
    if (e.t === "text" && !/text-anchor/.test(e.a)) {
      let i = j - 1, k;
      if (els[i].t === "text") { k = "rectB"; i--; } else if (els[i].t === "circle" && at(els[i].a, "fill") === "none") { k = "ring"; i -= 2; } else k = kind(els[i]);
      const col = k === "ring" ? at(els[i].a, "stroke") : at(els[i].a, "fill");
      const key = `${k} ${col} ${e.c}`; filas[key] = (filas[key] || 0) + 1;
    }
  }
  const fin = L >= 0 ? L : els.length;
  for (let j = 0; j < fin; j++) {
    const e = els[j]; if (!["rect", "circle", "polygon"].includes(e.t)) continue;
    if (at(e.a, "stroke") !== "#000000" && !(e.t === "circle" && at(e.a, "fill") === "none")) continue;
    if (e.t === "circle" && at(e.a, "fill") === "none" && at(e.a, "stroke") === "#000000") continue;
    const k = kind(e), col = k === "ring" ? at(e.a, "stroke") : at(e.a, "fill");
    const key = `${k}${e.t === "rect" && els[j + 1]?.c === "B" ? "B" : ""} ${col}`; sueltos[key] = (sueltos[key] || 0) + 1;
  }
}
console.log("FILAS DE LEYENDA:"); for (const [k, v] of Object.entries(filas).sort()) console.log(String(v).padStart(3), k);
console.log("SÍMBOLOS (figura color):"); for (const [k, v] of Object.entries(sueltos).sort()) console.log(String(v).padStart(3), k);
