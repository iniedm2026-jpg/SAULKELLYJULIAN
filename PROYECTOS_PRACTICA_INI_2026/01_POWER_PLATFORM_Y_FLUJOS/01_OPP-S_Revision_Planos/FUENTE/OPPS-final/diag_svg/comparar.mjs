// Compara píxel a píxel (Edge sin ventana) cada SVG original con el que se guardaría tras recuperar sus objetos.
// Uso: node comparar.mjs <carpeta con *.nuevo.svg> [filtro]
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";
const DIR = process.argv[2];
const filtro = process.argv[3] || "";
const C = "D:/ClaudeTemp/OPPS-final/diag_svg/corpus";
const EDGE = "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe";
const TMP = path.resolve(DIR, "cmp");
fs.mkdirSync(TMP, { recursive: true });
const filas = [];
for (const f of fs.readdirSync(DIR).filter(f => f.endsWith(".nuevo.svg") && f.includes(filtro)).sort()) {
  const b = f.replace(".nuevo.svg", "");
  const orig = fs.existsSync(`${C}/${b}.svg`) ? fs.readFileSync(`${C}/${b}.svg`) : fs.readFileSync(path.join(DIR, `${b}.orig.svg`));
  const nuevo = fs.readFileSync(path.join(DIR, f));
  const html = `<!doctype html><html><body><pre id="r">cargando</pre><script>
const W = 900;
function cargar(src) { return new Promise((ok, mal) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => mal(new Error("no carga")); i.src = src; }); }
(async () => {
  try {
    const [a, b] = await Promise.all([cargar("data:image/svg+xml;base64,${orig.toString("base64")}"), cargar("data:image/svg+xml;base64,${nuevo.toString("base64")}")]);
    const w = W, h = Math.round(W * a.naturalHeight / a.naturalWidth);
    const px = im => { const c = document.createElement("canvas"); c.width = w; c.height = h; const x = c.getContext("2d"); x.fillStyle = "#fff"; x.fillRect(0, 0, w, h); x.drawImage(im, 0, 0, w, h); return x.getImageData(0, 0, w, h).data; };
    const da = px(a), db = px(b);
    let dif = 0, minX = w, minY = h, maxX = -1, maxY = -1;
    const c = document.createElement("canvas"); c.width = w; c.height = h; const x = c.getContext("2d"); const out = x.createImageData(w, h);
    for (let i = 0; i < da.length; i += 4) {
      const d = Math.max(Math.abs(da[i] - db[i]), Math.abs(da[i + 1] - db[i + 1]), Math.abs(da[i + 2] - db[i + 2]));
      const k = i / 4, X = k % w, Y = (k / w) | 0;
      if (d > 64) { dif++; if (X < minX) minX = X; if (X > maxX) maxX = X; if (Y < minY) minY = Y; if (Y > maxY) maxY = Y; out.data[i] = 255; out.data[i + 3] = 255; }
      else { out.data[i] = out.data[i + 1] = out.data[i + 2] = 255 - (255 - da[i]) / 3; out.data[i + 3] = 255; }
    }
    document.getElementById("r").textContent = JSON.stringify({ w, h, aw: a.naturalWidth, ah: a.naturalHeight, bw: b.naturalWidth, bh: b.naturalHeight, dif, caja: dif ? [minX, minY, maxX, maxY] : null });
  } catch (e) { document.getElementById("r").textContent = "ERROR " + e.message; }
})();
</script></body></html>`;
  const hp = path.join(TMP, `${b}.html`);
  fs.writeFileSync(hp, html);
  let r = "";
  try {
    r = execFileSync(EDGE, ["--headless", "--disable-gpu", `--user-data-dir=${path.join(TMP, "perfil")}`, "--virtual-time-budget=20000", "--dump-dom", "file:///" + hp.replace(/\\/g, "/")], { encoding: "utf8", stdio: ["ignore", "pipe", "ignore"], maxBuffer: 1 << 28 });
  } catch (e) { r = e.stdout || ""; }
  const m = r.match(/<pre id="r">([^<]*)<\/pre>/);
  const res = m ? m[1].replace(/&quot;/g, '"') : "SIN RESULTADO";
  fs.unlinkSync(hp);
  filas.push(`${b.slice(0, 19)} ${res}`);
  console.log(`${b.slice(0, 19)} ${res}`);
}
fs.writeFileSync(path.join(DIR, `comparacion${filtro ? "_" + filtro : ""}.txt`), filas.join("\n"));
