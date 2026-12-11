// node edge_tab.mjs <filtroURL> <archivo.png> [clicCuenta]
const lista = await (await fetch("http://127.0.0.1:9222/json/list")).json();
const t = lista.find(x => x.type === "page" && x.url.includes(process.argv[2]));
const ws = new WebSocket(t.webSocketDebuggerUrl);
await new Promise(ok => ws.onopen = ok);
let id = 0; const pend = new Map();
ws.onmessage = m => { const d = JSON.parse(m.data); if (d.id && pend.has(d.id)) { pend.get(d.id)(d.result || d.error); pend.delete(d.id); } };
const send = (method, params = {}) => new Promise(ok => { const i = ++id; pend.set(i, ok); ws.send(JSON.stringify({ id: i, method, params })); });
await send("Page.bringToFront");
if (process.argv[4]) {
  const r = await send("Runtime.evaluate", { returnByValue: true, expression: `(() => { const e = [...document.querySelectorAll('div,small,span')].filter(x => (x.innerText||'').trim().toLowerCase() === ${JSON.stringify(process.argv[4])}).pop(); if (!e) return null; const k = e.getBoundingClientRect(); return {x:k.x+k.width/2, y:k.y+k.height/2}; })()` });
  const p = r.result?.value; console.log("cuenta", JSON.stringify(p));
  if (p) for (const type of ["mouseMoved", "mousePressed", "mouseReleased"]) await send("Input.dispatchMouseEvent", { type, x: p.x, y: p.y, button: "left", clickCount: 1 });
  await new Promise(s => setTimeout(s, 15000));
}
const u = await send("Runtime.evaluate", { returnByValue: true, expression: "location.href" });
console.log("url", String(u.result?.value).slice(0, 150));
const { data } = await send("Page.captureScreenshot", { format: "png" });
(await import("node:fs")).writeFileSync(process.argv[3], Buffer.from(data, "base64"));
ws.close();
