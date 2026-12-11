// node html_cap.mjs <texto url> <salida.png> [archivo_para_input] [espera_ms] [js_antes]  -> en el Edge aparte (9226).
import fs from "node:fs";
const [filtro, salida, archivo, espera = "6000", js] = process.argv.slice(2);
const lista = await (await fetch("http://127.0.0.1:9226/json/list")).json();
const t = lista.find(x => x.type === "page" && x.url.includes(filtro));
if (!t) { console.log("sin pestaña", filtro, lista.map(x => x.url)); process.exit(1); }
const ws = new WebSocket(t.webSocketDebuggerUrl); await new Promise(ok => ws.onopen = ok);
let id = 0; const pend = new Map();
ws.onmessage = m => { const d = JSON.parse(m.data); if (pend.has(d.id)) { pend.get(d.id)(d); pend.delete(d.id); } };
const send = (method, params = {}) => new Promise(ok => { const i = ++id; pend.set(i, ok); ws.send(JSON.stringify({ id: i, method, params })); });
await send("Page.bringToFront"); await send("DOM.enable"); await send("Runtime.enable");
await send("Emulation.setDeviceMetricsOverride", { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false });
if (archivo) {
  const { result: { root } } = await send("DOM.getDocument", { depth: -1, pierce: true });
  const q = await send("DOM.querySelectorAll", { nodeId: root.nodeId, selector: "input[type=file]" });
  const ids = q.result?.nodeIds || [];
  console.log("inputs file:", ids.length);
  if (ids.length) { const r = await send("DOM.setFileInputFiles", { files: [archivo], nodeId: ids[0] }); console.log("archivo:", JSON.stringify(r.error || "ok")); }
}
if (js) { const r = await send("Runtime.evaluate", { expression: js, returnByValue: true, awaitPromise: true }); console.log("js:", JSON.stringify(r.result?.result?.value ?? r.result?.exceptionDetails?.text)); }
await new Promise(s => setTimeout(s, Number(espera)));
const r = await send("Page.captureScreenshot", { format: "png" });
fs.writeFileSync(salida, Buffer.from(r.result.data, "base64"));
console.log("captura", salida);
ws.close();
