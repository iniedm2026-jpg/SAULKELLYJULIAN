// Reproduce cómo el editor vuelve a mostrar un .svg ya editado (fondo = archivo guardado).
import fs from "node:fs";
const enc = s => encodeURIComponent(s).replace(/[!'()*]/g, c => "%" + c.charCodeAt(0).toString(16).toUpperCase());
const PNG = "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==";
const ORIG_SVG = "<svg xmlns='http://www.w3.org/2000/svg' width='800' height='600'><rect width='800' height='600' fill='#cce'/><circle cx='400' cy='300' r='200' fill='#88a'/></svg>";

// lblSvg_3: lo que se guarda en el archivo.
const guardado = (W, H, fondo, fondoEsSvg) =>
  "<svg xmlns='http://www.w3.org/2000/svg' xmlns:xlink='http://www.w3.org/1999/xlink' width='" + W + "' height='" + H +
  "' viewBox='0 0 " + W + " " + H + "'>" +
  "<rect x='0' y='0' width='" + W + "' height='" + H + "' fill='#FFFFFF'/>" +
  "<image x='0' y='0' width='" + W + "' height='" + H + "' preserveAspectRatio='xMidYMid meet' xlink:href='" +
  (fondoEsSvg ? "data:image/svg+xml;utf8," + enc(fondo) : fondo) + "'/>" +
  "<image x='0' y='0' width='" + W + "' height='" + H + "' preserveAspectRatio='none' xlink:href='" + PNG + "'/>" +
  "<rect x='300' y='300' width='120' height='120' fill='#FFD700' fill-opacity='1' stroke='#000000' stroke-width='10'/>" +
  "<polygon points='0,-60 60,60 -60,60' fill='#00B050' stroke='#000000' stroke-width='10' transform='translate(700,500) rotate(0)'/>" +
  "<text x='100' y='100' font-size='60' fill='#D13438' dominant-baseline='central'>Lector</text>" +
  "</svg>";

// gblBase64 (fondo al reabrir) -> lblSvg_3 nuevo -> imgLienzo_3
const reabrir = (W, H, saved) => {
  const nuevo = guardado(W, H, saved, true).replace(/<image x='0' y='0' width='\d+' height='\d+' preserveAspectRatio='none'[^>]*>/, "")
    .replace(/<rect x='300'.*<\/text>/, "");
  const a = nuevo.indexOf(">");
  const lienzo = "<svg xmlns='http://www.w3.org/2000/svg' xmlns:xlink='http://www.w3.org/1999/xlink' width='" + W + "' height='" + H +
    "' viewBox='0 0 " + W + " " + H + "'>" + nuevo.slice(a + 1, nuevo.length - 6) + "</svg>";
  return "data:image/svg+xml;utf8," + enc(lienzo);
};
const casos = [
  ["IMG (fondo svg)", guardado(1600, 1200, ORIG_SVG, true), 1600, 1200],
  ["PDF (fondo png)", guardado(1224, 1584, PNG, false), 1600, 1200],
];
let html = "<html><body style='margin:0;background:#333;color:#fff;font:14px sans-serif'>";
for (const [n, s, W, H] of casos) {
  html += "<div style='display:inline-block;margin:6px'>" + n + " guardado<br><img width='300' src='data:image/svg+xml;utf8," + enc(s) + "'></div>";
  html += "<div style='display:inline-block;margin:6px'>" + n + " reabierto (imgLienzo_3)<br><img width='300' src='" + reabrir(W, H, s) + "'></div>";
  html += "<div style='display:inline-block;margin:6px'>" + n + " reabierto (imgFoto_3)<br><img width='300' src='data:image/svg+xml;utf8," + enc(s) + "'></div><br>";
}
fs.writeFileSync(new URL("./prueba_render.html", import.meta.url), html + "</body></html>");
console.log("ok", casos.map(c => c[1].length));
