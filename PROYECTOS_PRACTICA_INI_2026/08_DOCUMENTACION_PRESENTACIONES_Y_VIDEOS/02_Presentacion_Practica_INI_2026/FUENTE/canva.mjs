// Utilidades para la pestaña de Canva en la copia de Edge (9222). node canva.mjs <accion> [arg]
//  estado <png> | clic_texto "<texto exacto>" <png> | importar <ruta.pptx> "<texto del menú>" <png>
import fs from "node:fs";
const [acc, a1, a2, a3] = process.argv.slice(2);
const lista = await (await fetch("http://127.0.0.1:9222/json/list")).json();
const t = lista.find(x => x.type === "page" && /canva\.com/.test(x.url));
if (!t) { console.log("no hay pestaña de Canva"); process.exit(1); }
const ws = new WebSocket(t.webSocketDebuggerUrl); await new Promise(ok => ws.onopen = ok);
let id = 0; const pend = new Map(); const ev = [];
ws.onmessage = m => { const d = JSON.parse(m.data); if (d.id && pend.has(d.id)) { pend.get(d.id)(d); pend.delete(d.id); } else if (d.method) ev.push(d); };
const send = (method, params = {}) => new Promise(ok => { const i = ++id; pend.set(i, ok); ws.send(JSON.stringify({ id: i, method, params })); });
const dormir = ms => new Promise(s => setTimeout(s, ms));
await send("Page.enable"); await send("DOM.enable"); await send("Page.bringToFront");
const evalv = async e => (await send("Runtime.evaluate", { expression: e, returnByValue: true, awaitPromise: true })).result?.result?.value;
async function captura(p) { const r = await send("Page.captureScreenshot", { format: "png" }); fs.writeFileSync(p, Buffer.from(r.result.data, "base64")); }
async function clicTexto(txt) {
  const r = await evalv(`(() => { const els = [...document.querySelectorAll('button, a, [role=button], [role=menuitem], span, p, div')].filter(e => e.offsetWidth > 0 && (e.innerText || '').trim() === ${JSON.stringify(txt)});
    const e = els.find(x => x.closest('button, a, [role=button], [role=menuitem]')) || els[0]; if (!e) return null;
    const c = e.closest('button, a, [role=button], [role=menuitem]') || e; c.scrollIntoView({block:'center'}); const k = c.getBoundingClientRect(); return {x: k.x + k.width/2, y: k.y + k.height/2}; })()`);
  if (!r) { console.log("no encontrado:", txt); return false; }
  await send("Input.dispatchMouseEvent", { type: "mouseMoved", x: r.x, y: r.y }); await dormir(200);
  await send("Input.dispatchMouseEvent", { type: "mousePressed", x: r.x, y: r.y, button: "left", clickCount: 1 });
  await send("Input.dispatchMouseEvent", { type: "mouseReleased", x: r.x, y: r.y, button: "left", clickCount: 1 });
  console.log("clic:", txt); return true;
}
if (acc === "estado") { console.log(t.url.slice(0, 120)); await captura(a1); }
if (acc === "clic_texto") { await clicTexto(a1); await dormir(2500); await captura(a2); }
if (acc === "importar") {
  await send("Page.setInterceptFileChooserDialog", { enabled: true });
  await clicTexto(a2);
  for (let i = 0; i < 40; i++) { if (ev.some(e => e.method === "Page.fileChooserOpened")) break; await dormir(250); }
  const fc = ev.find(e => e.method === "Page.fileChooserOpened");
  if (!fc) { console.log("no se abrió el selector de archivos"); await captura(a3); process.exit(1); }
  const r = await send("DOM.setFileInputFiles", { files: [a1], backendNodeId: fc.params.backendNodeId });
  console.log("archivo enviado:", JSON.stringify(r.error || "ok"));
  await send("Page.setInterceptFileChooserDialog", { enabled: false });
  await dormir(8000); await captura(a3);
}
ws.close(); process.exit(0);
