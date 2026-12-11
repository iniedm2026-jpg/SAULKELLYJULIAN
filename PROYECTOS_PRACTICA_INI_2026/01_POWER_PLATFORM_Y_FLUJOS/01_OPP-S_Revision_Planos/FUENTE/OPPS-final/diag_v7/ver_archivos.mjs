// Muestra lado a lado los SVG de la prueba del usuario (como <img>, igual que el control Image).
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";
const enc = s => encodeURIComponent(s).replace(/[!'()*]/g, c => "%" + c.charCodeAt(0).toString(16).toUpperCase());
const archivos = process.argv.slice(3);
let html = "<html><body style='margin:0;background:#666;color:#fff;font:13px sans-serif'>";
for (const a of archivos) {
  const s = fs.readFileSync(a, "utf8");
  html += `<div style='display:inline-block;margin:4px;vertical-align:top'>${path.basename(a)}<br><img width='620' style='background:#fff' src='data:image/svg+xml;utf8,${enc(s)}'></div>`;
}
const out = path.resolve(process.argv[2]);
fs.writeFileSync(out.replace(/\.png$/, ".html"), html + "</body></html>");
execFileSync("C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe", ["--headless", "--disable-gpu",
  "--user-data-dir=" + path.resolve("D:/ClaudeTemp/OPPS-final/diag_v7/perfil"), "--window-size=1300,1000",
  "--screenshot=" + out, "file:///" + out.replace(/\.png$/, ".html").split(path.sep).join("/")], { stdio: "ignore" });
console.log("ok", out);
