// Abre la lista de apps de Power Apps en una pestaña nueva de la copia (9222) y devuelve el id de la app pedida; luego cierra la pestaña.
const nombre = process.argv[2];
const v = await (await fetch("http://127.0.0.1:9222/json/version")).json();
const ws = new WebSocket(v.webSocketDebuggerUrl); await new Promise(ok => ws.onopen = ok);
let id = 0; const pend = new Map();
ws.onmessage = m => { const d = JSON.parse(m.data); if (pend.has(d.id)) { pend.get(d.id)(d); pend.delete(d.id); } };
const send = (method, params = {}, sessionId) => new Promise(ok => { const i = ++id; pend.set(i, ok); ws.send(JSON.stringify({ id: i, method, params, sessionId })); });
const { result: { targetId } } = await send("Target.createTarget", { url: "https://make.powerapps.com/environments/9abd7fc3-6832-e290-b7fb-b9274ab38415/apps", background: true });
const { result: { sessionId } } = await send("Target.attachToTarget", { targetId, flatten: true });
let res = null;
for (let i = 0; i < 30 && !res; i++) {
  await new Promise(s => setTimeout(s, 2000));
  const r = await send("Runtime.evaluate", { expression: `(() => { const html = document.documentElement.innerHTML; const i = html.indexOf(${JSON.stringify(nombre)}); if (i < 0) return null; const m = [...document.querySelectorAll('[data-automationid], a, div[role=row]')].filter(e => (e.innerText||'').includes(${JSON.stringify(nombre)})).map(e => e.outerHTML.match(/[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}/g)).flat().filter(Boolean); return [...new Set(m)].join(',') || 'sin-id'; })()`, returnByValue: true }, sessionId);
  res = r.result?.result?.value;
}
console.log(nombre, "->", res);
await send("Target.closeTarget", { targetId });
ws.close();
