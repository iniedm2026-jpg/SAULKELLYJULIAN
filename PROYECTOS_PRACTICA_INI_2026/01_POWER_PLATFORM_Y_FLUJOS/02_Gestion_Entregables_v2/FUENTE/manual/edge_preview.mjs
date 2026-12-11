// Maximiza la ventana de la copia, cierra el aviso de publicación y entra en vista previa (botón Play de Studio). No edita.
import { conectarEdge } from "./cdp.mjs";
const b = await conectarEdge();
const v = await (await fetch("http://127.0.0.1:9222/json/version")).json();
const lista = (await (await fetch("http://127.0.0.1:9222/json/list")).json());
const tid = lista.find(t => /canvas/.test(t.url)).id;
const ws = new WebSocket(v.webSocketDebuggerUrl); await new Promise(ok => ws.onopen = ok);
let id = 0; const pend = new Map();
ws.onmessage = m => { const d = JSON.parse(m.data); if (pend.has(d.id)) { pend.get(d.id)(d); pend.delete(d.id); } };
const send = (method, params = {}) => new Promise(ok => { const i = ++id; pend.set(i, ok); ws.send(JSON.stringify({ id: i, method, params })); });
const w = await send("Browser.getWindowForTarget", { targetId: tid });
await send("Browser.setWindowBounds", { windowId: w.result.windowId, bounds: { windowState: "maximized" } });
ws.close();
await b.send("Page.bringToFront");
await new Promise(s => setTimeout(s, 2500));
// Botón de vista previa: el de aria-label "Preview the app" (Play).
const r = await b.evalPag(`(() => { const e = [...document.querySelectorAll('button')].find(x => /preview the app|vista previa/i.test(x.getAttribute('aria-label') || x.title || '')); if (!e) return null; const k = e.getBoundingClientRect(); return {x: k.x + k.width/2, y: k.y + k.height/2, l: e.getAttribute('aria-label')}; })()`);
console.log("play:", JSON.stringify(r));
if (r) await b.clicXY(r.x, r.y);
await new Promise(s => setTimeout(s, 8000));
console.log("viewport:", JSON.stringify(await b.evalPag("({w: innerWidth, h: innerHeight})")));
await b.captura("capturas/_estado_edge.png");
b.cerrar();
