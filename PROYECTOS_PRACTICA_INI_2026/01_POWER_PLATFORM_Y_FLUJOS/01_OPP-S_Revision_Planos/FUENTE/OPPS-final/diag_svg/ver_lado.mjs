// Captura original | nuevo (recortados a una zona) para revisar diferencias a ojo.
// Uso: node ver_lado.mjs <carpeta> <base> <x0> <y0> <x1> <y1> (en px de un ancho de 900)
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";
const [, , DIR, b, x0, y0, x1, y1] = process.argv;
const C = "D:/ClaudeTemp/OPPS-final/diag_svg/corpus";
const orig = fs.existsSync(`${C}/${b}.svg`) ? fs.readFileSync(`${C}/${b}.svg`) : fs.readFileSync(path.join(DIR, `${b}.orig.svg`));
const nuevo = fs.readFileSync(path.join(DIR, `${b}.nuevo.svg`));
const pad = 30, X0 = Math.max(0, +x0 - pad), Y0 = Math.max(0, +y0 - pad), w = +x1 - X0 + 2 * pad, h = +y1 - Y0 + 2 * pad;
const esc = Math.min(2, 560 / w);
const vista = buf => `<div style="display:inline-block;width:${Math.round(w * esc)}px;height:${Math.round(h * esc)}px;overflow:hidden;position:relative;border:1px solid #888;margin:4px">
<img src="data:image/svg+xml;base64,${buf.toString("base64")}" style="position:absolute;left:${-X0 * esc}px;top:${-Y0 * esc}px;width:${900 * esc}px"></div>`;
const html = `<!doctype html><html><body style="margin:0;background:#ddd;font:12px sans-serif">${b} (original | nuevo)<br>${vista(orig)}${vista(nuevo)}</body></html>`;
const TMP = path.resolve(DIR, "cmp");
fs.mkdirSync(TMP, { recursive: true });
const hp = path.join(TMP, `${b}_lado.html`), png = path.join(TMP, `${b}_lado.png`);
fs.writeFileSync(hp, html);
try {
  execFileSync("C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe", ["--headless", "--disable-gpu", `--user-data-dir=${path.join(TMP, "perfil2")}`,
    "--virtual-time-budget=15000", `--window-size=${Math.round(w * esc) * 2 + 40},${Math.round(h * esc) + 40}`, `--screenshot=${png}`, "file:///" + hp.replace(/\\/g, "/")], { stdio: "ignore" });
} catch { }
console.log(png);
