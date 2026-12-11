// Captura y texto de la pestaña indicada (por patrón de URL) de la copia de Edge.
import fs from "node:fs";
const patron = new RegExp(process.argv[2] || ".");
const t = (await (await fetch("http://127.0.0.1:9222/json/list")).json()).filter(x => x.type === "page").find(x => patron.test(x.url));
console.log("url:", t?.url.slice(0, 140));
const w = new WebSocket(t.webSocketDebuggerUrl); await new Promise(ok => w.onopen = ok);
let j = 0; const p = new Map();
w.onmessage = m => { const d = JSON.parse(m.data); if (p.has(d.id)) { p.get(d.id)(d.result); p.delete(d.id); } };
const s = (method, params = {}) => new Promise(ok => { const i = ++j; p.set(i, ok); w.send(JSON.stringify({ id: i, method, params })); });
const { data } = await s("Page.captureScreenshot", { format: "png" });
fs.writeFileSync("capturas/_estado_edge.png", Buffer.from(data, "base64"));
const tx = await s("Runtime.evaluate", { expression: "document.body ? document.body.innerText.slice(0,300) : ''", returnByValue: true });
console.log("texto:", JSON.stringify(tx.result?.value));
w.close();
