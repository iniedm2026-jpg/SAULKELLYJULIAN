// node captura_pestana.mjs <texto en la url> <captura.png>  -> trae al frente la pestaña y la captura.
import fs from "node:fs";
const [filtro, salida] = process.argv.slice(2);
const t = (await (await fetch(`http://127.0.0.1:${process.env.PUERTO || 9222}/json/list`)).json()).find(x => x.type === "page" && x.url.includes(filtro));
if (!t) { console.log("no hay pestaña con", filtro); process.exit(1); }
const ws = new WebSocket(t.webSocketDebuggerUrl); await new Promise(ok => ws.onopen = ok);
let id = 0; const pend = new Map();
ws.onmessage = m => { const d = JSON.parse(m.data); if (pend.has(d.id)) { pend.get(d.id)(d); pend.delete(d.id); } };
const send = (method, params = {}) => new Promise(ok => { const i = ++id; pend.set(i, ok); ws.send(JSON.stringify({ id: i, method, params })); });
await send("Page.bringToFront"); await new Promise(s => setTimeout(s, 1500));
const r = await send("Page.captureScreenshot", { format: "png" });
if (!r.result) { console.log("error:", JSON.stringify(r.error)); process.exit(1); }
fs.writeFileSync(salida, Buffer.from(r.result.data, "base64"));
const e = await send("Runtime.evaluate", { expression: "location.href.slice(0,140) + ' | ' + document.title", returnByValue: true });
console.log(e.result.result.value);
ws.close();
