// Solo lectura: pestañas de la copia de Edge y captura de la que muestra el inicio de sesión o la app.
import fs from "node:fs";
const lista = (await (await fetch("http://127.0.0.1:9222/json/list")).json()).filter(t => t.type === "page");
for (const t of lista) console.log(t.id, t.url.slice(0, 150));
const pag = lista.find(t => /login\.microsoftonline|powerapps/.test(t.url)) || lista[0];
const ws = new WebSocket(pag.webSocketDebuggerUrl);
await new Promise(ok => ws.onopen = ok);
let id = 0; const pend = new Map();
ws.onmessage = m => { const d = JSON.parse(m.data); if (pend.has(d.id)) { pend.get(d.id)(d.result); pend.delete(d.id); } };
const send = (method, params = {}) => new Promise(ok => { const i = ++id; pend.set(i, ok); ws.send(JSON.stringify({ id: i, method, params })); });
const { data } = await send("Page.captureScreenshot", { format: "png" });
fs.writeFileSync("capturas/_estado_edge.png", Buffer.from(data, "base64"));
const t = await send("Runtime.evaluate", { expression: "document.body.innerText.slice(0,400)", returnByValue: true });
console.log("texto:", JSON.stringify(t.result?.value));
ws.close();
