// node clic_pestana.mjs <texto url> x,y [x,y ...]  -> en esa pestaña (9222): mueve el ratón y hace clic en coordenadas CSS; el primer punto solo pasa el ratón si va con prefijo h
import fs from "node:fs";
const [filtro, ...pts] = process.argv.slice(2);
const t = (await (await fetch("http://127.0.0.1:9222/json/list")).json()).find(x => x.type === "page" && x.url.includes(filtro));
const ws = new WebSocket(t.webSocketDebuggerUrl); await new Promise(ok => ws.onopen = ok);
let id = 0; const pend = new Map();
ws.onmessage = m => { const d = JSON.parse(m.data); if (pend.has(d.id)) { pend.get(d.id)(d); pend.delete(d.id); } };
const send = (method, params = {}) => new Promise(ok => { const i = ++id; pend.set(i, ok); ws.send(JSON.stringify({ id: i, method, params })); });
await send("Page.bringToFront");
for (const p of pts) {
  const solo = p.startsWith("h"); const [x, y] = p.replace("h", "").split(",").map(Number);
  await send("Input.dispatchMouseEvent", { type: "mouseMoved", x, y }); await new Promise(s => setTimeout(s, 600));
  if (!solo) { await send("Input.dispatchMouseEvent", { type: "mousePressed", x, y, button: "left", clickCount: 1 }); await send("Input.dispatchMouseEvent", { type: "mouseReleased", x, y, button: "left", clickCount: 1 }); console.log("clic", x, y); }
  else console.log("ratón en", x, y);
}
await new Promise(s => setTimeout(s, 5000));
ws.close();
