// Abre la lista de apps en una pestaña nueva de la copia (9222) y pulsa "Play" de la app pedida (se abre en otra pestaña). Cierra la lista.
const nombre = process.argv[2];
const v = await (await fetch("http://127.0.0.1:9222/json/version")).json();
const ws = new WebSocket(v.webSocketDebuggerUrl); await new Promise(ok => ws.onopen = ok);
let id = 0; const pend = new Map();
ws.onmessage = m => { const d = JSON.parse(m.data); if (pend.has(d.id)) { pend.get(d.id)(d); pend.delete(d.id); } };
const send = (method, params = {}, sessionId) => new Promise(ok => { const i = ++id; pend.set(i, ok); ws.send(JSON.stringify({ id: i, method, params, sessionId })); });
const { result: { targetId } } = await send("Target.createTarget", { url: "https://make.powerapps.com/environments/9abd7fc3-6832-e290-b7fb-b9274ab38415/apps" });
const { result: { sessionId } } = await send("Target.attachToTarget", { targetId, flatten: true });
let res = null;
for (let i = 0; i < 30 && !res; i++) {
  await new Promise(s => setTimeout(s, 2000));
  const r = await send("Runtime.evaluate", { expression: `(() => {
    const fila = [...document.querySelectorAll('[role=row]')].find(e => [...e.querySelectorAll('*')].some(x => x.childElementCount === 0 && (x.innerText||'').trim() === ${JSON.stringify(nombre)}));
    if (!fila) return null;
    const b = [...fila.querySelectorAll('button,[role=button],a')].find(x => /^(Play|Reproducir)/i.test(x.getAttribute('aria-label') || x.title || x.innerText || ''));
    if (!b) return 'fila sin botón Play: ' + [...fila.querySelectorAll('button,[role=button]')].map(x => x.getAttribute('aria-label')).join('|');
    b.scrollIntoView({block: 'center'}); const k = b.getBoundingClientRect(); return JSON.stringify({x: k.x + k.width/2, y: k.y + k.height/2});
  })()`, returnByValue: true }, sessionId);
  res = r.result?.result?.value;
}
console.log(nombre, "->", res);
if (res && res.startsWith("{")) {
  await send("Page.bringToFront", {}, sessionId);
  // Pasar el ratón por la fila para que aparezca el botón Play y medirlo de nuevo.
  const fr = (await send("Runtime.evaluate", { expression: `(() => { const fila = [...document.querySelectorAll('[role=row]')].find(e => [...e.querySelectorAll('*')].some(x => x.childElementCount === 0 && (x.innerText||'').trim() === ${JSON.stringify(nombre)})); fila.scrollIntoView({block:'center'}); const k = fila.getBoundingClientRect(); return JSON.stringify({x: k.x + 60, y: k.y + k.height/2}); })()`, returnByValue: true }, sessionId)).result.result.value;
  const f = JSON.parse(fr);
  await send("Input.dispatchMouseEvent", { type: "mouseMoved", x: f.x, y: f.y }, sessionId);
  await new Promise(s => setTimeout(s, 800));
  const br = (await send("Runtime.evaluate", { expression: `(() => { const fila = [...document.querySelectorAll('[role=row]')].find(e => [...e.querySelectorAll('*')].some(x => x.childElementCount === 0 && (x.innerText||'').trim() === ${JSON.stringify(nombre)})); const b = [...fila.querySelectorAll('button')].find(x => /^Play/.test(x.title || x.getAttribute('aria-label') || '')); const k = b.getBoundingClientRect(); return JSON.stringify({x: k.x + k.width/2, y: k.y + k.height/2}); })()`, returnByValue: true }, sessionId)).result.result.value;
  const { x, y } = JSON.parse(br);
  console.log("botón Play en", x, y);
  await send("Input.dispatchMouseEvent", { type: "mouseMoved", x, y }, sessionId);
  await new Promise(s => setTimeout(s, 400));
  await send("Input.dispatchMouseEvent", { type: "mousePressed", x, y, button: "left", clickCount: 1 }, sessionId);
  await send("Input.dispatchMouseEvent", { type: "mouseReleased", x, y, button: "left", clickCount: 1 }, sessionId);
  console.log("clic real en Play");
  await new Promise(s => setTimeout(s, 6000));
}
await new Promise(s => setTimeout(s, 4000));
await send("Target.closeTarget", { targetId });
const l = await (await fetch("http://127.0.0.1:9222/json/list")).json();
for (const t of l.filter(t => t.type === "page")) console.log("pestaña:", t.title.slice(0, 60), "|", t.url.slice(0, 100));
ws.close();
