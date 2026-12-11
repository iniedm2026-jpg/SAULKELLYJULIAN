// node nueva_pestana.mjs <url> <captura.png> [espera_ms]  -> abre una pestaña en la copia de Edge (puerto 9222), espera y captura.
import fs from "node:fs";
const [url, salida, espera = "20000"] = process.argv.slice(2);
const v = await (await fetch(`http://127.0.0.1:${process.env.PUERTO || 9222}/json/version`)).json();
const ws = new WebSocket(v.webSocketDebuggerUrl); await new Promise(ok => ws.onopen = ok);
let id = 0; const pend = new Map();
ws.onmessage = m => { const d = JSON.parse(m.data); if (pend.has(d.id)) { pend.get(d.id)(d); pend.delete(d.id); } };
const send = (method, params = {}, sessionId) => new Promise(ok => { const i = ++id; pend.set(i, ok); ws.send(JSON.stringify({ id: i, method, params, sessionId })); });
const { result: { targetId } } = await send("Target.createTarget", { url });
const { result: { sessionId } } = await send("Target.attachToTarget", { targetId, flatten: true });
await send("Page.enable", {}, sessionId);
await new Promise(s => setTimeout(s, Number(espera)));
await send("Page.bringToFront", {}, sessionId); await new Promise(s => setTimeout(s, 1500));
const r = await send("Page.captureScreenshot", { format: "png" }, sessionId);
if (!r.result) { console.log("error captura:", JSON.stringify(r.error)); }
fs.writeFileSync(salida, Buffer.from(r.result.data, "base64"));
const t = await send("Runtime.evaluate", { expression: "location.href.slice(0,140) + ' | ' + document.title", returnByValue: true }, sessionId);
console.log(t.result.result.value);
ws.close();
