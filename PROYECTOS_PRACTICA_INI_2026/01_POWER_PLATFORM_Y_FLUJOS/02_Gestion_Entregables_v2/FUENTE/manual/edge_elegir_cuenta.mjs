// Clic en la cuenta indicada de la página "Pick an account" de la copia de Edge (no escribe contraseñas).
import fs from "node:fs";
const cuenta = process.argv[2];
const lista = (await (await fetch("http://127.0.0.1:9222/json/list")).json()).filter(t => t.type === "page");
const pag = lista.find(t => /login\.microsoftonline/.test(t.url));
if (!pag) { console.log("no hay página de inicio de sesión:", lista.map(t => t.url.slice(0, 100))); process.exit(0); }
const ws = new WebSocket(pag.webSocketDebuggerUrl);
await new Promise(ok => ws.onopen = ok);
let id = 0; const pend = new Map();
ws.onmessage = m => { const d = JSON.parse(m.data); if (pend.has(d.id)) { pend.get(d.id)(d.result); pend.delete(d.id); } };
const send = (method, params = {}) => new Promise(ok => { const i = ++id; pend.set(i, ok); ws.send(JSON.stringify({ id: i, method, params })); });
const r = await send("Runtime.evaluate", { returnByValue: true, expression: `(() => { const e = [...document.querySelectorAll('[data-test-id], .table, div[role=button], small, div')].find(x => x.childElementCount === 0 && x.innerText.trim() === ${JSON.stringify(cuenta)}); if (!e) return null; const k = (e.closest('[role=button], .table, [data-test-id]') || e).getBoundingClientRect(); return {x: k.x + k.width/2, y: k.y + k.height/2}; })()` });
const p = r.result?.value;
if (!p) { console.log("cuenta no encontrada"); process.exit(0); }
for (const type of ["mouseMoved", "mousePressed", "mouseReleased"]) await send("Input.dispatchMouseEvent", { type, x: p.x, y: p.y, button: "left", clickCount: 1 });
await new Promise(s => setTimeout(s, 15000));
const l2 = (await (await fetch("http://127.0.0.1:9222/json/list")).json()).filter(t => t.type === "page");
console.log("pestañas:", l2.map(t => t.url.slice(0, 110)));
const { data } = await send("Page.captureScreenshot", { format: "png" });
fs.writeFileSync("capturas/_estado_edge.png", Buffer.from(data, "base64"));
const t = await send("Runtime.evaluate", { expression: "document.body ? document.body.innerText.slice(0,300) : ''", returnByValue: true });
console.log("texto:", JSON.stringify(t.result?.value));
ws.close();
