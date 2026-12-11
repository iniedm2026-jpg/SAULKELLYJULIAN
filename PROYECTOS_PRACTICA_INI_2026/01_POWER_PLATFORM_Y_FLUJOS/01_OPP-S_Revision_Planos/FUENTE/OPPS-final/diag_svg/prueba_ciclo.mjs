// Ciclo guardar -> volver a abrir con la lógica de borradores_v5 (Find/Mid de Power Fx, base 1).
import fs from "node:fs";
const enc = s => encodeURIComponent(s).replace(/[!'()*]/g, c => "%" + c.charCodeAt(0).toString(16).toUpperCase());
const Find = (b, s) => { const i = s.indexOf(b); return i < 0 ? null : i + 1; };
const Mid = (s, i, n) => n === undefined ? s.slice(i - 1) : s.slice(i - 1, i - 1 + Math.max(n, 0));
const Left = (s, n) => s.slice(0, n);
const INI = "<!--opps-formas-->", FIN = "<!--/opps-formas-->", META = "<metadata id='opps-formas'>";

// Fondo real: la página del PDF guardada en el respaldo (primer <image> del archivo editado).
const real = fs.readFileSync(new URL("./reales/1617_Solicitud de entrada_1_img.svg", import.meta.url), "utf8");
const PNG = real.match(/xlink:href='(data:image\/png;base64,[^']*)'/)[1];

const formasSvg = fs => fs.map(f => f.Tipo === "camara"
  ? `<polygon points='0,-30 30,30 -30,30' fill='${f.Color}' stroke='#000000' stroke-width='4' transform='translate(${f.X},${f.Y}) rotate(0)'/>`
  : f.Tipo === "teclado" ? `<circle cx='${f.X}' cy='${f.Y}' r='26' fill='${f.Color}' stroke='#000000' stroke-width='4'/>`
  : f.Tipo === "text" ? `<text x='${f.X}' y='${f.Y}' font-size='40' fill='${f.Color}'>${f.Texto.replace(/&/g, "&amp;").replace(/</g, "&lt;")}</text>`
  : `<rect x='${f.X}' y='${f.Y}' width='${f.W}' height='${f.H}' fill='#FFFFFF' fill-opacity='0.6' stroke='#000000' stroke-width='3'/>`).join("");

// lblSvg_3 (v5): fondo, trazos, marca, formas, leyenda, copia en <metadata>, marca.
function guardar(e) {
  const json = JSON.stringify({ esq: e.esq, f: e.formas, ley: true, rh: e.rh, rw: e.rw, rx: e.rx, ry: e.ry, tam: 100, v: 1 });
  const esc = json.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
  return `<svg xmlns='http://www.w3.org/2000/svg' xmlns:xlink='http://www.w3.org/1999/xlink' width='${e.rw}' height='${e.rh}' viewBox='${e.rx} ${e.ry} ${e.rw} ${e.rh}'>` +
    `<rect x='${e.rx}' y='${e.ry}' width='${e.rw}' height='${e.rh}' fill='#FFFFFF'/>` +
    `<image x='0' y='0' width='${e.W}' height='${e.H}' preserveAspectRatio='xMidYMid meet' xlink:href='${e.fondo}'/>` +
    INI + formasSvg(e.formas) + META + esc + "</metadata>" + FIN + "</svg>";
}

// Timer3.OnTimerEnd (v5), paso 0 y recuperación.
function abrir(gblBase64) {
  let previas = "", lienzo = [1600, 1200];
  const a = Find(INI, gblBase64), z = Find(FIN, gblBase64);
  if (a && z && z > a) {
    const m = Mid(gblBase64, a, z - a);
    const i = Find(META, m), k = Find("</metadata>", m);
    const j = i && k && k > i ? Mid(m, i + META.length, k - i - META.length).replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&amp;/g, "&") : "";
    let rw = 0, rh = 0; try { ({ rw, rh } = JSON.parse(j)); } catch { }
    if (rw > 0 && rh > 0) { previas = j; lienzo = [rw, rh]; gblBase64 = Left(gblBase64, a - 1) + Mid(gblBase64, z + FIN.length); }
  }
  let formas = [];
  if (previas) { const d = JSON.parse(previas); formas = d.f.map(f => ({ ...f, X: f.X - d.rx, Y: f.Y - d.ry })); }
  return { gblBase64, lienzo, formas };
}

const formas = [
  { Id: 1, Tipo: "camara", X: 700, Y: 900, W: 60, H: 60, Color: "#D13438", Texto: "Cámara fija - Exterior" },
  { Id: 2, Tipo: "teclado", X: 900, Y: 1200, W: 52, H: 52, Color: "#0078D4", Texto: "Teclado de alarma" },
  { Id: 3, Tipo: "text", X: 300, Y: 600, W: 0, H: 0, Color: "#D13438", Texto: "Puerta <A> & \"B\"" },
  { Id: 4, Tipo: "leyenda", X: 120, Y: 120, W: 300, H: 120, Color: "", Texto: "" },
];
// Guardado con recorte (rx, ry = 100, 80) sobre el lienzo de PDF 1224 x 1584.
const e = { rx: 100, ry: 80, rw: 1000, rh: 1300, W: 1224, H: 1584, fondo: PNG, formas, esq: "ID" };
const archivo = guardar(e);
const r = abrir(archivo);
const ok = [];
ok.push(["lienzo = tamaño del archivo", JSON.stringify(r.lienzo) === "[1000,1300]"]);
ok.push(["fondo sin formas ni copia", !r.gblBase64.includes("<polygon") && !r.gblBase64.includes("metadata") && r.gblBase64.endsWith("</svg>")]);
ok.push(["fondo conserva la imagen", r.gblBase64.includes(PNG)]);
ok.push(["4 formas recuperadas", r.formas.length === 4]);
ok.push(["texto con < & \" intacto", r.formas[2].Texto === "Puerta <A> & \"B\"" && r.formas[0].Texto === "Cámara fija - Exterior"]);
ok.push(["coordenadas corridas por el recorte", r.formas[0].X === 600 && r.formas[0].Y === 820]);
// Archivo de antes (sin copia): se abre igual que hoy.
const viejo = abrir(real);
ok.push(["archivo viejo: sin cambios", viejo.gblBase64 === real && viejo.formas.length === 0 && viejo.lienzo[0] === 1600]);
// Segunda vuelta: lo reabierto se vuelve a guardar y a abrir.
const e2 = { rx: 0, ry: 0, rw: 1000, rh: 1300, W: 1000, H: 1300, fondo: "data:image/svg+xml;utf8," + enc(r.gblBase64), formas: r.formas, esq: "ID" };
const r2 = abrir(guardar(e2));
ok.push(["segunda vuelta: mismas formas, sin duplicar", r2.formas.length === 4 && r2.formas[0].X === 600 && !r2.gblBase64.includes(INI)]);
for (const [n, v] of ok) console.log(v ? "OK  " : "FALLA", n);

// Vista: el archivo guardado y cómo se ve al reabrir (fondo sin formas + formas recuperadas encima).
const vista = (W, H, fondoSvg, fs) => `<svg xmlns='http://www.w3.org/2000/svg' xmlns:xlink='http://www.w3.org/1999/xlink' width='${W}' height='${H}' viewBox='0 0 ${W} ${H}'>` +
  `<rect width='${W}' height='${H}' fill='#FFFFFF'/><image x='0' y='0' width='${W}' height='${H}' preserveAspectRatio='xMidYMid meet' xlink:href='data:image/svg+xml;utf8,${enc(fondoSvg)}'/>` + formasSvg(fs) + "</svg>";
let html = "<html><body style='margin:0;background:#333;color:#fff;font:14px sans-serif'>";
html += `<div style='display:inline-block;margin:6px'>guardado<br><img width='330' src='data:image/svg+xml;utf8,${enc(archivo)}'></div>`;
html += `<div style='display:inline-block;margin:6px'>reabierto (fondo solo)<br><img width='330' src='data:image/svg+xml;utf8,${enc(r.gblBase64)}'></div>`;
html += `<div style='display:inline-block;margin:6px'>reabierto (fondo + formas)<br><img width='330' src='data:image/svg+xml;utf8,${enc(vista(1000, 1300, r.gblBase64, r.formas))}'></div>`;
fs.writeFileSync(new URL("./prueba_ciclo.html", import.meta.url), html + "</body></html>");
process.exitCode = ok.every(([, v]) => v) ? 0 : 1;
